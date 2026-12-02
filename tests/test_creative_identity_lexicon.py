import json

import pytest

from oplague.creative_identity_lexicon import (
    LEXICON_PATH,
    LexiconValidationError,
    load_lexicon,
)


def test_default_lexicon_has_five_groups_and_one_hundred_entries():
    lexicon = load_lexicon()

    assert len(lexicon.groups) == 5
    assert len(lexicon.entries) == 100
    assert len(lexicon.entries_for("mogul")) == 20
    assert lexicon.entry("mogul", 1).label == "Tycoon"
    assert lexicon.entry("luxe_raw_nyc_anthem", 20).label == "God-Tier Raw New York Sound"
    assert LEXICON_PATH.is_file()


def test_unknown_group_and_ordinal_are_rejected():
    lexicon = load_lexicon()

    with pytest.raises(KeyError):
        lexicon.entries_for("unknown")
    with pytest.raises(KeyError):
        lexicon.entry("mogul", 21)


def test_duplicate_identifiers_are_rejected(tmp_path):
    document = json.loads(LEXICON_PATH.read_text(encoding="utf-8"))
    document["entries"][1]["id"] = document["entries"][0]["id"]
    broken = tmp_path / "broken-lexicon.json"
    broken.write_text(json.dumps(document), encoding="utf-8")

    with pytest.raises(LexiconValidationError, match="duplicate entry id"):
        load_lexicon(broken)


def test_invalid_group_cardinality_is_rejected(tmp_path):
    document = json.loads(LEXICON_PATH.read_text(encoding="utf-8"))
    document["groups"][0]["entry_count"] = 19
    broken = tmp_path / "bad-count.json"
    broken.write_text(json.dumps(document), encoding="utf-8")

    with pytest.raises(LexiconValidationError, match="twenty entries"):
        load_lexicon(broken)
