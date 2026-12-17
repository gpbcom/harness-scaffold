from __future__ import annotations

from typing import Optional

import pytest

from hscaffold.core.terminal.output.console.line.line import LineWrapper

SENTENCE = (
    "The engine reads the harness file, checks every key against its model, and reports each problem "
    "with the line it was found on so that a person in a narrow terminal can still read it all."
)
LONG_PATH = "/home/someone/projects/a-very-long-folder-name/with/many/parts/harness.yaml"


class TestLineWrapper:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("abc", 3),
            ("✅", 2),
            ("⚠️", 2),
            ("\u2139\ufe0f", 2),
            ("日本", 4),
            ("", 0),
            ("✅ done", 7),
        ],
    )
    def test_cell_width_counts_icons_and_wide_letters_as_two_columns(self, text: str, expected: int) -> None:
        assert LineWrapper().cell_width(text) == expected

    @pytest.mark.parametrize("width", [120, 79, 60, 40])
    def test_a_sentence_wraps_within_the_width_without_cutting_a_word(self, width: int) -> None:
        wrapper = LineWrapper()
        lines = wrapper.wrap(SENTENCE, width)
        assert all(wrapper.cell_width(line) <= width for line in lines)
        assert " ".join(line.strip() for line in lines).split() == SENTENCE.split()
        assert not any(line.endswith(" ") for line in lines)
        assert len(lines) > 1 or width == 120

    def test_an_indent_starts_the_second_and_later_lines(self) -> None:
        wrapper = LineWrapper()
        lines = wrapper.wrap(SENTENCE, 40, indent=4)
        assert len(lines) > 2
        assert not lines[0].startswith(" ")
        assert all(line.startswith("    ") for line in lines[1:])
        assert all(wrapper.cell_width(line) <= 40 for line in lines)

    def test_a_path_longer_than_the_width_comes_out_whole_on_its_own_line(self) -> None:
        lines = LineWrapper().wrap(f"See {LONG_PATH} for the settings", 40)
        assert LONG_PATH in [line.strip() for line in lines]

    def test_no_width_returns_the_source_lines_unchanged(self) -> None:
        long_line = " ".join(["word"] * 40)
        assert len(long_line) > 150
        assert LineWrapper().wrap(f"{long_line}\nshort", None) == [long_line, "short"]

    @pytest.mark.parametrize("width", [None, 40])
    def test_an_empty_text_gives_one_empty_line(self, width: Optional[int]) -> None:
        assert LineWrapper().wrap("", width) == [""]

    def test_an_empty_source_line_is_kept(self) -> None:
        assert LineWrapper().wrap("a\n\nb", 40) == ["a", "", "b"]

    def test_an_icon_is_never_left_alone_at_the_end_of_a_line(self) -> None:
        wrapper = LineWrapper()
        text = "⚠️ warning Some text that is long enough to need several lines in a narrow terminal"
        lines = wrapper.wrap(text, 20)
        assert all(wrapper.cell_width(line) <= 20 for line in lines)
        assert all(line.strip() != "⚠️" for line in lines)
        assert lines[0].startswith("⚠️ warning")
        assert " ".join(line.strip() for line in lines).split() == text.split()

    def test_icons_count_as_two_columns_when_wrapping(self) -> None:
        wrapper = LineWrapper()
        lines = wrapper.wrap("✅ ✅ ✅ ✅ ✅", 8)
        assert all(wrapper.cell_width(line) <= 8 for line in lines)
        assert len(lines) > 1

    def test_a_kept_badge_in_the_middle_of_a_line_is_never_split(self) -> None:
        wrapper = LineWrapper()
        text = "step 1/3 Claude Code (project): [ok] done, 38 files"
        lines = wrapper.wrap(text, 40, 2, keep="[ok] done")
        assert any("[ok] done" in line for line in lines)
        assert all(wrapper.cell_width(line) <= 40 for line in lines)
        assert " ".join(line.strip() for line in lines).split() == text.split()

    def test_a_kept_badge_that_does_not_fit_moves_whole_to_the_next_line(self) -> None:
        lines = LineWrapper().wrap("step 1/3 Claude Code (project): ✅ done, 1 s", 36, 2, keep="✅ done")
        assert lines == ["step 1/3 Claude Code (project):", "  ✅ done, 1 s"]
