import re

import pytest

from mimesis import Text
from mimesis.datasets import SAFE_COLORS
from mimesis.enums import EmojiCategory

from .. import patterns


class TestText:
    @pytest.fixture
    def _text(self):
        return Text()

    def test_str(self, text):
        assert re.match(patterns.DATA_PROVIDER_STR_REGEX, str(text))

    def test_hex_to_rgb(self, _text):
        color = _text.hex_color()
        rgb = _text._hex_to_rgb(color)
        assert isinstance(rgb, tuple)

    @pytest.mark.parametrize(
        "safe",
        [
            True,
            False,
        ],
    )
    def test_hex_color(self, _text, safe):
        result = _text.hex_color(safe=safe)
        assert re.match(patterns.HEX_COLOR, result)
        assert result in SAFE_COLORS if safe else result

    @pytest.mark.parametrize(
        "safe",
        [
            True,
            False,
        ],
    )
    def test_rgb_color(self, _text, safe):
        result = _text.rgb_color(safe=safe)
        assert isinstance(result, tuple)

    @pytest.mark.parametrize(
        "case",
        [
            True,
            False,
        ],
    )
    def test_alphabet(self, text, case):
        result = text.alphabet(lower_case=case)
        assert result is not None
        assert isinstance(result, list)

    def test_alphabet_is_independent(self, _text):
        alphabet = _text.alphabet()
        assert alphabet is not Text().alphabet()
        alphabet.clear()
        assert _text.alphabet()

    def test_sentence(self, text):
        result = text.sentence().strip()
        assert result in text._dataset["text"]

    def test_title(self, text):
        result = text.title()
        assert result is not None
        assert result.strip() in text._dataset["text"]

    def test_text(self, text):
        result = text.text(quantity=4)
        assert len(result) >= 4
        assert isinstance(result, str)

    def test_words(self, text):
        result = text.words(quantity=5)
        assert len(result) == 5

        result = text.words(quantity=1)
        assert len(result) == 1

    def test_word(self, text):
        result = text.word()
        assert result in text._dataset["words"]

    def test_quote(self, text):
        result = text.quote()
        assert result in text._dataset["quotes"]

    def test_color(self, text):
        result = text.color()
        assert result in text._dataset["color"]

    def test_level(self, text):
        result = text.level()
        assert result is not None
        assert isinstance(result, str)

    def test_answer(self, text):
        result = text.answer()
        assert result is not None
        assert isinstance(result, str)

    @pytest.mark.parametrize(
        "category",
        [
            None,
            EmojiCategory.DEFAULT,
            EmojiCategory.SMILEYS_AND_EMOTION,
            EmojiCategory.PEOPLE_AND_BODY,
            EmojiCategory.ANIMALS_AND_NATURE,
            EmojiCategory.FOOD_AND_DRINK,
            EmojiCategory.TRAVEL_AND_PLACES,
            EmojiCategory.ACTIVITIES,
            EmojiCategory.OBJECTS,
            EmojiCategory.SYMBOLS,
            EmojiCategory.FLAGS,
        ],
    )
    def test_emoji(self, _text, category):
        result = _text.emoji(category=category)
        assert isinstance(result, str)


class TestSeededText:
    @pytest.fixture
    def t1(self, seed):
        return Text(seed=seed)

    @pytest.fixture
    def t2(self, seed):
        return Text(seed=seed)

    def test_hex_color(self, t1, t2):
        assert t1.hex_color() == t2.hex_color()
        assert t1.hex_color(safe=True) == t2.hex_color(safe=True)

    def test_rgb_color(self, t1, t2):
        assert t1.rgb_color() == t2.rgb_color()
        assert t1.rgb_color(safe=True) == t2.rgb_color(safe=True)

    def test_alphabet(self, t1, t2):
        assert t1.alphabet() == t2.alphabet()
        assert t1.alphabet(lower_case=True) == t2.alphabet(lower_case=True)

    def test_sentence(self, t1, t2):
        assert t1.sentence() == t2.sentence()

    def test_title(self, t1, t2):
        assert t1.title() == t2.title()

    def test_text(self, t1, t2):
        assert t1.text() == t2.text()
        assert t1.text(quantity=1) == t2.text(quantity=1)

    def test_words(self, t1, t2):
        assert t1.words() == t2.words()
        assert t1.words(quantity=1) == t2.words(quantity=1)

    def test_word(self, t1, t2):
        assert t1.word() == t2.word()

    def test_quote(self, t1, t2):
        assert t1.quote() == t2.quote()

    def test_color(self, t1, t2):
        assert t1.color() == t2.color()

    def test_level(self, t1, t2):
        assert t1.level() == t2.level()

    def test_answer(self, t1, t2):
        assert t1.answer() == t2.answer()

    def test_emoji(self, t1, t2):
        assert t1.emoji() == t2.emoji()
