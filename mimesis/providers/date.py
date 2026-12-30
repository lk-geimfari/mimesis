"""Provider of data related to date and time."""

import typing as t
from calendar import monthrange
from datetime import (
    date,
    datetime,
    time,
    timedelta,
    timezone as datetime_timezone,
)

from mimesis.compat import pytz
from mimesis.datasets import GMT_OFFSETS, TIMEZONES
from mimesis.enums import DurationUnit, TimestampFormat, TimezoneRegion
from mimesis.providers.base import BaseDataProvider
from mimesis.types import Date, DateTime, Time, Timestamp


__all__ = ["Datetime"]


def _datetime_window(days: int, seconds: int | None) -> timedelta:
    """Resolve the explicit seconds override and require a usable window."""
    window = timedelta(seconds=seconds) if seconds is not None else timedelta(days=days)
    if window < timedelta(seconds=1):
        raise ValueError("The datetime window must be at least one second")
    return window


class Datetime(BaseDataProvider):
    """Class for generating data related to the date and time."""

    # See: https://git.io/Jf15A
    _CURRENT_YEAR = datetime.now().year

    class Meta:
        name = "datetime"
        datafile = f"{name}.json"

    @staticmethod
    def bulk_create_datetimes(
        date_start: DateTime,
        date_end: DateTime,
        **kwargs: t.Any,
    ) -> list[DateTime]:
        """Bulk create datetime objects.

        This method creates a list of datetime objects from
        ``date_start`` to ``date_end``, including both endpoints when the
        step reaches ``date_end`` exactly. No value exceeds ``date_end``.

        You can use the following keyword arguments:

        * ``days``
        * ``hours``
        * ``minutes``
        * ``seconds``
        * ``microseconds``

        .. warning::

            Empty ``**kwargs`` produces **timedelta(0)** which obviously
            cannot be used as step, so you have to pass valid ``**kwargs``
            for :py:class:`datetime.timedelta` which will be used as a step
            by which ``date_start`` will be incremented until it reaches ``date_end``
            to avoid infinite loop which eventually leads to ``OverflowError``.

        See :py:class:`datetime.timedelta` for more details.

        :param date_start: Start of the range.
        :param date_end: End of the range.
        :param kwargs: Keyword arguments for :py:class:`datetime.timedelta`
        :return: List of datetime objects
        :raises ValueError: When ``date_start``/``date_end`` are not passed,
            when ``date_start`` is larger than ``date_end``, or when the given
            keywords for :py:class:`datetime.timedelta` represent a non-positive
            timedelta.
        """
        dt_objects = []

        if not date_start or not date_end:
            raise ValueError("You must pass date_start and date_end")

        if date_end < date_start:
            raise ValueError("date_start cannot be greater than date_end")

        step = timedelta(**kwargs)
        if step <= timedelta():
            raise ValueError("timedelta must be positive")

        while date_start <= date_end:
            dt_objects.append(date_start)
            if date_end - date_start < step:
                break
            date_start += step

        return dt_objects

    def week_date(self, start: int = 2017, end: int = _CURRENT_YEAR) -> str:
        """Generates week number with year.

        :param start: Starting year.
        :param end: Ending year.
        :return: Week number.
        """
        year = self.year(start, end)
        week = self.random.randint(1, 52)
        return f"{year}-W{week}"

    def day_of_week(self, abbr: bool = False) -> str:
        """Generates a random day of the week.

        :param abbr: Abbreviated day name.
        :return: Day of the week.
        """
        key = "abbr" if abbr else "name"
        days: list[str] = self._extract(["day", key])
        return self.random.choice(days)

    def month(self, abbr: bool = False) -> str:
        """Generates a random month of the year.

        :param abbr: Abbreviated month name.
        :return: Month name.
        """
        key = "abbr" if abbr else "name"
        months: list[str] = self._extract(["month", key])
        return self.random.choice(months)

    def year(self, minimum: int = 1990, maximum: int = _CURRENT_YEAR) -> int:
        """Generates a random year.

        :param minimum: Minimum value.
        :param maximum: Maximum value.
        :return: Year.
        """
        return self.random.randint(minimum, maximum)

    def periodicity(self) -> str:
        """Generates a random periodicity string.

        :return: Periodicity.
        """
        periodicity: list[str] = self._extract(["periodicity"])
        return self.random.choice(periodicity)

    def date(self, start: int = 2000, end: int = _CURRENT_YEAR) -> Date:
        """Generates a random date object.

        :param start: Minimum value of year.
        :param end: Maximum value of year.
        :return: Formatted date.
        """
        year = self.random.randint(start, end)
        month = self.random.randint(1, 12)
        day = self.random.randint(1, monthrange(year, month)[1])
        return date(year, month, day)

    def formatted_date(self, fmt: str = "", **kwargs: t.Any) -> str:
        """Generates a random date as a string.

        :param fmt: The format of date, if None then use standard
            accepted in the current locale.
        :param kwargs: Keyword arguments for :meth:`~.date()`
        :return: Formatted date.
        """
        date_obj = self.date(**kwargs)

        if not fmt:
            fmt = self._extract(["formats", "date"])

        return date_obj.strftime(fmt)

    def time(self) -> Time:
        """Generates a random time object.

        :return: ``datetime.time`` object.
        """
        return time(
            self.random.randint(0, 23),
            self.random.randint(0, 59),
            self.random.randint(0, 59),
            self.random.randint(0, 999999),
        )

    def formatted_time(self, fmt: str = "") -> str:
        """Generates formatted time as a string.

        :param fmt: The format of time, if None then use standard
            accepted in the current locale.
        :return: String formatted time.
        """
        time_obj = self.time()

        if not fmt:
            fmt = self._extract(["formats", "time"])
        return time_obj.strftime(fmt)

    def day_of_month(self) -> int:
        """Generates a random day of the month, from 1 to 31.

        :return: Random value from 1 to 31.
        """
        return self.random.randint(1, 31)

    def timezone(self, region: TimezoneRegion | None = None) -> str:
        """Generates a random timezone.

        :param region: Timezone region.
        :return: Timezone.
        """
        region_name = self.validate_enum(region, TimezoneRegion)
        return self.random.choice(
            [tz for tz in TIMEZONES if tz.startswith(region_name)]
        )

    def gmt_offset(self) -> str:
        """Generates a random GMT offset value.

        :return: GMT Offset.
        """
        return self.random.choice(GMT_OFFSETS)

    def datetime(
        self,
        start: int = _CURRENT_YEAR,
        end: int = _CURRENT_YEAR,
        timezone: str | None = None,
    ) -> DateTime:
        """Generates random datetime.

        :param start: Minimum value of year.
        :param end: Maximum value of year.
        :param timezone: Set custom timezone (pytz required).
        :return: Datetime
        """
        datetime_obj = datetime.combine(
            date=self.date(start, end),
            time=self.time(),
        )
        if timezone:
            if not pytz:
                raise ImportError("Timezone support requires the pytz package")
            tz = pytz.timezone(timezone)
            datetime_obj = tz.localize(datetime_obj)

        return datetime_obj

    def formatted_datetime(self, fmt: str = "", **kwargs: t.Any) -> str:
        """Generates datetime string in human-readable format.

        :param fmt: Custom format (default is format for current locale)
        :param kwargs: Keyword arguments for :meth:`~.datetime()`
        :return: Formatted datetime string.
        """
        dt_obj = self.datetime(**kwargs)

        if not fmt:
            date_fmt = self._extract(["formats", "date"])
            time_fmt = self._extract(["formats", "time"])
            fmt = f"{date_fmt} {time_fmt}"

        return dt_obj.strftime(fmt)

    def timestamp(
        self, fmt: TimestampFormat = TimestampFormat.POSIX, **kwargs: t.Any
    ) -> Timestamp:
        """Generates a random timestamp in the given format.

        Supported formats are:

        - TimestampFormat.POSIX
        - TimestampFormat.RFC_3339
        - TimestampFormat.ISO_8601

        RFC 3339 output uses UTC, converting timezone-aware datetimes before
        appending the ``Z`` suffix. POSIX timestamps are based on UTC as well, so
        they don't depend on the timezone of the machine.

        Example:
        >>> from mimesis import Datetime
        >>> from mimesis.enums import TimestampFormat
        >>> dt = Datetime()
        >>> dt.timestamp(fmt=TimestampFormat.POSIX)
        1697322442
        >>> dt.timestamp(fmt=TimestampFormat.RFC_3339)
        '2023-12-08T18:46:34Z'
        >>> dt.timestamp(fmt=TimestampFormat.ISO_8601)
        '2009-05-30T21:45:57.328600'

        :param fmt: Format of timestamp (Default is TimestampFormat.POSIX).
        :param kwargs: Kwargs for :meth:`~.datetime()`.
        :return: Timestamp.
        """
        fmt = TimestampFormat(self.validate_enum(fmt, TimestampFormat))
        stamp = self.datetime(**kwargs)

        if fmt == TimestampFormat.RFC_3339:
            if stamp.tzinfo is not None:
                stamp = stamp.astimezone(datetime_timezone.utc)
            return stamp.strftime("%Y-%m-%dT%H:%M:%SZ")
        if fmt == TimestampFormat.ISO_8601:
            return stamp.isoformat()
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=datetime_timezone.utc)
        return int(stamp.timestamp())

    def future_date(self, days: int = 30) -> Date:
        """Generates a random date in the future.

        :param days: Maximum number of days in the future.
        :return: A date object between tomorrow and `days` from now.
        """
        today = date.today()
        start = today + timedelta(days=1)
        end = today + timedelta(days=days)
        offset = self.random.randint(0, (end - start).days)
        return start + timedelta(days=offset)

    def future_datetime(
        self,
        days: int = 30,
        seconds: int | None = None,
        timezone: str | None = None,
    ) -> DateTime:
        """Generates a random datetime in the future.

        :param days: Maximum number of days in the future (ignored if seconds is set).
        :param seconds: Maximum number of seconds in the future (overrides days).
        :param timezone: Set custom timezone (pytz required).
        :return: A datetime object between now and the specified time in the future.
        :raises ValueError: If the requested window is shorter than one second.
        """
        now = datetime.now(datetime_timezone.utc if timezone else None)
        start_dt = now + timedelta(seconds=1)
        window = _datetime_window(days, seconds)
        end_dt = now + window
        delta_seconds = self.random.randint(0, int((end_dt - start_dt).total_seconds()))
        result = start_dt + timedelta(seconds=delta_seconds)

        if timezone:
            if not pytz:
                raise ImportError("Timezone support requires the pytz package")
            tz = pytz.timezone(timezone)
            result = result.astimezone(tz)

        return result

    def past_date(self, days: int = 30) -> Date:
        """Generates a random date in the past.

        :param days: Maximum number of days in the past.
        :return: A date object between `days` ago and yesterday.
        """
        today = date.today()
        start = today - timedelta(days=days)
        end = today - timedelta(days=1)
        offset = self.random.randint(0, (end - start).days)
        return start + timedelta(days=offset)

    def past_datetime(
        self,
        days: int = 30,
        seconds: int | None = None,
        timezone: str | None = None,
    ) -> DateTime:
        """Generates a random datetime in the past.

        :param days: Maximum number of days in the past (ignored if seconds is set).
        :param seconds: Maximum number of seconds in the past (overrides days).
        :param timezone: Set custom timezone (pytz required).
        :return: A datetime object between the specified time ago and now.
        :raises ValueError: If the requested window is shorter than one second.
        """
        now = datetime.now(datetime_timezone.utc if timezone else None)
        window = _datetime_window(days, seconds)
        start_dt = now - window
        end_dt = now - timedelta(seconds=1)
        delta_seconds = self.random.randint(0, int((end_dt - start_dt).total_seconds()))
        result = start_dt + timedelta(seconds=delta_seconds)

        if timezone:
            if not pytz:
                raise ImportError("Timezone support requires the pytz package")
            tz = pytz.timezone(timezone)
            result = result.astimezone(tz)

        return result

    def duration(
        self,
        min_duration: int = 1,
        max_duration: int = 10,
        duration_unit: DurationUnit | None = DurationUnit.MINUTES,
    ) -> timedelta:
        """Generate a random duration.

        The default duration unit is Duration.MINUTES.

        When the duration unit is None, then random
        duration from DurationUnit is chosen.

        A timedelta object represents a duration, the difference
        between two datetime or date instances.

        :param min_duration: Minimum duration.
        :param max_duration: Maximum duration.
        :param duration_unit: Duration unit.
        :return: Duration as timedelta.
        """
        if not isinstance(min_duration, int) or not isinstance(max_duration, int):
            raise TypeError("min_duration and max_duration must be integers")

        if min_duration > max_duration:
            raise ValueError("min_duration must be less than or equal to max_duration")

        unit = self.validate_enum(duration_unit, DurationUnit)
        return timedelta(**{unit: self.random.randint(min_duration, max_duration)})
