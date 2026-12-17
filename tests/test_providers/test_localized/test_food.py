import re

import pytest

from mimesis import Food

from .. import patterns


class TestFood:
    def test_update_dataset_is_local_to_instance(self):
        first, second = Food(), Food()
        original = second._dataset["fruits"].copy()

        first.update_dataset({"fruits": ["custom fruit"]})

        assert first.fruit() == "custom fruit"
        assert second._dataset["fruits"] == original
        assert Food()._dataset["fruits"] == original

    def test_str(self, food):
        assert re.match(patterns.DATA_PROVIDER_STR_REGEX, str(food))

    def test_vegetable(self, food):
        result = food.vegetable()
        assert result in food._dataset["vegetables"]

    def test_fruit(self, food):
        result = food.fruit()
        assert result in food._dataset["fruits"]

    def test_dish(self, food):
        result = food.dish()
        assert result in food._dataset["dishes"]

    def test_drink(self, food):
        result = food.drink()
        assert result in food._dataset["drinks"]

    def test_spices(self, food):
        result = food.spices()
        assert result in food._dataset["spices"]


class TestSeededFood:
    @pytest.fixture
    def fd1(self, seed):
        return Food(seed=seed)

    @pytest.fixture
    def fd2(self, seed):
        return Food(seed=seed)

    def test_vegetable(self, fd1, fd2):
        assert fd1.vegetable() == fd2.vegetable()

    def test_fruit(self, fd1, fd2):
        assert fd1.fruit() == fd2.fruit()

    def test_dish(self, fd1, fd2):
        assert fd1.dish() == fd2.dish()

    def test_drink(self, fd1, fd2):
        assert fd1.drink() == fd2.drink()

    def test_spices(self, fd1, fd2):
        assert fd1.spices() == fd2.spices()
