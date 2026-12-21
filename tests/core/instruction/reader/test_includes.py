from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from tests.core.instruction.reader.stand_in_reader import StandInReader


class TestIncludes:
    @pytest.mark.parametrize(
        ("text", "target"),
        [
            ("@AGENT.md", "AGENT.md"),
            ("See @docs/rules.md.", "docs/rules.md"),
            ("@./docs/style.md", "./docs/style.md"),
            ("@~/.claude/mine.md", "~/.claude/mine.md"),
        ],
    )
    def test_an_include_gives_its_target_without_trailing_punctuation(self, text: str, target: str) -> None:
        found = StandInReader().includes(text)
        assert [(i.line, i.target) for i in found] == [(1, target)]

    @pytest.mark.parametrize(
        "text",
        ["@team", "mail a@b.com", "`@AGENT.md`", "```\n@AGENT.md\n```"],
        ids=["no-dot-or-slash", "inside-a-word", "inline-code", "fenced-block"],
    )
    def test_a_token_that_is_no_include_gives_nothing(self, text: str) -> None:
        assert StandInReader().includes(text) == []

    def test_includes_come_in_line_order_with_their_line_numbers(self) -> None:
        found = StandInReader().includes("Intro\n@a.md\n\nSee @b/c.md.")
        assert [(i.line, i.target) for i in found] == [(2, "a.md"), (4, "b/c.md")]

    def test_a_reader_with_no_include_pattern_finds_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(StandInReader, "INCLUDE_PATTERN", None)
        assert StandInReader().includes("@AGENT.md") == []
