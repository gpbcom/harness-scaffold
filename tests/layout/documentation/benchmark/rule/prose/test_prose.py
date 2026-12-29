from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.benchmark.rule.prose.prose import HandProse


class TestHandProse:
    def test_an_em_dash_is_reported_with_its_line(self) -> None:
        assert HandProse().slips("Plain.\nOne \u2014 two.\n") == ["line 2: em dash"]

    @pytest.mark.parametrize(
        ("line", "token"),
        [
            ("It has 3 tools.", "3"),
            ("Version 1.0.0 is out.", "1.0.0"),
            ("It covers 42% of them.", "42%"),
            ("The count is 3.", "3"),
            ("Read [3 tools](page.md).", "3"),
        ],
    )
    def test_a_number_typed_by_hand_is_reported(self, line: str, token: str) -> None:
        assert HandProse().slips(line) == [f"line 1: number {token}"]

    @pytest.mark.parametrize(
        "text",
        [
            "See REQ-T11-10, D64 and T9.67.",
            "Run `tool 3` now.",
            "Read [the page](page-3.md).",
            "Read [the page](https://example.com/releases/3).",
            "```text\n3 tools \u2014 here\n```",
            "<!-- 3 tools -->",
            "<!--\n3 tools \u2014 here\n-->",
        ],
    )
    def test_identifiers_code_targets_and_comments_pass(self, text: str) -> None:
        assert HandProse().slips(text) == []

    def test_lines_are_counted_from_one_through_the_parts_left_out(self) -> None:
        text = "Start 7.\n```\n1\n```\n<!--\n2\n-->\nEnd \u2014 here.\nThen 5.\n"
        assert HandProse().slips(text) == ["line 1: number 7", "line 8: em dash", "line 9: number 5"]
