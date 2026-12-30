"""Provides data related to payment."""

import re
import string
import typing as t
from datetime import datetime

from mimesis.datasets import CREDIT_CARD_NETWORKS
from mimesis.enums import CardType, Gender
from mimesis.exceptions import NonEnumerableError
from mimesis.locales import Locale
from mimesis.providers.base import BaseProvider
from mimesis.providers.person import Person
from mimesis.shortcuts import luhn_checksum


__all__ = ["Payment"]


class Payment(BaseProvider):
    """Class that provides data related to payments."""

    # The current year as two digits, e.g. 26 for 2026.
    _CURRENT_YEAR = datetime.now().year % 100

    def __init__(self, *args: t.Any, **kwargs: t.Any) -> None:
        """Initialize attributes.

        :param args: Arguments.
        :param kwargs: Keyword arguments.
        """
        super().__init__(*args, **kwargs)
        self._person = Person(
            locale=Locale.EN,
            seed=self.seed,
            random=self.random,
        )

    class Meta:
        name = "payment"

    def cid(self) -> str:
        """Generates a random CID.

        :return: CID code.

        :Example:
            7452
        """
        return f"{self.random.randint(1, 9999):04d}"

    def bitcoin_address(self) -> str:
        """Generates a random bitcoin address.

        Keep in mind that although it generates **valid-looking** addresses,
        it does not mean that they are actually valid.

        :return: Bitcoin address.

        :Example:
            3EktnHQD7RiAE6uzMj2ZifT9YgRrkSgzQX
        """
        type_ = self.random.choice(["1", "3"])
        # Base58 leaves out 0, O, I and l because they look alike.
        characters = "".join(
            char for char in string.digits + string.ascii_letters if char not in "0OIl"
        )
        return type_ + "".join(self.random.choices(characters, k=33))

    def ethereum_address(self) -> str:
        """Generates a random Ethereum address.

        ..note: The address will look like Ethereum address,
        but keep in mind that it is not a valid address.

        :return: Ethereum address.

        :Example:
            0xe8ece9e6ff7dba52d4c07d37418036a89af9698d
        """
        bits = self.random.getrandbits(160)
        address = bits.to_bytes(20, byteorder="big")
        return "0x" + address.hex()

    def credit_card_network(self) -> str:
        """Generates a random credit card network.

        :return: Credit card network

        :Example:
            MasterCard
        """
        return self.random.choice(CREDIT_CARD_NETWORKS)

    def credit_card_number(self, card_type: CardType | None = None) -> str:
        """Generates a random credit card number.

        :param card_type: Issuing Network. Default is Visa.
        :return: Credit card number.
        :raises NotImplementedError: if card_type not supported.

        :Example:
            4455 5299 1152 2450
        """
        length = 16
        regex = re.compile(r"(\d{4})(\d{4})(\d{4})(\d{4})")

        if card_type is None:
            card_type = self.random.choice_enum_item(CardType)

        if card_type == CardType.VISA:
            number = self.random.randint(4000, 4999)
        elif card_type == CardType.MASTER_CARD:
            number = self.random.choice(
                [
                    self.random.randint(2221, 2720),
                    self.random.randint(5100, 5599),
                ]
            )
        elif card_type == CardType.AMERICAN_EXPRESS:
            number = self.random.choice([34, 37])
            length = 15
            regex = re.compile(r"(\d{4})(\d{6})(\d{5})")
        else:
            raise NonEnumerableError(CardType)

        str_num = str(number)
        while len(str_num) < length - 1:
            str_num += self.random.choice(string.digits)

        groups = regex.search(  # type: ignore[union-attr]
            str_num + luhn_checksum(str_num),
        ).groups()
        return " ".join(groups)

    def credit_card_expiration_date(
        self,
        minimum: int = _CURRENT_YEAR + 1,
        maximum: int = _CURRENT_YEAR + 10,
    ) -> str:
        """Generates a random expiration date for credit card.

        By default, the year is one of the next ten years,
        so the date is not in the past.

        :param minimum: Minimum two-digit year.
        :param maximum: Maximum two-digit year.
        :return: Expiration date of credit card.

        :Example:
            03/29.
        """
        month = self.random.randint(1, 12)
        year = self.random.randint(minimum, maximum)
        return f"{month:02d}/{year:02d}"

    def cvv(self) -> str:
        """Generates a random CVV.

        :return: CVV code.

        :Example:
            069
        """
        return f"{self.random.randint(1, 999):03d}"

    def credit_card_owner(
        self,
        gender: Gender | None = None,
    ) -> dict[str, str]:
        """Generates a random credit card owner.

        :param gender: Gender of the card owner.
        :return:
        """
        return {
            "credit_card": self.credit_card_number(),
            "expiration_date": self.credit_card_expiration_date(),
            "owner": self._person.full_name(gender=gender).upper(),
        }
