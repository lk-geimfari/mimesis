from typing import ClassVar

import factory
import pytest
from pytest_factoryboy import register

from mimesis.exceptions import FieldError
from mimesis.plugins.factory import FactoryField


class Guest:
    def __init__(self, full_name: str, age: int) -> None:
        self.age = age
        self.full_name = full_name


@register
class FactoryWithoutCustomFieldHandlers(factory.Factory):
    class Meta:
        model = Guest

    age = FactoryField("anynum")
    full_name = FactoryField("nickname")


@register
class FactoryWithCustomFieldHandlers(factory.Factory):
    class Meta:
        model = Guest

    class Params:
        field_handlers: ClassVar = [
            ("anynum", lambda rand, **kwargs: rand.randint(1, 99)),
            ("nickname", lambda rand, **kwargs: rand.choice(["john", "alice"])),
        ]

    age = FactoryField("anynum")
    full_name = FactoryField("nickname")


def test_factory_without_custom_field_handlers(factory_without_custom_field_handlers):
    with pytest.raises(FieldError):
        factory_without_custom_field_handlers()


def test_factory_with_custom_field_handlers(factory_with_custom_field_handlers):
    guest = factory_with_custom_field_handlers()
    assert isinstance(guest, Guest)

    assert 1 <= guest.age <= 99
    assert guest.full_name in ["john", "alice"]


class ParentFactory(factory.Factory):
    class Meta:
        model = dict

    class Params:
        field_handlers: ClassVar = [("tag", lambda rand, **kwargs: "parent")]

    tag = FactoryField("tag")


class ChildFactory(ParentFactory):
    class Params:
        field_handlers: ClassVar = [("tag", lambda rand, **kwargs: "child")]


def test_factories_with_same_handler_names():
    assert ParentFactory()["tag"] == "parent"
    assert ChildFactory()["tag"] == "child"
    assert ParentFactory()["tag"] == "parent"
