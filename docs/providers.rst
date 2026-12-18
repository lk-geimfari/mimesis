:description: Choose a data provider, use Generic, or define a custom provider for your own data.

.. _providers:

Data Providers
==============

Mimesis provides generators for personal details, addresses, food,
computer hardware, transportation, and more.

.. warning::
    Reuse provider instances when generating many values. Localized providers
    load data from JSON files. Mimesis caches the parsed files, but creating
    many instances can still increase memory usage.

    See `issue #968 <https://github.com/lk-geimfari/mimesis/issues/968>`_
    for background on memory usage.

Types of Providers
------------------

- **Locale-dependent providers** (localized providers) generate data for a specific locale.
- **Locale-independent providers** (universal providers) work without a locale.

Here is an example of a locale-dependent provider:

.. code-block:: python

    from mimesis import Person
    from mimesis.locales import Locale

    person = Person(locale=Locale.EN)

    person.name()
    # Output: 'John'

If you omit the locale, a locale-dependent provider uses ``Locale.EN``.

Locale-independent providers such as :class:`~mimesis.Code` take no locale argument.

.. code-block:: python

    from mimesis import Code

    code = Code()

    code.imei()
    # Output: '353918052107063'

Passing a locale to one of these providers raises a ``TypeError``.

.. code-block:: python

    from mimesis import Code
    from mimesis.locales import Locale

    code = Code(locale=Locale.EN)
    # TypeError: BaseProvider.__init__() got an unexpected keyword argument 'locale'


The :ref:`api-reference` groups providers by type.

Generic Provider
----------------

Use :class:`~mimesis.Generic` to access multiple providers through one
object. In this example, the date and food providers use the Spanish
locale, while the code provider works independently of the locale.

.. code-block:: python

    from mimesis import Generic
    from mimesis.locales import Locale
    g = Generic(locale=Locale.ES)

    g.datetime.month()
    # Output: 'Agosto'

    g.code.imei()
    # Output: '353918052107063'

    g.food.fruit()
    # Output: 'Limón'


Each provider is created the first time you access it.

Custom Providers
----------------

Built-in providers cover most cases. When you need domain-specific methods,
subclass :class:`~mimesis.providers.base.BaseProvider` (or
:class:`~mimesis.providers.base.BaseDataProvider` for JSON datasets — see
:ref:`custom_data_providers`).

Requirements
~~~~~~~~~~~~

1. Inherit from :class:`~mimesis.providers.base.BaseProvider`.
2. Set ``Meta.name`` to choose how you access the provider (for example,
   ``generic.some_provider``). This is optional for manual registration.
3. Choose whether to register the provider automatically or add it to
   specific instances.

Use ``self.random`` to generate reproducible values when the provider
has a seed. See :ref:`seeded_data`.

Choosing how to attach the provider
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When a subclass defines ``Meta.name``, Mimesis may register it in
:class:`~mimesis.providers.base.ProviderRegistry` at class definition time.
:class:`~mimesis.Generic` builds its attributes from that registry, and
:class:`~mimesis.schema.Field` uses ``Generic`` internally, so registration
affects both.

Set ``Meta.auto_register`` to control registration.

+--------------------------+-----------------------------------------------------+
| Setting                  | When to use it                                      |
+==========================+=====================================================+
| ``auto_register = False``| **Recommended for application code and tests.**     |
|                          | You attach the provider yourself with               |
|                          | ``add_provider()`` on specific ``Generic``          |
|                          | instances. Other ``Generic`` and ``Field`` objects  |
|                          | are unaffected.                                     |
+--------------------------+-----------------------------------------------------+
| ``auto_register = True`` | **For reusable plugins and shared libraries.**      |
| (default if omitted)     | Once you import the provider class, each new        |
|                          | ``Generic`` or ``Field`` instance exposes the       |
|                          | provider automatically.                             |
+--------------------------+-----------------------------------------------------+

.. note::
   Auto-registration only affects instances created **after** the provider
   class is defined. Existing ``Generic`` objects are unchanged. Call
   ``add_provider()`` on them if you need the provider there too.

Step by step: explicit attachment
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**1.** Define the provider with ``auto_register = False``:

.. code-block:: python

    from mimesis.providers.base import BaseProvider


    class SomeProvider(BaseProvider):
        class Meta:
            name = "some_provider"
            auto_register = False

        @staticmethod
        def hello() -> str:
            return "Hello!"


    class Another(BaseProvider):
        class Meta:
            name = "another"
            auto_register = False

        def __init__(self, seed, message: str = "Bye!") -> None:
            super().__init__(seed=seed)
            self.message = message

        def bye(self) -> str:
            return self.message

**2.** Create a ``Generic`` and attach the classes:

.. code-block:: python

    from mimesis import Generic
    from mimesis.locales import Locale

    generic = Generic(locale=Locale.DEFAULT)
    generic.add_provider(SomeProvider)  # or: generic += SomeProvider
    generic.add_provider(Another, message="Goodbye!")

Extra keyword arguments (except ``seed``, which is always taken from
``Generic``) are passed to the provider’s ``__init__``.

**3.** Call your methods:

.. code-block:: python

    generic.some_provider.hello()
    # 'Hello!'

    generic.another.bye()
    # 'Goodbye!'

Attach several providers at once with
:meth:`~mimesis.Generic.add_providers`:

.. code-block:: python

    generic.add_providers(SomeProvider, Another)

If ``Meta.name`` is omitted, ``add_provider()`` falls back to the class name
in lowercase (``SomeProvider`` → ``generic.someprovider``). Prefer setting
``Meta.name`` explicitly.

``add_provider()`` raises ``TypeError`` if the class does not inherit from ``BaseProvider``.

.. code-block:: python

    class InvalidProvider:
        @staticmethod
        def hello() -> str:
            return "Hello!"

    generic.add_provider(InvalidProvider)
    # TypeError: The provider must be a subclass of mimesis.providers.BaseProvider

Step by step: automatic registration
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use this when shipping a provider that should appear everywhere after import.

**1.** Define the provider with ``Meta.name`` (leave ``auto_register`` at its
default ``True``, or set it explicitly):

.. code-block:: python

    from mimesis.providers.base import BaseProvider


    class Greeting(BaseProvider):
        class Meta:
            name = "greeting"
            # auto_register = True  (default)

        def hello(self) -> str:
            return "Hello!"

**2.** Construct ``Generic`` or ``Field`` **after** the class is defined:

.. code-block:: python

    from mimesis import Field, Generic

    generic = Generic()
    generic.greeting.hello()
    # 'Hello!'

    field = Field()
    field("greeting.hello")
    # 'Hello!'

Prefer ``auto_register = False`` in apps and tests so custom providers do not
appear on unrelated ``Generic`` / ``Field`` instances.


.. _custom_data_providers:

Custom Data Providers
---------------------

Use :class:`~mimesis.providers.base.BaseDataProvider` when your fake data lives
in **locale-specific JSON files** (the same pattern as built-in providers like
:class:`~mimesis.Person`).

Step 1: Create a data directory
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Create one folder per locale. Give the JSON file in each folder the same name.

.. code-block:: text

    custom_datadir/
    ├── de/
    │   └── items.json
    ├── en/
    │   └── items.json
    └── ru/
        └── items.json

Use the codes from :class:`~mimesis.enums.Locale` as folder names, such as
``de``, ``en``, and ``ru``.

Step 2: Add JSON data
~~~~~~~~~~~~~~~~~~~~~

Example ``en/items.json``:

.. code-block:: json

    {
      "items": [
        "value1",
        "value2",
        "value3"
      ]
    }

Step 3: Subclass ``BaseDataProvider``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``Meta`` must include:

- ``name`` — attribute name on ``Generic`` / field prefix for ``Field``
- ``datafile`` — JSON filename inside each locale folder
- ``datadir`` — :class:`~pathlib.Path` to the directory that contains the
  locale folders

Pass a list of keys to ``_extract()`` to read a value from the JSON data.

.. code-block:: python

    from pathlib import Path

    from mimesis import BaseDataProvider
    from mimesis.locales import Locale


    class ItemsProvider(BaseDataProvider):
        class Meta:
            name = "items"
            datafile = "items.json"
            datadir = Path(__file__).parent / "custom_datadir"
            auto_register = False  # recommended unless this is a shared plugin

        def item(self) -> str:
            return self.random.choice(self._extract(["items"]))

Step 4: Use the provider
~~~~~~~~~~~~~~~~~~~~~~~~

Instantiate it directly:

.. code-block:: python

    >>> provider = ItemsProvider(Locale.EN)
    >>> provider.item()
    'value2'

Or attach it to ``Generic``. Pass ``locale=`` explicitly —
:meth:`~mimesis.Generic.add_provider` does **not** copy
``Generic.locale`` into the provider:

.. code-block:: python

    >>> from mimesis import Generic
    >>> from mimesis.locales import Locale

    >>> generic = Generic(locale=Locale.RU)
    >>> generic.add_provider(ItemsProvider, locale=Locale.RU)
    >>> generic.items.item()
    'value1'

If you set ``auto_register = True`` instead, any **new** ``Generic(locale=...)``
constructed after the class is defined will expose ``generic.items`` and load
the JSON data for that locale on first access.
