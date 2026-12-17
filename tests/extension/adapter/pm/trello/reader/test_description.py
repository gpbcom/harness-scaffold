from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.extension.adapter.pm.trello.reader.reader import TrelloReader


class TestTrelloReaderDescriptions:
    SEP = "--- hscaffold ---"

    def test_the_separator_and_keys_are_pinned(self) -> None:
        assert TrelloReader.SEPARATOR == "--- hscaffold ---"
        assert TrelloReader.KIND_KEY == "hscaffold-kind"
        assert TrelloReader.PARENT_KEY == "hscaffold-parent"
        assert TrelloReader.BLOCKED_BY_KEY == "hscaffold-blocked-by"
        assert TrelloReader.FINGERPRINT_KEY == "hscaffold-fingerprint"
        assert TrelloReader.ISSUE_KIND_KEY == "hscaffold-issue-kind"

    def test_the_block_has_the_exact_format(self) -> None:
        text = TrelloReader(TrelloApi(), "").with_values("Body", "b", ["2", "1"])
        assert text == f"Body\n\n{self.SEP}\nb: 2\nb: 1"

    def test_keys_are_sorted_by_name_and_values_keep_their_order(self) -> None:
        description = TrelloReader(TrelloApi(), "")
        text = description.with_values("Body", "z", ["b", "a"])
        text = description.with_values(text, "a", ["x"])
        assert text == f"Body\n\n{self.SEP}\na: x\nz: b\nz: a"

    def test_the_text_is_the_body_alone_when_there_is_no_entry(self) -> None:
        description = TrelloReader(TrelloApi(), "")
        assert description.with_values("Body", "k", []) == "Body"
        assert description.with_values("Body", "k", ["v"]) != "Body"

    def test_an_empty_body_starts_with_the_separator_line(self) -> None:
        assert TrelloReader(TrelloApi(), "").with_values("", "k", ["v"]) == f"{self.SEP}\nk: v"

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("Body\n\n--- hscaffold ---\nk: v", "Body"),
            ("Body  \n\n", "Body"),
            ("Body", "Body"),
            ("--- hscaffold ---\nk: v", ""),
            ("", ""),
        ],
    )
    def test_body_of_with_and_without_a_separator(self, text: str, expected: str) -> None:
        assert TrelloReader(TrelloApi(), "").body_of(text) == expected

    def test_values_of_an_absent_key_is_empty(self) -> None:
        description = TrelloReader(TrelloApi(), "")
        assert description.values_of("Body", "k") == []
        assert description.values_of(f"Body\n\n{self.SEP}\na: 1", "k") == []

    def test_values_of_returns_each_value_stripped_and_in_order(self) -> None:
        text = f"Body\n\n{self.SEP}\nk:   two \nk: one\nother: x"
        assert TrelloReader(TrelloApi(), "").values_of(text, "k") == ["two", "one"]

    def test_with_body_replaces_the_body_and_keeps_the_block(self) -> None:
        description = TrelloReader(TrelloApi(), "")
        text = description.with_values("Old", "k", ["v"])
        new = description.with_body(text, "New")
        assert new == f"New\n\n{self.SEP}\nk: v"

    def test_with_body_without_a_block_gives_the_body_alone(self) -> None:
        assert TrelloReader(TrelloApi(), "").with_body("Old", "New") == "New"

    def test_with_values_replaces_a_key(self) -> None:
        description = TrelloReader(TrelloApi(), "")
        text = description.with_values("Body", "k", ["old"])
        text = description.with_values(text, "k", ["new"])
        assert description.values_of(text, "k") == ["new"]
        assert text.count("k:") == 1

    def test_with_values_drops_duplicates_keeping_the_first(self) -> None:
        description = TrelloReader(TrelloApi(), "")
        text = description.with_values("Body", "k", ["a", "b", "a", "c", "b"])
        assert description.values_of(text, "k") == ["a", "b", "c"]

    def test_with_values_given_nothing_removes_the_key(self) -> None:
        description = TrelloReader(TrelloApi(), "")
        text = description.with_values("Body", "k", ["a"])
        text = description.with_values(text, "j", ["x"])
        text = description.with_values(text, "k", [])
        assert description.values_of(text, "k") == []
        assert text == f"Body\n\n{self.SEP}\nj: x"

    def test_with_values_keeps_the_other_keys_and_the_body(self) -> None:
        description = TrelloReader(TrelloApi(), "")
        text = description.with_values("Body", "a", ["1"])
        text = description.with_values(text, "b", ["2"])
        assert description.values_of(text, "a") == ["1"]
        assert description.body_of(text) == "Body"

    @pytest.mark.parametrize("values", [["a"], ["a", "b"], ["a", "a"], []])
    def test_with_values_is_idempotent(self, values: List[str]) -> None:
        description = TrelloReader(TrelloApi(), "")
        once = description.with_values("Body", "k", values)
        assert description.with_values(once, "k", values) == once

    @pytest.mark.parametrize("values", [["a"], ["b", "a", "b"], []])
    def test_the_round_trip_keeps_values_and_body(self, values: List[str]) -> None:
        description = TrelloReader(TrelloApi(), "")
        text = description.with_values("Body", "k", values)
        assert description.values_of(text, "k") == list(dict.fromkeys(values))
        assert description.body_of(text) == "Body"

    def test_a_body_that_holds_a_dashes_line_is_kept(self) -> None:
        description = TrelloReader(TrelloApi(), "")
        body = "Before\n---\nAfter"
        text = description.with_values(body, "k", ["v"])
        assert description.body_of(text) == body
        assert description.values_of(text, "k") == ["v"]

    def test_lines_of_the_block_that_are_not_key_value_are_ignored(self) -> None:
        text = f"Body\n\n{self.SEP}\nnot a pair\nk: v\n\nstray"
        description = TrelloReader(TrelloApi(), "")
        assert description.values_of(text, "k") == ["v"]
        assert description.values_of(text, "not a pair") == []
