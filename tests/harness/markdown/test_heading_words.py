from __future__ import annotations

import pytest

from bootstrap_harness.markdown.markdown_heading_words import MarkdownHeadingWords


class TestMarkdownHeadingWords:
    @pytest.mark.parametrize(
        ("heading", "expected"),
        [
            ('## <a id="x"></a>📆 Events', "Events"),
            ("## 📝 Events", "Events"),
            ("Events", "Events"),
            ("📆 Events", "Events"),
            ("⚙️ How it works", "How it works"),
            ("## 🕸️ Task graph", "Task graph"),
            ("⏱️ Timings", "Timings"),
            ('## <a id="a"></a><a id="b"></a>📆 Events', "Events"),
            ('### <a id="k01"></a>K01: Title', "K01: Title"),
            ("K01: Title", "K01: Title"),
            ("###### Deep", "Deep"),
        ],
    )
    def test_words_leaves_out_marks_anchors_and_icons(self, heading: str, expected: str) -> None:
        assert MarkdownHeadingWords().words(heading) == expected

    @pytest.mark.parametrize(
        ("heading", "expected"),
        [
            ("## 🕸️ Task graph", "🕸️"),
            ("⚙️ How it works", "⚙️"),
            ('## <a id="x"></a>📆 Events', "📆"),
            ("## Events", ""),
            ("Events", ""),
        ],
    )
    def test_icon_returns_the_leading_icon_or_nothing(self, heading: str, expected: str) -> None:
        assert MarkdownHeadingWords().icon(heading) == expected

    @pytest.mark.parametrize("level", [1, 2, 3, 4, 5, 6])
    def test_level_counts_the_marks_of_a_heading(self, level: int) -> None:
        assert MarkdownHeadingWords().level("#" * level + " Title") == level

    @pytest.mark.parametrize("line", ["#hashtag", "plain text", "", "####### Seven"])
    def test_level_of_a_line_that_is_no_heading_is_zero(self, line: str) -> None:
        assert MarkdownHeadingWords().level(line) == 0

    @pytest.mark.parametrize(
        ("left", "right"),
        [("## 📝 Events", "## 📆 Events"), ("## 📝 Events", "Events")],
    )
    def test_same_ignores_icons(self, left: str, right: str) -> None:
        assert MarkdownHeadingWords().same(left, right)

    def test_same_is_false_for_other_words(self) -> None:
        assert not MarkdownHeadingWords().same("Events", "Event log")

    def test_same_is_case_sensitive(self) -> None:
        assert not MarkdownHeadingWords().same("Events", "events")

    def test_find_returns_the_first_matching_index(self) -> None:
        lines = ["intro", "## 📝 Events", "text", "## Events"]
        assert MarkdownHeadingWords().find(lines, 2, "Events") == 1

    def test_find_ignores_a_heading_of_another_level(self) -> None:
        lines = ["# Events", "### Events", "## Events"]
        assert MarkdownHeadingWords().find(lines, 2, "Events") == 2

    def test_find_returns_none_without_such_a_heading(self) -> None:
        assert MarkdownHeadingWords().find(["# Events", "text"], 2, "Events") is None
