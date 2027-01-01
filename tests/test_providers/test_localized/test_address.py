import re

import pytest

from mimesis import Address
from mimesis.datasets import (
    CALLING_CODES,
    CONTINENT_CODES,
    COUNTRY_CODES,
    IATA_CODES,
    ICAO_CODES,
)
from mimesis.enums import CountryCode
from mimesis.exceptions import NonEnumerableError

from .. import patterns


class TestAddress:
    @pytest.fixture
    def _address(self):
        return Address()

    def test_str(self, address):
        assert re.match(patterns.DATA_PROVIDER_STR_REGEX, str(address))

    def test_street_number(self, _address):
        result = _address.street_number()
        assert re.match(r"[0-9]{1,5}$", result)

    @pytest.mark.parametrize("dms", [True, False])
    def test__get_fs(self, _address, dms):
        latitude = _address._get_fs("lt", dms=dms)
        assert latitude
        longitude = _address._get_fs("lg", dms=dms)
        assert longitude

    def test_latitude(self, _address):
        result = _address.latitude()
        assert isinstance(result, float)
        assert result <= 90
        assert result >= -90

        dms = _address.latitude(dms=True)
        assert isinstance(dms, str)

    def test_longitude(self, _address):
        result = _address.longitude()
        assert isinstance(result, float)
        assert result <= 180
        assert result >= -180

        dms = _address.longitude(dms=True)
        assert isinstance(dms, str)

    def test_coordinates(self, _address):
        result = _address.coordinates()
        assert isinstance(result, dict)

        latitude = result["latitude"]
        assert isinstance(latitude, float)
        assert latitude <= 90
        assert latitude >= -90

        longitude = result["longitude"]
        assert isinstance(longitude, float)
        assert longitude <= 180
        assert longitude >= -180

        coord = _address.coordinates(dms=True)
        assert isinstance(coord["longitude"], str)
        assert isinstance(coord["latitude"], str)

    def test_street_name(self, address):
        result = address.street_name()
        assert result in address._dataset["street"]["name"]

    def test_street_suffix(self, address):
        result = address.street_suffix()
        assert result in address._dataset["street"]["suffix"]

    def test_address(self, address):
        result = address.address()
        assert isinstance(result, str)
        assert result is not None

    def test_secondary_address(self, _address):
        result = _address.secondary_address()
        assert isinstance(result, str)
        assert len(result) > 0
        valid_prefixes = ("Apt.", "Suite", "Unit", "PO Box")
        has_valid_format = any(
            result.startswith(p) for p in valid_prefixes
        ) or re.match(r"^\d+\s[A-Z]$", result)
        assert has_valid_format, f"Invalid secondary address format: {result}"

    @pytest.mark.parametrize(
        "abbr, key",
        [
            (False, "name"),
            (True, "abbr"),
        ],
    )
    def test_state(self, address, abbr, key):
        result = address.state(abbr=abbr)
        assert result in address._dataset["state"][key]

    @pytest.mark.parametrize(
        "alias, abbr",
        [
            ("province", True),
            ("region", True),
            ("federal_subject", True),
            ("prefecture", True),
        ],
    )
    def test_state_aliases_abbreviated(self, address, alias, abbr):
        method = getattr(address, alias)
        result = method(abbr=abbr)
        assert result in address._dataset["state"]["abbr"]

    @pytest.mark.parametrize(
        "alias",
        [
            "province",
            "region",
            "federal_subject",
            "prefecture",
        ],
    )
    def test_state_aliases(self, address, alias):
        result = getattr(address, alias)()
        assert result in address._dataset["state"]["name"]

    def test_postal_code(self, address):
        result = address.postal_code()
        current_locale = address.get_current_locale()

        if current_locale in patterns.POSTAL_CODE_REGEX:
            assert re.match(patterns.POSTAL_CODE_REGEX[current_locale], result)
        else:
            assert re.match(patterns.POSTAL_CODE_REGEX["default"], result)

    def test_zip_code(self, address):
        assert address.zip_code()

    def test_country(self, address):
        country = address.country()
        assert country in address._extract(["country", "name"])

    def test_country_for_current_locale(self, address):
        country = address.default_country()
        assert country in address._extract(["country", "current_locale"])

    @pytest.mark.parametrize(
        "code, length",
        [
            (CountryCode.A2, 2),
            (CountryCode.A3, 3),
            (CountryCode.NUMERIC, 3),
            (CountryCode.IOC, 3),
            (CountryCode.FIFA, 3),
            (None, [2, 3]),
        ],
    )
    def test_country_code(self, _address, code, length):
        iso = _address.country_code(code=code)

        if code is not None:
            assert iso in COUNTRY_CODES[code.value]

        assert len(iso) == length or len(iso) in length

        with pytest.raises(NonEnumerableError):
            _address.country_code(code="nil")

    @pytest.mark.parametrize(
        "code, current, withdrawn",
        [
            (CountryCode.A2, {"BQ", "CW", "SX"}, {"AN"}),
            (CountryCode.A3, {"BES", "CUW", "SXM"}, {"ANT"}),
            (CountryCode.NUMERIC, {"531", "534", "535", "729"}, {"530", "736"}),
        ],
    )
    def test_country_codes_match_iso_3166(self, code, current, withdrawn):
        codes = COUNTRY_CODES[code.value]

        assert len(codes) == len(set(codes)) == 249
        assert current <= set(codes)
        assert withdrawn.isdisjoint(codes)

    def test_city(self, address):
        result = address.city()
        assert result in address._dataset["city"]

    def test_continent(self, address):
        result = address.continent()
        assert result in address._dataset["continent"]

        result = address.continent(code=True)
        assert result in CONTINENT_CODES

    def test_calling_code(self, _address):
        result = _address.calling_code()
        assert result is not None
        assert result in CALLING_CODES

    def test_isd_code(self, _address):
        result = _address.isd_code()
        assert result is not None
        assert result in CALLING_CODES

    def test_country_emoji_flag(self, _address):
        emoji_flag = _address.country_emoji_flag()
        assert isinstance(emoji_flag, str)

        def is_emoji_flag(char):
            return (
                "\U0001f1e0" <= char <= "\U0001f1ff"
                or "\U0001f3f4" <= char <= "\U0001f3ff"
            )

        assert all(is_emoji_flag(char) for char in emoji_flag)

    def test_icao_code(self, address):
        result = address.icao_code()
        assert result in ICAO_CODES

    def test_iata_code(self, address):
        result = address.iata_code()
        assert result in IATA_CODES


class TestSeededAddress:
    @pytest.fixture
    def a1(self, seed):
        return Address(seed=seed)

    @pytest.fixture
    def a2(self, seed):
        return Address(seed=seed)

    def test_street_number(self, a1, a2):
        assert a1.street_number() == a2.street_number()
        assert a1.street_number(maximum=42) == a2.street_number(maximum=42)

    def test_latitude(self, a1, a2):
        assert a1.latitude() == a2.latitude()

    def test_longitude(self, a1, a2):
        assert a1.longitude() == a2.longitude()

    def test_coordinates(self, a1, a2):
        assert a1.coordinates() == a2.coordinates()

    def test_street_name(self, a1, a2):
        assert a1.street_name() == a2.street_name()

    def test_street_suffix(self, a1, a2):
        assert a1.street_suffix() == a2.street_suffix()

    def test_address(self, a1, a2):
        assert a1.address() == a2.address()

    def test_secondary_address(self, a1, a2):
        assert a1.secondary_address() == a2.secondary_address()

    def test_state(self, a1, a2):
        assert a1.state() == a2.state()
        assert a1.state(abbr=True) == a2.state(abbr=True)

    def test_postal_code(self, a1, a2):
        assert a1.postal_code() == a2.postal_code()

    def test_zip_code(self, a1, a2):
        assert a1.zip_code() == a2.zip_code()

    def test_country(self, a1, a2):
        assert a1.country() == a2.country()

    def test_country_for_current_locale(self, a1, a2):
        assert a1.default_country() == a2.default_country()

    def test_country_iso(self, a1, a2):
        assert a1.country_code() == a2.country_code()
        assert a1.country_code(code=CountryCode.A3) == a2.country_code(
            code=CountryCode.A3
        )

    def test_city(self, a1, a2):
        assert a1.city() == a2.city()

    def test_continent(self, a1, a2):
        assert a1.continent() == a2.continent()
        assert a1.continent(code=True) == a2.continent(code=True)

    def test_calling_code(self, a1, a2):
        assert a1.calling_code() == a2.calling_code()

    def test_isd_code(self, a1, a2):
        assert a1.isd_code() == a2.isd_code()

    def test_country_emoji_flag(self, a1, a2):
        assert a1.country_emoji_flag() == a2.country_emoji_flag()

    def test_icao_code(self, a1, a2):
        assert a1.icao_code() == a2.icao_code()

    def test_iata_code(self, a1, a2):
        assert a1.iata_code() == a2.iata_code()


@pytest.mark.parametrize(
    "fn_args, dms",
    [
        ([-86.761305, "lt"], "86º45'40.698\"S"),
        ([-110.424307, "lg"], "110º25'27.505\"W"),
        ([-93.35, "lg"], "93º21'0.000\"W"),
        ([2.65, "lt"], "2º39'0.000\"N"),
        ([12.9999999, "lg"], "13º0'0.000\"E"),
        ([12.999999, "lg"], "12º59'59.996\"E"),
    ],
)
def test_dd_to_dms(address, fn_args, dms):
    assert address._dd_to_dms(*fn_args) == dms
