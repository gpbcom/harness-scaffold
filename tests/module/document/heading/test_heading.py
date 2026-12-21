from __future__ import annotations

import pytest

from hscaffold.module.document.heading.heading import DocumentHeading


class TestDocumentHeading:
    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            ("## 📑 Summary", "## Summary"),
            ("## Summary", "## Summary"),
            ("📑 Summary", "Summary"),
            ("# 📜 D53 One list", "# D53 One list"),
            ("## ☑️ Acceptance criteria", "## Acceptance criteria"),
            ("## 📑 Summary   ", "## Summary"),
        ],
    )
    def test_words_drops_the_icon_and_keeps_the_rest(self, line: str, expected: str) -> None:
        assert DocumentHeading().words(line) == expected

    def test_a_heading_with_and_without_its_icon_is_the_same(self) -> None:
        assert DocumentHeading().same("## 📑 Summary", "## Summary")

    def test_a_heading_with_a_variation_selector_icon_is_the_same_as_one_without(self) -> None:
        assert DocumentHeading().same("## ☑️ Acceptance criteria", "## Acceptance criteria")

    def test_two_headings_with_other_words_differ(self) -> None:
        assert not DocumentHeading().same("## 📑 Summary", "## 📑 Contents")

    def test_two_headings_of_other_levels_differ(self) -> None:
        assert not DocumentHeading().same("## Summary", "### Summary")
