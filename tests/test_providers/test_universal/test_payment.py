import re
from datetime import datetime

import pytest

from mimesis import Payment
from mimesis.datasets import CREDIT_CARD_NETWORKS
from mimesis.enums import CardType, Gender
from mimesis.exceptions import NonEnumerableError

from .. import patterns


class TestPayment:
    @pytest.fixture
    def payment(self):
        return Payment()

    def test_str(self, payment):
        assert re.match(patterns.PROVIDER_STR_REGEX, str(payment))

    def test_bitcoin(self, payment):
        for _ in range(50):
            result = payment.bitcoin_address()
            assert re.match(r"^[13][1-9A-HJ-NP-Za-km-z]{33}$", result)

    def test_ethereum_address(self, payment):
        pattern = r"^0x([a-zA-Z0-9]{40})$"
        address = payment.ethereum_address()
        assert re.match(pattern, address)

    def test_cvv(self, payment):
        result = payment.cvv()
        assert isinstance(result, str)
        assert len(result) == 3

    @pytest.mark.parametrize(
        "card_type",
        [
            CardType.VISA,
            CardType.MASTER_CARD,
            CardType.AMERICAN_EXPRESS,
        ],
    )
    def test_credit_card_number(self, payment, card_type):
        result = payment.credit_card_number(card_type=card_type)
        assert re.fullmatch(patterns.CREDIT_CARD_REGEX, result)
        number = result.replace(" ", "")
        if card_type == CardType.AMERICAN_EXPRESS:
            assert len(number) == 15
            assert number.startswith(("34", "37"))
        else:
            assert len(number) == 16
            if card_type == CardType.VISA:
                assert number.startswith("4")
            else:
                prefix = int(number[:4])
                assert 2221 <= prefix <= 2720 or 5100 <= prefix <= 5599

        digits = [int(digit) for digit in reversed(number)]
        doubled = sum(sum(divmod(2 * digit, 10)) for digit in digits[1::2])
        assert (sum(digits[::2]) + doubled) % 10 == 0

    def test_credit_card_number_invalid_type(self, payment):
        with pytest.raises(NonEnumerableError):
            payment.credit_card_number(card_type="nil")

    def test_expiration_date(self, payment):
        result = payment.credit_card_expiration_date(minimum=16, maximum=25)

        year = result.split("/")[1]
        assert int(year) >= 16
        assert int(year) <= 25

    def test_expiration_date_default(self, payment):
        current_year = datetime.now().year % 100
        result = payment.credit_card_expiration_date()

        year = result.split("/")[1]
        assert int(year) > current_year
        assert int(year) <= current_year + 10

    def test_expiration_date_one_digit_year(self, payment):
        result = payment.credit_card_expiration_date(minimum=5, maximum=5)
        assert re.fullmatch(r"\d{2}/05", result)

    def test_cid(self, payment):
        result = payment.cid()

        assert isinstance(result, str)
        assert len(result) == 4

    @pytest.mark.parametrize(
        "gender",
        [
            Gender.MALE,
            Gender.FEMALE,
        ],
    )
    def test_credit_card_owner(self, payment, gender):
        result = payment.credit_card_owner(gender=gender)
        assert isinstance(result, dict)
        assert "owner" in result
        assert "credit_card" in result
        assert "expiration_date" in result

    def test_credit_card_owner_expiration_date(self, payment):
        result = payment.credit_card_owner()

        year = result["expiration_date"].split("/")[1]
        assert int(year) > datetime.now().year % 100

    def test_credit_card_network(self, payment):
        result = payment.credit_card_network()
        assert result in CREDIT_CARD_NETWORKS


class TestSeededPayment:
    @pytest.fixture
    def p1(self, seed):
        return Payment(seed=seed)

    @pytest.fixture
    def p2(self, seed):
        return Payment(seed=seed)

    def test_bitcoin_address(self, p1, p2):
        assert p1.bitcoin_address() == p2.bitcoin_address()

    def test_ethereum_address(self, p1, p2):
        assert p1.ethereum_address() == p2.ethereum_address()

    def test_cvv(self, p1, p2):
        assert p1.cvv() == p2.cvv()

    def test_credit_card_number(self, p1, p2):
        assert p1.credit_card_number() == p2.credit_card_number()
        assert p1.credit_card_number(card_type=CardType.VISA) == p2.credit_card_number(
            card_type=CardType.VISA
        )

    def test_credit_card_expiration_date(self, p1, p2):
        assert p1.credit_card_expiration_date() == p2.credit_card_expiration_date()
        assert p1.credit_card_expiration_date(
            minimum=18, maximum=24
        ) == p2.credit_card_expiration_date(minimum=18, maximum=24)

    def test_cid(self, p1, p2):
        assert p1.cid() == p2.cid()

    def test_credit_card_owner(self, p1, p2):
        assert p1.credit_card_owner() == p2.credit_card_owner()
        assert p1.credit_card_owner(gender=Gender.FEMALE) == p2.credit_card_owner(
            gender=Gender.FEMALE
        )

    def test_credit_card_network(self, p1, p2):
        assert p1.credit_card_network() == p2.credit_card_network()
