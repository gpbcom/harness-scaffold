from __future__ import annotations

from typing import ClassVar

import pytest

from tests.module.rule.render.limited_layout import LimitedRuleLayout
from tests.module.rule.render.stand_in_layout import StandInRuleLayout


class TestRuleLayout:
    START: ClassVar[str] = StandInRuleLayout.START_MARKER
    END: ClassVar[str] = StandInRuleLayout.END_MARKER

    @classmethod
    def block(cls, body: str) -> str:
        return f"{cls.START}\n{body}\n{cls.END}\n"

    def test_placing_in_no_file_frames_the_block(self) -> None:
        block = self.block("one")

        assert StandInRuleLayout().place(None, block) == block

    def test_placing_in_a_text_without_markers_appends_after_one_blank_line(self) -> None:
        block = self.block("one")

        assert StandInRuleLayout().place("# Mine\nText.\n", block) == "# Mine\nText.\n\n" + block

    def test_trailing_newlines_of_the_existing_text_are_replaced_by_one_blank_line(self) -> None:
        block = self.block("one")

        assert StandInRuleLayout().place("# Mine\n\n\n\n", block) == "# Mine\n\n" + block

    def test_placing_with_markers_replaces_only_the_marked_span(self) -> None:
        old = self.block("old")
        new = self.block("new")
        existing = f"before\n\n{old}\nafter line\nlast"

        assert StandInRuleLayout().place(existing, new) == f"before\n\n{new}\nafter line\nlast"

    @pytest.mark.parametrize(
        "existing",
        [None, "# Mine\n", "# Mine\n\n<!-- hscaffold:rules:start -->\nx\n<!-- hscaffold:rules:end -->\n\ntail\n"],
    )
    def test_placing_twice_equals_placing_once(self, existing: str) -> None:
        layout = StandInRuleLayout()
        block = self.block("one")

        once = layout.place(existing, block)

        assert layout.place(once, block) == once

    def test_a_text_with_only_the_end_marker_is_appended_to(self) -> None:
        block = self.block("one")
        existing = f"{self.END}\nx\n"

        assert StandInRuleLayout().place(existing, block) == existing + "\n" + block

    def test_no_limit_fits_any_text(self) -> None:
        assert StandInRuleLayout().fits("x" * 100_000) is True

    @pytest.mark.parametrize(
        ("text", "expected"), [("x" * 440, True), ("x" * 441, False), ("é" * 220, True), ("é" * 221, False)]
    )
    def test_a_limit_counts_utf_8_bytes(self, text: str, expected: bool) -> None:
        assert LimitedRuleLayout().fits(text) is expected
