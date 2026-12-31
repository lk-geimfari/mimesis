import re
from datetime import date, datetime

import pytest

from mimesis import Person, random
from mimesis.datasets import BLOOD_GROUPS, GENDER_CODES, GENDER_SYMBOLS
from mimesis.enums import Gender, TitleType
from mimesis.exceptions import NonEnumerableError
from mimesis.locales import Locale

from .. import patterns


class TestPerson:
    @pytest.fixture
    def _person(self):
        return Person()

    def test_str(self, person):
        assert re.match(patterns.DATA_PROVIDER_STR_REGEX, str(person))

    @pytest.mark.parametrize(
        "min_year, max_year",
        [
            (1900, 1950),
            (1951, 2001),
            (2001, 2023),
        ],
    )
    def test_birthdate(self, _person, min_year, max_year):
        birthdate = _person.birthdate(min_year, max_year)
        assert min_year <= birthdate.year <= max_year
        assert isinstance(birthdate, date)

    @pytest.mark.parametrize(
        "min_year, max_year",
        [
            (1899, 1950),
            (2000, 1990),
            (datetime.now().year + 1, datetime.now().year + 3),
        ],
    )
    def test_birthdate_with_invalid_params(self, _person, min_year, max_year):
        with pytest.raises(ValueError):
            _person.birthdate(min_year, max_year)

    def test_is_leap_year(self, _person):
        assert _person._is_leap_year(2024)

    def test_password(self, _person):
        result = _person.password(length=15)
        assert len(result) == 15

        result = _person.password(hashed=True)
        assert len(result) == 64

    @pytest.mark.parametrize(
        "mask",
        [
            "C-d",
            "C.d",
            "C_d",
            "CC-d",
            "CC.d",
            "CC_d",
            "Cd",
            "l-d",
            "l.d",
            "l_d",
            "ld",
            None,
        ],
    )
    def test_username(self, _person, mask):
        template_patterns = {
            "C-d": r"^[A-Z][a-z]+-[0-9]+$",
            "C.d": r"^[A-Z][a-z]+\.[0-9]+$",
            "C_d": r"^[A-Z][a-z]+_[0-9]+$",
            "CC-d": r"^[A-Z][a-z]+[A-Z][a-z]+-[0-9]+$",
            "CC.d": r"^[A-Z][a-z]+[A-Z][a-z]+\.[0-9]+$",
            "CC_d": r"^[A-Z][a-z]+[A-Z][a-z]+_[0-9]+$",
            "Cd": r"^[A-Z][a-z]+[0-9]+$",
            "l-d": r"^[a-z]+-[0-9]+$",
            "l.d": r"^[a-z]+\.[0-9]+$",
            "l_d": r"^[a-z]+_[0-9]+$",
            "ld": r"^[a-z]+[0-9]+$",
            None: r"^[A-Za-z]{2,}[\.\-\_]?[0-9]+$",
        }

        result = _person.username(mask=mask)
        assert re.match(template_patterns[mask], result)

    def test_username_drange(self, _person):
        username = _person.username(mask="U.d", drange=(1000, 2000))
        username, digits = username.split(".")
        assert 1000 <= int(digits.strip()) <= 2000

        with pytest.raises(ValueError):
            _person.username(drange=(1000, 2000, 3000))  # type: ignore[arg-type]

    def test_username_unsupported_mask(self, _person):
        with pytest.raises(ValueError):
            _person.username(mask="cda")

    def test_email(self, _person):
        result = _person.email()
        assert re.match(patterns.EMAIL_REGEX, result)

        domains = ["@example.com", "example.com"]
        result = _person.email(domains=domains)
        assert re.match(patterns.EMAIL_REGEX, result)
        assert result.split("@")[1] == "example.com"

    def test_email_unique(self, _person, monkeypatch):
        monkeypatch.setattr(random, "global_seed", None)
        emails = {
            _person.email(domains=["example.com"], unique=True) for _ in range(100)
        }
        assert len(emails) == 100
        assert all(email.endswith("@example.com") for email in emails)

    def test_email_unique_seed(self):
        person = Person(seed=1)
        with pytest.raises(ValueError):
            person.email(unique=True)

    def test_height(self, _person):
        result = _person.height(minimum=1.60, maximum=1.90)
        assert 1.6 <= float(result) <= 1.9
        assert isinstance(result, str)

    def test_weight(self, _person):
        result = _person.weight(minimum=40, maximum=60)
        assert 40 <= result <= 60

    def test_blood_type(self, _person):
        result = _person.blood_type()
        assert result in BLOOD_GROUPS

    def test_identifier(self, _person):
        result = _person.identifier()
        mask = "##-##/##"
        assert len(mask) == len(result)

        result = _person.identifier(mask="##-##/## @@")
        suffix = result.split(" ")[1]
        assert suffix.isalpha()

    @pytest.mark.parametrize(
        "gender",
        [
            Gender.FEMALE,
            Gender.MALE,
        ],
    )
    def test_name(self, person, gender):
        result = person.name(gender=gender)
        assert result in person._dataset["names"][gender.value]

    @pytest.mark.parametrize(
        "gender",
        [
            Gender.FEMALE,
            Gender.MALE,
        ],
    )
    def test_first_name(self, person, gender):
        result = person.first_name(gender=gender)
        assert result in person._dataset["names"][gender.value]

    def test_name_with_none(self, _person):
        result = _person.name(gender=None)
        names = _person._dataset["names"]

        females = names["female"]
        males = names["male"]
        assert result is not None
        assert (result in females) or (result in males)

    def test_name_unexpected_gender(self, person):
        with pytest.raises(NonEnumerableError):
            person.name(gender="nil")

    def test_telephone(self, person):
        result = person.telephone()
        assert result is not None

        mask = "+5 (###)-###-##-##"
        result = person.telephone(mask=mask)
        head = result.split(" ")[0]
        assert head == "+5"

    def test_telephone_e164(self, _person):
        result = _person.telephone(e164=True)
        assert re.match(r"^\+\d+$", result), (
            f"E.164 format should be +digits, got: {result}"
        )
        assert len(result) >= 8, "E.164 number should have at least 7 digits plus +"

        mask = "+1 (555)-123-4567"
        result = _person.telephone(mask=mask, e164=True)
        assert result == "+15551234567"

        mask_with_separators = "+1-(###)-###-####"
        result_e164 = _person.telephone(mask=mask_with_separators, e164=True)
        assert re.match(r"^\+\d+$", result_e164), (
            f"Should be E.164 format, got: {result_e164}"
        )
        result_default = _person.telephone(mask=mask_with_separators, e164=False)
        assert "-" in result_default or "(" in result_default, (
            f"Default should have separators: {result_default}"
        )

    def test_telephone_ar_ae(self):
        person = Person(Locale.AR_AE)
        for _ in range(100):
            digits = re.sub(r"\D", "", person.telephone())
            assert re.fullmatch(r"971(5[0234568]\d{7}|[234679][2-8]\d{6})", digits)

    def test_telephone_ar_qa(self):
        # Qatar has no trunk prefix and every national number is eight digits,
        # with 4 for fixed lines and 3, 5, 6 or 7 for mobiles.
        person = Person(Locale.AR_QA)
        for _ in range(100):
            digits = re.sub(r"\D", "", person.telephone())
            national = digits.removeprefix("974")
            assert re.fullmatch(r"[3-7]\d{7}", national), digits

    @pytest.mark.parametrize(
        "locale, pattern",
        [
            (Locale.AR_JO, r"\+962(7[789]\d{7}|6\d{7})"),
            (Locale.AR_KW, r"(\+965)?[29]\d{7}"),
            (Locale.AR_OM, r"(\+968)?[279]\d{7}"),
            (Locale.AR_TN, r"(\+216)?[259]\d{7}"),
            (Locale.AR_YE, r"(\+967|0)(7\d{8}|1\d{6})"),
            (Locale.DA, r"(\+45)?\d{8}"),
            (Locale.ES_MX, r"(\+52)?\d{10}"),
            (Locale.ET, r"(\+?372)?\d{8}"),
            (Locale.FA, r"(\+98|0)\d{10}"),
            (Locale.HR, r"\+385\d{8,9}"),
            (Locale.HU, r"\+36\d{8,9}"),
            (Locale.NO, r"(\+47)?\d{8}"),
            (Locale.PT, r"\+351\d{9}"),
            (Locale.SK, r"\+421\d{9}"),
        ],
    )
    def test_telephone_length(self, locale, pattern):
        person = Person(locale)
        for mask in person._dataset["telephone_fmt"]:
            number = re.sub(r"[^+\d]", "", person.telephone(mask))
            assert re.fullmatch(pattern, number), mask

    @pytest.mark.parametrize(
        "gender",
        [
            Gender.FEMALE,
            Gender.MALE,
        ],
    )
    def test_surname(self, person, gender):
        surnames = person._dataset["surnames"]

        # Surnames separated by gender.
        if isinstance(surnames, dict):
            result = person.surname(gender=gender)
            assert result in surnames[gender.value]
        else:
            result = person.surname()
            assert result in surnames
            result = person.last_name()
            assert result in surnames

    @pytest.mark.parametrize(
        "gender",
        [
            Gender.FEMALE,
            Gender.MALE,
        ],
    )
    def test_full_name(self, person, gender):
        result = person.full_name(gender=gender)

        result = result.split(" ")
        assert result[0] is not None
        assert result[1] is not None

        result = person.full_name(reverse=True)
        assert result is not None

        with pytest.raises(NonEnumerableError):
            person.full_name(gender="nil")

    def test_gender_code(self, _person):
        code = _person.gender_code()
        assert code in GENDER_CODES

    def test_gender_symbol(self, _person):
        symbol = _person.gender_symbol()
        assert symbol in GENDER_SYMBOLS

    def test_gender(self, person):
        result = person.gender()
        assert result in person._dataset["gender"]

    def test_sex(self, person):
        result = person.sex()
        assert result in person._dataset["gender"]

    def test_profession(self, person):
        result = person.occupation()
        assert result in person._dataset["occupation"]

    def test_university(self, person):
        result = person.university()
        assert result in person._dataset["university"]

    def test_academic_degree(self, person):
        result = person.academic_degree()
        assert result in person._dataset["academic_degree"]

    def test_language(self, person):
        result = person.language()
        assert result in person._dataset["language"]

    @pytest.mark.parametrize(
        "title_type",
        [
            TitleType.ACADEMIC,
            TitleType.TYPICAL,
            None,
        ],
    )
    @pytest.mark.parametrize(
        "gender",
        [
            Gender.FEMALE,
            Gender.MALE,
            None,
        ],
    )
    def test_title(self, person, gender, title_type):
        result = person.title(gender=gender, title_type=title_type)
        assert result is not None

        with pytest.raises(NonEnumerableError):
            person.title(title_type="nil")
            person.title(gender="nil")

    @pytest.mark.parametrize(
        "gender",
        [
            Gender.FEMALE,
            Gender.MALE,
        ],
    )
    def test_nationality(self, person, gender):
        nationality = person._dataset["nationality"]
        if isinstance(nationality, dict):
            result = person.nationality(gender=gender)
            assert result in person._dataset["nationality"][gender.value]

        result = person.nationality()
        assert result is not None

    @pytest.mark.parametrize(
        "gender",
        [
            Gender.FEMALE,
            Gender.MALE,
        ],
    )
    def test_patronymic(self, person, gender):
        result = person.patronymic(gender=gender)
        locale = person.locale

        if locale in ["ru", "uk"]:
            assert result is not None
            assert len(result) >= 4
        else:
            assert result is None

        with pytest.raises(NonEnumerableError):
            person.patronymic(gender="nil")


class TestSeededPerson:
    @pytest.fixture
    def p1(self, seed):
        return Person(seed=seed)

    @pytest.fixture
    def p2(self, seed):
        return Person(seed=seed)

    def test_password(self, p1, p2):
        assert p1.password() == p2.password()
        assert p1.password(length=12, hashed=True) == p2.password(
            length=12, hashed=True
        )

    def test_username(self, p1, p2):
        assert p1.username() == p2.username()
        assert p1.username(mask="l_d") == p2.username(mask="l_d")

    def test_email(self, p1, p2):
        assert p1.email() == p2.email()
        assert p1.email(domains=["@mimesis.io"]) == p2.email(domains=["@mimesis.io"])

        with pytest.raises(ValueError):
            p1.email(unique=True)

    def test_height(self, p1, p2):
        assert p1.height() == p2.height()
        assert p1.height(1.7, 2.1) == p2.height(1.7, 2.1)

    def test_weight(self, p1, p2):
        assert p1.weight() == p2.weight()
        assert p1.weight(16, 42) == p2.weight(16, 42)

    def test_blood_type(self, p1, p2):
        assert p1.blood_type() == p2.blood_type()

    def test_identifier(self, p1, p2):
        assert p1.identifier() == p2.identifier()
        assert p1.identifier(mask="##") == p2.identifier(mask="##")

    def test_name(self, p1, p2):
        assert p1.name() == p2.name()
        assert p1.name(gender=Gender.FEMALE) == p2.name(gender=Gender.FEMALE)

    def test_first_name(self, p1, p2):
        assert p1.first_name() == p2.first_name()
        assert p1.first_name(gender=Gender.FEMALE) == p2.first_name(
            gender=Gender.FEMALE
        )

    def test_telephone(self, p1, p2):
        assert p1.telephone() == p2.telephone()
        assert p1.telephone(mask="(x)-xx-xxx", placeholder="x") == p2.telephone(
            mask="(x)-xx-xxx", placeholder="x"
        )
        assert p1.telephone(e164=True) == p2.telephone(e164=True)

    def test_surname(self, p1, p2):
        assert p1.surname() == p2.surname()
        assert p1.last_name(gender=Gender.MALE) == p2.last_name(gender=Gender.MALE)

    def test_full_name(self, p1, p2):
        assert p1.full_name() == p2.full_name()
        assert p1.full_name(gender=Gender.FEMALE, reverse=True) == p2.full_name(
            gender=Gender.FEMALE, reverse=True
        )

    def test_gender_code(self, p1, p2):
        assert p1.gender_code() == p2.gender_code()

    def test_birthdate(self, p1, p2):
        assert p1.birthdate() == p2.birthdate()
        assert p1.birthdate(min_year=1900, max_year=2023) == p2.birthdate(
            min_year=1900, max_year=2023
        )

    def test_gender_symbol(self, p1, p2):
        assert p1.gender_symbol() == p2.gender_symbol()

    def test_gender(self, p1, p2):
        assert p1.gender() == p2.gender()

    def test_sex(self, p1, p2):
        assert p1.sex() == p2.sex()

    def test_occupation(self, p1, p2):
        assert p1.occupation() == p2.occupation()

    def test_university(self, p1, p2):
        assert p1.university() == p2.university()

    def test_academic_degree(self, p1, p2):
        assert p1.academic_degree() == p2.academic_degree()

    def test_language(self, p1, p2):
        assert p1.language() == p2.language()

    def test_title(self, p1, p2):
        assert p1.title() == p2.title()
        assert p1.title(gender=Gender.FEMALE, title_type=TitleType.TYPICAL) == p2.title(
            gender=Gender.FEMALE, title_type=TitleType.TYPICAL
        )

    def test_nationality(self, p1, p2):
        assert p1.nationality() == p2.nationality()
        assert p1.nationality(Gender.FEMALE) == p2.nationality(Gender.FEMALE)
