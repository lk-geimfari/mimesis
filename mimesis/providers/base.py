"""Base data provider."""

import contextlib
import functools
import json
import operator
import typing as t
from functools import reduce
from pathlib import Path

from mimesis import random as _random
from mimesis.constants import DATADIR, LOCALE_SEP
from mimesis.exceptions import NonEnumerableError
from mimesis.locales import Locale, validate_locale
from mimesis.types import JSON, MissingSeed, Seed, Self


__all__ = ["BaseDataProvider", "BaseProvider", "ProviderRegistry"]


@functools.cache
def _read_json(path: Path) -> t.Any:
    """Read and parse a JSON file once per process.

    The returned object is shared between every provider instance that
    uses the same file, so callers must treat it as read-only.
    """
    with path.open(encoding="utf8") as f:
        return json.load(f)


class ProviderRegistry:
    """Central registry for all data providers.

    This registry is automatically populated when provider classes
    are defined via __init_subclass__ hook.
    """

    _providers: t.ClassVar[dict[str, type["BaseProvider"]]] = {}

    @classmethod
    def register(cls, name: str, provider_cls: type["BaseProvider"]) -> None:
        """Register a provider in the global registry.

        :param name: Provider name (from Meta.name)
        :param provider_cls: Provider class
        """
        cls._providers[name] = provider_cls

    @classmethod
    def get_all(cls) -> dict[str, type["BaseProvider"]]:
        """Get all registered providers.

        :return: Dictionary mapping provider names to classes
        """
        return cls._providers.copy()

    @classmethod
    def get(cls, name: str) -> type["BaseProvider"] | None:
        """Get a specific provider by name.

        :param name: Provider name
        :return: Provider class or None
        """
        return cls._providers.get(name)


class BaseProvider:
    """This is a base class for all providers.

    :ivar random: An instance of :class:`mimesis.random.Random`.
    :ivar seed: Seed for random.
    """

    class Meta:
        name: str
        auto_register: bool = True

    def __init_subclass__(cls, **kwargs: t.Any) -> None:
        """Automatically register providers when they are defined.

        This hook is called when a class inherits from BaseProvider.
        It automatically registers the provider in the global registry
        unless auto_register is explicitly set to False in Meta.
        """
        super().__init_subclass__(**kwargs)

        if hasattr(cls, "Meta") and hasattr(cls.Meta, "name"):
            should_register = getattr(cls.Meta, "auto_register", True)
            if should_register:
                ProviderRegistry.register(cls.Meta.name, cls)

    def __init__(
        self,
        *,
        seed: Seed = MissingSeed,
        random: _random.Random | None = None,
    ) -> None:
        """Initialize attributes.

        Keep in mind that locale-independent data providers will work
        only with keyword-only arguments.

        :param seed: Seed for random.
            When set to `None` the current system time is used.
        :param random: Custom random.
            See https://github.com/lk-geimfari/mimesis/issues/1313 for details.
        """
        if random is not None:
            if not isinstance(random, _random.Random):
                raise TypeError("random must be an instance of mimesis.random.Random")
            self.random = random
        else:
            self.random = _random.Random()
        self.seed = seed
        self.reseed(seed)

    def reseed(self, seed: Seed = MissingSeed) -> None:
        """Reseeds the internal random generator.

        In case we use the default seed, we need to create a per instance
        random generator. In this case, two providers with the same seed
        will always return the same values.

        :param seed: Seed for random.
            When set to `None` the current system time is used.
        """
        self.seed = seed
        if seed is MissingSeed:
            # Remove casts after mypy will fix this inference:
            if _random.global_seed is not MissingSeed:
                self.random.seed(t.cast("t.Any", _random.global_seed))
        else:
            self.random.seed(t.cast("t.Any", seed))

    def validate_enum(self, item: t.Any, enum: t.Any) -> t.Any:
        """Validates various enum objects that are used as arguments for methods.

        :param item: Item of an enum object.
        :param enum: Enum object.
        :return: Value of item.
        :raises NonEnumerableError: If the enum does not have such an item.
        """
        if item is None:
            result = self.random.choice_enum_item(enum)
        elif item and isinstance(item, enum):
            result = item
        else:
            raise NonEnumerableError(enum)

        return result.value

    def _read_global_file(self, file_name: str) -> t.Any:
        """Reads a JSON file and returns a dict.

        Reads JSON file from mimesis/data/global/ directory.

        :param file_name: Path to file.
        :raises FileNotFoundError: If the file was not found.
        :return: JSON data.
        """
        return _read_json(DATADIR / "global" / file_name)

    def _has_seed(self) -> bool:
        """Internal API to check if seed is set."""
        return (self.seed is not None and self.seed is not MissingSeed) or (
            _random.global_seed is not None and _random.global_seed is not MissingSeed
        )

    def __str__(self) -> str:
        """Human-readable representation of locale."""
        return self.__class__.__name__


class BaseDataProvider(BaseProvider):
    """This is a base class for all data providers."""

    def __init__(
        self,
        locale: Locale | str = Locale.DEFAULT,
        seed: Seed = MissingSeed,
        *args: t.Any,
        **kwargs: t.Any,
    ) -> None:
        """Initialize attributes for data providers.

        :param locale: Current locale.
        :param seed: Seed for all the random functions.
        """
        super().__init__(*args, seed=seed, **kwargs)
        # This is a dict with data
        # loaded from the JSON file.
        self._dataset: JSON = {}
        # Order matters here, since
        # we have to set up locale first.
        self._setup_locale(locale)
        self._load_dataset()

    def _setup_locale(self, locale: Locale | str = Locale.DEFAULT) -> None:
        """Set up locale after pre-check.

        :param locale: Locale.
        :raises LocaleError: When the locale is not supported.
        """
        locale_obj = validate_locale(locale)
        self.locale = locale_obj.value

    def _extract(self, keys: list[str], default: t.Any = None) -> t.Any:
        """Extracts nested values from JSON file by list of keys.

        :param keys: List of keys (order extremely matters).
        :param default: Default value.
        :return: Data.
        """
        if not keys:
            raise ValueError("The list of keys to extract cannot be empty.")
        try:
            return reduce(operator.getitem, keys, self._dataset)
        except (TypeError, KeyError):
            return default

    def _update_dict(self, initial: JSON, other: JSON) -> JSON:
        """Recursively merges two dictionaries into a new one.

        Neither argument is modified: ``initial`` may be the cached,
        shared master-locale dataset.

        :param initial: Base dict.
        :param other: Dict with overrides.
        :return: Merged dict.
        """
        result = dict(initial)
        for k, v in other.items():
            if isinstance(v, dict) and isinstance(result.get(k), dict):
                result[k] = self._update_dict(result[k], v)
            else:
                result[k] = v
        return result

    def _load_dataset(self) -> None:
        """Loads the content from the JSON dataset into ``_dataset``."""
        locale = self.locale
        datafile = getattr(self.Meta, "datafile", "")
        datadir = getattr(self.Meta, "datadir", DATADIR)

        if not datafile:
            return

        master_locale = locale.split(LOCALE_SEP).pop(0)
        data = _read_json(datadir / master_locale / datafile)

        if LOCALE_SEP in locale:
            data = self._update_dict(data, _read_json(datadir / locale / datafile))

        self._dataset = data

    def update_dataset(self, data: JSON) -> None:
        """Updates dataset merging a given dict into default data.

        This method may be useful when you need to override data
        for a given key in JSON file.
        """
        if not isinstance(data, dict):
            raise TypeError("The data must be a dict.")

        # Copy: ``_dataset`` may be the cached dict shared with other instances.
        self._dataset = {**self._dataset, **data}

    def get_current_locale(self) -> str:
        """Returns current locale.

        If locale is not defined, then this method will always return ``en``,
        because ``en`` is a default locale for all providers.

        :return: Current locale.
        """
        # noinspection PyTypeChecker
        return self.locale

    def _override_locale(self, locale: Locale | str = Locale.DEFAULT) -> None:
        """Overrides the current locale with the given one.

        Loads data for the new locale.

        :param locale: Locale
        :return: Nothing.
        """
        self._setup_locale(locale)
        self._load_dataset()

    @contextlib.contextmanager
    def override_locale(
        self,
        locale: Locale | str,
    ) -> t.Generator[Self, None, None]:
        """Context manager that allows overriding current locale.

        Temporarily overrides current locale for
        locale-dependent providers.

        :param locale: Locale.
        :return: Provider with overridden locale.
        """
        try:
            origin_locale = Locale(self.locale)
            self._override_locale(locale)
            try:
                yield self
            finally:
                self._override_locale(origin_locale)
        except AttributeError as err:
            raise ValueError(
                f"«{self.__class__.__name__}» is not locale-dependent",
            ) from err

    def __str__(self) -> str:
        """Human-readable representation of locale."""
        locale = Locale(getattr(self, "locale", Locale.DEFAULT))
        return f"{self.__class__.__name__} <{locale}>"
