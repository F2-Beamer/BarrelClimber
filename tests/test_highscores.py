import json

from barrel_climber.highscores import (
    MAX_ENTRIES, NAME_MAX, HighScoreTable, load_table, record_score, sanitize_name, save_table,
)


def table_of(*scores):
    t = HighScoreTable()
    for i, s in enumerate(scores):
        t.add(f"P{i}", s)
    return t


def test_entries_sorted_descending_and_capped():
    t = table_of(*range(100, 1500, 100))
    assert len(t.entries) == MAX_ENTRIES
    assert [e.score for e in t.entries] == sorted((e.score for e in t.entries), reverse=True)
    assert t.top_score == 1400


def test_add_returns_rank_or_none():
    t = table_of(500, 300)
    assert t.add("NEW", 400) == 1
    assert t.add("ZERO", 0) is None


def test_qualifies():
    assert HighScoreTable().qualifies(10)
    assert not HighScoreTable().qualifies(0)
    full = table_of(*range(100, 1100, 100))
    assert not full.qualifies(100)
    assert full.qualifies(150)


def test_equal_score_keeps_older_entry_first():
    t = table_of(500)
    assert t.add("LATE", 500) == 1


def test_sanitize_name():
    assert sanitize_name("tom") == "TOM"
    assert sanitize_name("a b-c!9") == "ABC9"
    assert sanitize_name("x" * 20) == "X" * NAME_MAX
    assert sanitize_name("  ") == "ANON"


def test_missing_empty_corrupt_and_nested_files_give_empty_table(tmp_path):
    p = tmp_path / "hs.json"
    assert load_table(p).entries == []
    for content in ("", "{kaputt", "[" * 4000, json.dumps([1, 2]), json.dumps({"entries": "x"})):
        p.write_text(content)
        assert load_table(p).entries == []


def test_invalid_entries_are_skipped(tmp_path):
    p = tmp_path / "hs.json"
    p.write_text(json.dumps({"entries": [
        {"name": "OK", "score": 50},
        {"name": "BAD", "score": "50"},
        {"name": "BOOL", "score": True},
        {"name": "NEG", "score": -1},
        {"name": 5, "score": 10},
        "junk",
        {"name": "lower case!", "score": 20},
    ]}))
    t = load_table(p)
    assert [(e.name, e.score) for e in t.entries] == [("OK", 50), ("LOWERCAS", 20)]


def test_oversized_file_ignored(tmp_path):
    p = tmp_path / "hs.json"
    p.write_text(" " * 20000 + "{}")
    assert load_table(p).entries == []


def test_old_single_value_format_is_migrated(tmp_path):
    p = tmp_path / "hs.json"
    p.write_text(json.dumps({"high_score": 1234}))
    t = load_table(p)
    assert [(e.name, e.score) for e in t.entries] == [("???", 1234)]


def test_save_and_load_roundtrip(tmp_path):
    p = tmp_path / "sub" / "hs.json"
    save_table(p, table_of(300, 200))
    assert [e.score for e in load_table(p).entries] == [300, 200]


def test_save_to_unwritable_path_does_not_raise(tmp_path):
    save_table(tmp_path, table_of(100))


def test_record_score_merges_with_file(tmp_path):
    p = tmp_path / "hs.json"
    save_table(p, table_of(900))  # written by another instance meanwhile
    table, rank = record_score(p, "TOM", 500)
    assert rank == 1
    assert [(e.name, e.score) for e in load_table(p).entries] == [("P0", 900), ("TOM", 500)]
    assert table.top_score == 900
