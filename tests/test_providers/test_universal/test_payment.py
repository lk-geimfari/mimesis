import hashlib
import re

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
        result = payment.bitcoin_address()
        assert result[0] in ["1", "3"]
        assert len(result) == 34

    def test_ethereum_address(self, payment):
        pattern = r"^0x([a-zA-Z0-9]{40})$"
        address = payment.ethereum_address()
        assert re.match(pattern, address)

    @staticmethod
    def _nano_address_is_valid(address):
        alphabet = "13456789abcdefghijkmnopqrstuwxyz"
        body = address.removeprefix("nano_")
        value = 0
        for char in body:
            value = value * 32 + alphabet.index(char)
        raw = value.to_bytes(37, "big")
        public_key, checksum = raw[:32], raw[32:]
        expected = hashlib.blake2b(public_key, digest_size=5).digest()[::-1]
        return checksum == expected

    def test_nano_address_checker(self):
        # A widely published Nano address; checks the test helper itself.
        assert self._nano_address_is_valid(
            "nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr3"
        )
        assert not self._nano_address_is_valid(
            "nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr4"
        )

    def test_nano_address(self, payment):
        pattern = r"^nano_[13][13456789abcdefghijkmnopqrstuwxyz]{59}$"
        for _ in range(100):
            address = payment.nano_address()
            assert re.match(pattern, address)
            assert self._nano_address_is_valid(address)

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
        assert re.match(patterns.CREDIT_CARD_REGEX, result)

        with pytest.raises(NonEnumerableError):
            payment.credit_card_number(card_type="nil")

    def test_expiration_date(self, payment):
        result = payment.credit_card_expiration_date(minimum=16, maximum=25)

        year = result.split("/")[1]
        assert int(year) >= 16
        assert int(year) <= 25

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

    def test_nano_address(self, p1, p2):
        assert p1.nano_address() == p2.nano_address()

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
