import json
import re
import unicodedata
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest


DATASETS_DIR = Path(__file__).parent.parent / "mimesis" / "datasets"

# Scripts with letters that look alike. A word that mixes them almost
# always holds a letter typed on the wrong keyboard layout.
LOOKALIKE_SCRIPTS = ("LATIN", "CYRILLIC", "GREEK")

WORD_PATTERN = re.compile(r"[^\W\d_]+")


def _script(char: str) -> str | None:
    name = unicodedata.name(char, "")
    for script in LOOKALIKE_SCRIPTS:
        if name.startswith(script + " "):
            return script
    return None


def _strings(data: Any) -> Iterator[str]:
    if isinstance(data, str):
        yield data
    elif isinstance(data, list):
        for item in data:
            yield from _strings(item)
    elif isinstance(data, dict):
        for key, value in data.items():
            yield from _strings(key)
            yield from _strings(value)


@pytest.mark.parametrize(
    "path",
    sorted(DATASETS_DIR.rglob("*.json")),
    ids=lambda path: str(path.relative_to(DATASETS_DIR)),
)
def test_dataset_words_do_not_mix_lookalike_scripts(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    mixed = sorted(
        {
            word
            for string in _strings(data)
            for word in WORD_PATTERN.findall(string)
            if len({_script(char) for char in word} - {None}) > 1
        }
    )
    assert mixed == []


# ar-jo spelled March with a hamza instead of a madda and July as the word
# for "dates"; CLDR ar-JO and the ar dataset use the Levantine month names.
# The other abbr entries are digit forms (Kanun 2 etc.), hence the indexes.
@pytest.mark.parametrize("key", ["name", "abbr"])
@pytest.mark.parametrize("index", [2, 6])
def test_ar_jo_march_and_july_match_ar(key: str, index: int) -> None:
    def month(locale: str) -> str:
        path = DATASETS_DIR / locale / "datetime.json"
        return json.loads(path.read_text(encoding="utf-8"))["month"][key][index]

    assert month("ar-jo") == month("ar")


def test_zh_cities_have_no_surrounding_whitespace() -> None:
    path = DATASETS_DIR / "zh" / "address.json"
    cities = json.loads(path.read_text(encoding="utf-8"))["city"]
    assert [city for city in cities if city != city.strip()] == []
