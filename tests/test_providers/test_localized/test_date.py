import datetime
import re

import pytest

from mimesis import Datetime
from mimesis.datasets import GMT_OFFSETS, TIMEZONES
from mimesis.enums import DurationUnit, TimestampFormat, TimezoneRegion
from mimesis.exceptions import NonEnumerableError

from .. import patterns


class TestDatetime:
    @pytest.fixture
    def _datetime(self):
        return Datetime()

    def test_str(self, dt):
        assert re.match(patterns.DATA_PROVIDER_STR_REGEX, str(dt))

    @pytest.mark.parametrize(
        "days, objects_count",
        [
            (7, 169),
            (14, 337),
            (28, 673),
        ],
    )
    def test_bulk_create_datetimes(self, _datetime, days, objects_count):
        date_start = datetime.datetime.now()
        date_end = date_start + datetime.timedelta(days=days)
        datetime_objects = _datetime.bulk_create_datetimes(
            date_start=date_start,
            date_end=date_end,
            minutes=60,
        )
        assert len(datetime_objects) == objects_count

    @pytest.mark.parametrize(
        "start, end, step, expected",
        [
            (
                datetime.datetime(2020, 1, 1),
                datetime.datetime(2020, 1, 1, 3),
                {"hours": 1},
                [datetime.datetime(2020, 1, 1, hour) for hour in range(4)],
            ),
            (
                datetime.datetime(2020, 1, 1),
                datetime.datetime(2020, 1, 1, 2, 30),
                {"hours": 1},
                [datetime.datetime(2020, 1, 1, hour) for hour in range(3)],
            ),
            (
                datetime.datetime(2020, 1, 1),
                datetime.datetime(2020, 1, 1),
                {"hours": 1},
                [datetime.datetime(2020, 1, 1)],
            ),
            (
                datetime.datetime(2020, 1, 1),
                datetime.datetime(2020, 1, 1, 1),
                {"hours": 2},
                [datetime.datetime(2020, 1, 1)],
            ),
            (
                datetime.datetime.max - datetime.timedelta(microseconds=2),
                datetime.datetime.max,
                {"microseconds": 1},
                [
                    datetime.datetime.max - datetime.timedelta(microseconds=i)
                    for i in (2, 1, 0)
                ],
            ),
            (
                datetime.datetime.max - datetime.timedelta(microseconds=1),
                datetime.datetime.max,
                {"days": 1},
                [datetime.datetime.max - datetime.timedelta(microseconds=1)],
            ),
            (
                datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc),
                datetime.datetime(2020, 1, 1, 1, tzinfo=datetime.timezone.utc),
                {"hours": 1},
                [
                    datetime.datetime(2020, 1, 1, hour, tzinfo=datetime.timezone.utc)
                    for hour in (0, 1)
                ],
            ),
        ],
    )
    def test_bulk_create_datetimes_stays_within_bounds(
        self, start, end, step, expected
    ):
        assert Datetime.bulk_create_datetimes(start, end, **step) == expected

    def test_bulk_create_datetimes_error(self, _datetime):
        date_start = datetime.datetime.now()
        date_end = date_start - datetime.timedelta(days=7)

        with pytest.raises(ValueError):
            _datetime.bulk_create_datetimes(date_start, date_end)

        with pytest.raises(ValueError, match="You must pass"):
            _datetime.bulk_create_datetimes(None, None)

        with pytest.raises(ValueError, match="You must pass"):
            _datetime.bulk_create_datetimes(date_start, None)

        with pytest.raises(ValueError, match="You must pass"):
            _datetime.bulk_create_datetimes(None, date_start)

        # Empty **kwargs for timedelta must raise an error.
        with pytest.raises(ValueError):
            _datetime.bulk_create_datetimes(
                date_start, date_start + datetime.timedelta(days=1)
            )

    def test_year(self, _datetime):
        result = _datetime.year(minimum=2000, maximum=_datetime._CURRENT_YEAR)
        assert result >= 2000
        assert result <= _datetime._CURRENT_YEAR

    def test_gmt_offset(self, _datetime):
        result = _datetime.gmt_offset()
        assert result in GMT_OFFSETS

    def test_day_of_month(self, _datetime):
        result = _datetime.day_of_month()
        assert 1 <= result <= 31

    def test_date(self, dt):
        date_object = dt.date(start=dt._CURRENT_YEAR, end=dt._CURRENT_YEAR)
        assert isinstance(date_object, datetime.date)
        assert date_object.year == dt._CURRENT_YEAR

    def test_formatted_date(self, _datetime):
        fmt_date = _datetime.formatted_date("%Y", start=2000, end=2000)
        assert fmt_date == "2000"
        assert isinstance(fmt_date, str)

    def test_formatted_datetime(self, dt):
        year, hour = dt.formatted_datetime("%Y %H", start=2000, end=2000).split(" ")
        assert int(year.strip()) == 2000
        assert int(hour.strip()) <= 23
        assert isinstance(year, str)

        result = dt.formatted_datetime(fmt="")
        assert result

    def test_time(self, dt):
        default = dt.time()
        assert isinstance(default, datetime.time)

    def test_formatted_time(self, dt):
        default = dt.formatted_time()
        assert isinstance(default, str)

    def test_formatted_time_custom_format(self, _datetime, monkeypatch):
        monkeypatch.setattr(_datetime, "time", lambda: datetime.time(9, 7, 5))
        assert _datetime.formatted_time(fmt="%H-%M") == "09-07"

    def test_calendar_data(self, dt):
        for key, size in (("day", 7), ("month", 12)):
            for form in ("name", "abbr"):
                names = dt._dataset[key][form]
                assert isinstance(names, list)
                assert len(names) == size
                assert all(isinstance(name, str) and name.strip() for name in names)

    def test_day_of_week(self, dt):
        result = dt.day_of_week()
        assert result in dt._dataset["day"]["name"]

        result_abbr = dt.day_of_week(abbr=True)
        assert result_abbr in dt._dataset["day"]["abbr"]

    def test_month(self, dt):
        assert dt.month() in dt._dataset["month"]["name"]
        assert dt.month(abbr=True) in dt._dataset["month"]["abbr"]

    def test_periodicity(self, dt):
        result = dt.periodicity()
        assert result in dt._dataset["periodicity"]

    @pytest.mark.parametrize(
        "region",
        [
            TimezoneRegion.AFRICA,
            TimezoneRegion.AMERICA,
            TimezoneRegion.ANTARCTICA,
            TimezoneRegion.ARCTIC,
            TimezoneRegion.ASIA,
            TimezoneRegion.ATLANTIC,
            TimezoneRegion.AUSTRALIA,
            TimezoneRegion.EUROPE,
            TimezoneRegion.INDIAN,
            TimezoneRegion.PACIFIC,
        ],
    )
    def test_timezone(self, _datetime, region):
        result = _datetime.timezone(region=region)
        assert result in TIMEZONES
        assert result.startswith(region.value)

    def test_timezone_without_region(self, _datetime):
        result = _datetime.timezone()
        region = result.split("/")[0]
        assert region in {tz.split("/")[0] for tz in TIMEZONES}

    @pytest.mark.parametrize(
        "fmt, out_type, kwargs",
        [
            (TimestampFormat.POSIX, int, {}),
            (TimestampFormat.RFC_3339, str, {"start": 2023, "end": 2023}),
            (TimestampFormat.ISO_8601, str, {}),
        ],
    )
    def test_timestamp(self, _datetime, fmt, out_type, kwargs):
        result = _datetime.timestamp(fmt=fmt, **kwargs)
        assert result is not None
        assert isinstance(result, out_type)

        start = kwargs.get("start")
        end = kwargs.get("end")

        if start and end:
            year = int(result[:4])
            assert start <= year <= end

        with pytest.raises(NonEnumerableError):
            _datetime.timestamp(fmt="Blabla")

    @pytest.mark.parametrize(
        "timezone, day, expected",
        [
            (
                "Asia/Kolkata",
                datetime.date(2024, 1, 1),
                "2023-12-31T18:45:30Z",
            ),
            (
                "America/New_York",
                datetime.date(2024, 1, 1),
                "2024-01-01T05:15:30Z",
            ),
            (
                "America/New_York",
                datetime.date(2024, 7, 1),
                "2024-07-01T04:15:30Z",
            ),
            ("UTC", datetime.date(2024, 1, 1), "2024-01-01T00:15:30Z"),
            (None, datetime.date(2024, 1, 1), "2024-01-01T00:15:30Z"),
        ],
    )
    def test_rfc3339_timestamp_preserves_instant(
        self, _datetime, mocker, timezone, day, expected
    ):
        mocker.patch.object(_datetime, "date", return_value=day)
        mocker.patch.object(
            _datetime, "time", return_value=datetime.time(0, 15, 30, 123456)
        )

        result = _datetime.timestamp(fmt=TimestampFormat.RFC_3339, timezone=timezone)

        assert result == expected

    @pytest.mark.parametrize(
        "timezone, day, expected",
        [
            (None, datetime.date(2024, 7, 1), 1719792930),
            ("UTC", datetime.date(2024, 7, 1), 1719792930),
            ("Asia/Kolkata", datetime.date(2024, 7, 1), 1719773130),
            (None, datetime.date(1960, 5, 17), -303781470),
            ("UTC", datetime.date(1960, 5, 17), -303781470),
        ],
    )
    def test_posix_timestamp_is_utc_based(
        self, _datetime, mocker, timezone, day, expected
    ):
        mocker.patch.object(_datetime, "date", return_value=day)
        mocker.patch.object(_datetime, "time", return_value=datetime.time(0, 15, 30))

        result = _datetime.timestamp(fmt=TimestampFormat.POSIX, timezone=timezone)

        assert result == expected

    @pytest.mark.parametrize(
        "stamp, expected",
        [
            (datetime.datetime(1969, 12, 31, 23, 59, 59, 500000), -1),
            (datetime.datetime(1970, 1, 1, 0, 0, 0, 500000), 0),
            (datetime.datetime.max, 253402300799),
        ],
    )
    def test_posix_timestamp_discards_microseconds(
        self, _datetime, mocker, stamp, expected
    ):
        mocker.patch.object(_datetime, "datetime", return_value=stamp)

        assert _datetime.timestamp(fmt=TimestampFormat.POSIX) == expected

    @pytest.mark.parametrize(
        "start, end, timezone",
        [
            (2014, 2019, "Europe/Paris"),
            (2014, 2019, None),
        ],
    )
    def test_datetime(self, _datetime, start, end, timezone):
        dt_obj = _datetime.datetime(start=start, end=end, timezone=timezone)

        assert start <= dt_obj.year <= end
        assert isinstance(dt_obj, datetime.datetime)

        if timezone:
            assert dt_obj.tzinfo is not None
        else:
            assert dt_obj.tzinfo is None

    @pytest.mark.parametrize(
        "start, end",
        [
            (2018, 2018),
            (2019, 2019),
        ],
    )
    def test_formatted_date_with_year_range(self, _datetime, start, end):
        dt_str = _datetime.formatted_date(fmt="%Y", start=start, end=end)
        assert isinstance(dt_str, str)
        assert start <= int(dt_str) <= end

        dt_without_fmt = _datetime.formatted_date(fmt=None, start=start, end=end)
        assert dt_without_fmt

    def test_formatted_datetime_without_fmt(self, dt, monkeypatch):
        value = datetime.datetime(2020, 3, 5, 9, 7, 5)
        monkeypatch.setattr(dt, "datetime", lambda: value)
        formats = dt._dataset["formats"]
        expected = value.strftime(f"{formats['date']} {formats['time']}")
        assert dt.formatted_datetime(fmt=None) == expected

    def test_week_date(self, _datetime):
        result = _datetime.week_date(start=2017, end=_datetime._CURRENT_YEAR)
        result = result.replace("-", " ").replace("W", "")
        year, week = result.split(" ")

        assert (int(year) >= 2017) and (int(year) <= _datetime._CURRENT_YEAR)
        assert int(week) <= 52

    @pytest.mark.parametrize(
        "min_duration, max_duration, duration_unit",
        [
            (1, 10, DurationUnit.WEEKS),
            (1, 10, DurationUnit.DAYS),
            (1, 10, DurationUnit.HOURS),
            (1, 10, DurationUnit.MINUTES),
            (1, 10, DurationUnit.SECONDS),
            (1, 10, DurationUnit.MILLISECONDS),
            (1, 10, DurationUnit.MICROSECONDS),
            (1, 10, None),
        ],
    )
    def test_duration(self, _datetime, min_duration, max_duration, duration_unit):
        result = _datetime.duration(
            min_duration=min_duration,
            max_duration=max_duration,
            duration_unit=duration_unit,
        )
        assert isinstance(result, datetime.timedelta)

    def test_duration_error(self, _datetime):
        with pytest.raises(ValueError):
            _datetime.duration(
                min_duration=10,
                max_duration=1,
                duration_unit=DurationUnit.WEEKS,
            )

        with pytest.raises(NonEnumerableError):
            _datetime.duration(
                min_duration=10,
                max_duration=10,
                duration_unit="Blabla",
            )

        with pytest.raises(TypeError):
            _datetime.duration(
                min_duration=10.5,
                max_duration=10.9,
                duration_unit=DurationUnit.WEEKS,
            )

        with pytest.raises(TypeError, match="must be integers"):
            _datetime.duration(min_duration="a", max_duration=5)

    @pytest.mark.parametrize("days", [7, 30, 90])
    def test_future_date(self, _datetime, days):
        today = datetime.date.today()
        result = _datetime.future_date(days=days)
        assert isinstance(result, datetime.date)
        assert result > today
        assert result <= today + datetime.timedelta(days=days)

    @pytest.mark.parametrize(
        "days, timezone",
        [
            (30, None),
            (30, "Europe/Paris"),
        ],
    )
    def test_future_datetime(self, _datetime, days, timezone):
        now = datetime.datetime.now(datetime.timezone.utc if timezone else None)
        result = _datetime.future_datetime(days=days, timezone=timezone)
        assert isinstance(result, datetime.datetime)
        assert result > now
        if timezone:
            assert result.tzinfo is not None
        else:
            assert result.tzinfo is None

    @pytest.mark.parametrize("days", [7, 30, 90])
    def test_past_date(self, _datetime, days):
        today = datetime.date.today()
        result = _datetime.past_date(days=days)
        assert isinstance(result, datetime.date)
        assert result < today
        assert result >= today - datetime.timedelta(days=days)

    @pytest.mark.parametrize(
        "days, timezone",
        [
            (30, None),
            (30, "Europe/Paris"),
        ],
    )
    def test_past_datetime(self, _datetime, days, timezone):
        now = datetime.datetime.now(datetime.timezone.utc if timezone else None)
        result = _datetime.past_datetime(days=days, timezone=timezone)
        assert isinstance(result, datetime.datetime)
        assert result < now
        if timezone:
            assert result.tzinfo is not None
        else:
            assert result.tzinfo is None

    def test_datetime_timezone_window(self, _datetime):
        before = datetime.datetime.now(datetime.timezone.utc)
        future = _datetime.future_datetime(seconds=1, timezone="Asia/Tokyo")
        past = _datetime.past_datetime(seconds=1, timezone="Pacific/Honolulu")
        after = datetime.datetime.now(datetime.timezone.utc)

        second = datetime.timedelta(seconds=1)
        assert before <= future - second <= after
        assert before <= past + second <= after

    def test_future_datetime_no_pytz(self, _datetime, mocker):
        mocker.patch("mimesis.providers.date.pytz", None)
        with pytest.raises(
            ImportError, match="Timezone support requires the pytz package"
        ):
            _datetime.future_datetime(timezone="Europe/Paris")

    def test_past_datetime_no_pytz(self, _datetime, mocker):
        mocker.patch("mimesis.providers.date.pytz", None)
        with pytest.raises(
            ImportError, match="Timezone support requires the pytz package"
        ):
            _datetime.past_datetime(timezone="Europe/Paris")

    def test_datetime_no_pytz(self, _datetime, mocker):
        mocker.patch("mimesis.providers.date.pytz", None)
        with pytest.raises(
            ImportError, match="Timezone support requires the pytz package"
        ):
            _datetime.datetime(timezone="Europe/Paris")

    def test_future_datetime_seconds(self, _datetime):
        now = datetime.datetime.now()
        result = _datetime.future_datetime(seconds=60)
        assert isinstance(result, datetime.datetime)
        assert result > now
        # Allow clock skew between this ``now`` and the provider's internal ``now``.
        assert (result - now).total_seconds() <= 61

    def test_past_datetime_seconds(self, _datetime):
        now = datetime.datetime.now()
        result = _datetime.past_datetime(seconds=120)
        assert isinstance(result, datetime.datetime)
        assert result < now
        # Allow clock skew between this ``now`` and the provider's internal ``now``.
        assert (now - result).total_seconds() <= 121


class TestSeededDatetime:
    @pytest.fixture
    def d1(self, seed):
        return Datetime(seed=seed)

    @pytest.fixture
    def d2(self, seed):
        return Datetime(seed=seed)

    def test_year(self, d1, d2):
        assert d1.year() == d2.year()
        assert d1.year(1942, 2048) == d2.year(1942, 2048)

    def test_gmt_offset(self, d1, d2):
        assert d1.gmt_offset() == d2.gmt_offset()

    def test_day_of_month(self, d1, d2):
        assert d1.day_of_month() == d2.day_of_month()

    def test_date(self, d1, d2):
        assert d1.date() == d2.date()
        assert d1.date(start=1024, end=2048) == d2.date(start=1024, end=2048)

    def test_formatted_date(self, d1, d2):
        assert d1.formatted_date() == d2.formatted_date()
        assert d1.formatted_date(start=1024, end=2048) == d2.formatted_date(
            start=1024, end=2048
        )

    def test_time(self, d1, d2):
        assert d1.time() == d2.time()

    def test_formatted_time(self, d1, d2):
        assert d1.formatted_time() == d2.formatted_time()

    def test_day_of_week(self, d1, d2):
        assert d1.day_of_week() == d2.day_of_week()
        assert d1.day_of_week(abbr=True) == d2.day_of_week(abbr=True)

    def test_month(self, d1, d2):
        assert d1.month() == d2.month()
        assert d1.month(abbr=True) == d2.month(abbr=True)

    def test_periodicity(self, d1, d2):
        assert d1.periodicity() == d2.periodicity()

    def test_timezone(self, d1, d2):
        assert d1.timezone() == d2.timezone()
        assert d1.timezone(region=None) == d2.timezone(region=None)
        assert d1.timezone(region=TimezoneRegion.EUROPE) == d2.timezone(
            region=TimezoneRegion.EUROPE
        )

    @pytest.mark.parametrize("fmt", TimestampFormat)
    def test_timestamp(self, d1, d2, fmt):
        assert d1.timestamp(fmt) == d2.timestamp(fmt)

    def test_formatted_datetime(self, d1, d2):
        assert d1.formatted_datetime() == d2.formatted_datetime()

    def test_week_date(self, d1, d2):
        assert d1.week_date() == d2.week_date()
        assert d1.week_date(start=2007, end=2018) == d2.week_date(start=2007, end=2018)

    def test_bulk_create_datetimes(self, d1, d2):
        date_start = datetime.datetime.now()
        date_end = date_start + datetime.timedelta(days=7)
        assert d1.bulk_create_datetimes(
            date_start, date_end, minutes=10
        ) == d2.bulk_create_datetimes(date_start, date_end, minutes=10)

    def test_duratioh(self, d1, d2):
        assert d1.duration() == d2.duration()
        assert d1.duration(10, 20, DurationUnit.WEEKS) == d2.duration(
            10, 20, DurationUnit.WEEKS
        )

    def test_future_date(self, d1, d2):
        assert d1.future_date() == d2.future_date()
        assert d1.future_date(days=7) == d2.future_date(days=7)

    def test_future_datetime(self, d1, d2):
        r1 = d1.future_datetime().replace(microsecond=0)
        r2 = d2.future_datetime().replace(microsecond=0)
        assert r1 == r2

    def test_past_date(self, d1, d2):
        assert d1.past_date() == d2.past_date()
        assert d1.past_date(days=7) == d2.past_date(days=7)

    def test_past_datetime(self, d1, d2):
        r1 = d1.past_datetime().replace(microsecond=0)
        r2 = d2.past_datetime().replace(microsecond=0)
        assert r1 == r2
