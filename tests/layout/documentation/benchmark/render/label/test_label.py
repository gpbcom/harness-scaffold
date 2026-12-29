from __future__ import annotations

import math
from typing import List, Tuple

import pytest

from tests.layout.documentation.benchmark.render.label.label import LabelLayout


class TestLabelLayout:
    X = 100.0
    Y = 200.0
    SIZE_PX = 16
    TEXT = "Scaffold"
    WIDTH_PX = 8 * 0.6 * 16

    def _span(self, anchor: str) -> Tuple[float, float]:
        shares = {"start": (0.0, 1.0), "middle": (-0.5, 0.5), "end": (-1.0, 0.0)}
        first, last = shares[anchor]
        return first * self.WIDTH_PX, last * self.WIDTH_PX

    def test_the_measures_are_in_em(self) -> None:
        assert LabelLayout.EM_NARROW == 0.6
        assert LabelLayout.EM_WIDE == 1.2
        assert LabelLayout.ASCENT == 0.8
        assert LabelLayout.DESCENT == 0.25
        assert LabelLayout.ANCHORS == ("start", "middle", "end")

    def test_the_smallest_text_of_a_chart_is_fourteen_pixels(self) -> None:
        assert LabelLayout.SIZE_PX_MIN == 14

    @pytest.mark.parametrize("size_px", [16, 24])
    @pytest.mark.parametrize(
        ("text", "width_em"),
        [
            ("", 0.0),
            ("Scaffold", 8 * 0.6),
            ("a b", 3 * 0.6),
            ("é", 0.6),
            ("✅ yes", 1.2 + 4 * 0.6),
            ("\U0001f50c plug", 1.2 + 5 * 0.6),
            ("\u4e2d", 1.2),
            ("\uff21", 1.2),
            ("\u2600\u27bf", 2 * 1.2),
            ("\u25ff\u27c0", 2 * 0.6),
            ("\U0001d400", 1.2),
            ("a\ufe00b\ufe0f", 2 * 0.6),
            ("\U0001f469\u200d\U0001f4bb", 2 * 1.2),
        ],
    )
    def test_the_width_adds_up_the_widths_of_the_characters(self, text: str, width_em: float, size_px: int) -> None:
        assert LabelLayout().width_px(text, size_px) == pytest.approx(width_em * size_px)

    @pytest.mark.parametrize("anchor", ["start", "middle", "end"])
    def test_a_level_label_runs_from_its_anchor(self, anchor: str) -> None:
        first, last = self._span(anchor)

        box = LabelLayout().box(self.X, self.Y, self.TEXT, self.SIZE_PX, anchor, 0.0)

        assert box == pytest.approx(
            (
                self.X + first,
                self.Y - LabelLayout.ASCENT * self.SIZE_PX,
                self.X + last,
                self.Y + LabelLayout.DESCENT * self.SIZE_PX,
            )
        )

    @pytest.mark.parametrize("anchor", ["start", "middle", "end"])
    def test_a_label_turned_upright_reads_upwards(self, anchor: str) -> None:
        first, last = self._span(anchor)

        box = LabelLayout().box(self.X, self.Y, self.TEXT, self.SIZE_PX, anchor, -90.0)

        assert box == pytest.approx(
            (
                self.X - LabelLayout.ASCENT * self.SIZE_PX,
                self.Y - last,
                self.X + LabelLayout.DESCENT * self.SIZE_PX,
                self.Y - first,
            )
        )

    @pytest.mark.parametrize("anchor", ["start", "middle", "end"])
    def test_a_slanted_label_has_the_box_around_its_turned_rectangle(self, anchor: str) -> None:
        first, last = self._span(anchor)
        ascent_px = LabelLayout.ASCENT * self.SIZE_PX
        descent_px = LabelLayout.DESCENT * self.SIZE_PX
        half = math.sqrt(0.5)

        box = LabelLayout().box(self.X, self.Y, self.TEXT, self.SIZE_PX, anchor, -45.0)

        assert box == pytest.approx(
            (
                self.X + half * (first - ascent_px),
                self.Y - half * (last + ascent_px),
                self.X + half * (last + descent_px),
                self.Y - half * (first - descent_px),
            )
        )

    @pytest.mark.parametrize(
        ("second", "overlapping"),
        [
            ((20.0, 0.0, 30.0, 10.0), False),
            ((0.0, 20.0, 10.0, 30.0), False),
            ((5.0, 5.0, 15.0, 15.0), True),
            ((-5.0, 4.0, 15.0, 6.0), True),
            ((2.0, 2.0, 8.0, 8.0), True),
            ((-5.0, -5.0, 15.0, 15.0), True),
            ((0.0, 0.0, 10.0, 10.0), True),
            ((10.0, 0.0, 20.0, 10.0), False),
            ((0.0, 10.0, 10.0, 20.0), False),
            ((10.0, 10.0, 20.0, 20.0), False),
        ],
    )
    def test_two_boxes_overlap_only_when_they_share_an_area(
        self, second: Tuple[float, float, float, float], overlapping: bool
    ) -> None:
        layout = LabelLayout()
        first = (0.0, 0.0, 10.0, 10.0)

        assert layout.overlap(first, second) is overlapping
        assert layout.overlap(second, first) is overlapping

    def test_an_unknown_anchor_is_refused(self) -> None:
        with pytest.raises(ValueError, match="centre"):
            LabelLayout().box(self.X, self.Y, self.TEXT, self.SIZE_PX, "centre", 0.0)

    @pytest.mark.parametrize("size_px", [0, -1])
    def test_a_box_of_a_size_below_one_is_refused(self, size_px: int) -> None:
        with pytest.raises(ValueError, match=str(size_px)):
            LabelLayout().box(self.X, self.Y, self.TEXT, size_px, "start", 0.0)

    @pytest.mark.parametrize("size_px", [0, -1])
    def test_a_width_of_a_size_below_one_is_refused(self, size_px: int) -> None:
        with pytest.raises(ValueError, match=str(size_px)):
            LabelLayout().width_px(self.TEXT, size_px)

    @pytest.mark.parametrize(
        ("text", "lines_max", "lines"),
        [
            ("Reproducibility", 1, ["Reproducibility"]),
            ("Reproducibility", 2, ["Reproducibility"]),
            ("Everything Claude Code (ECC)", 2, ["Everything", "Claude Code (ECC)"]),
            ("Brownfield and reverse engineering", 2, ["Brownfield and", "reverse engineering"]),
            ("Brownfield and reverse engineering", 1, ["Brownfield and reverse engineering"]),
        ],
    )
    def test_a_text_is_wrapped_so_that_its_widest_line_is_the_narrowest(
        self, text: str, lines_max: int, lines: List[str]
    ) -> None:
        wrapped = LabelLayout().wrap(text, self.SIZE_PX, lines_max)

        assert wrapped == lines
        assert " ".join(wrapped) == text

    def test_the_first_of_two_splits_of_the_same_width_is_taken(self) -> None:
        assert LabelLayout().wrap("aa bb aa", self.SIZE_PX, 2) == ["aa", "bb aa"]

    def test_a_wrap_into_no_line_is_refused(self) -> None:
        with pytest.raises(ValueError, match="0"):
            LabelLayout().wrap(self.TEXT, self.SIZE_PX, 0)

    @pytest.mark.parametrize("size_px", [0, -1])
    def test_a_wrap_of_a_size_below_one_is_refused(self, size_px: int) -> None:
        with pytest.raises(ValueError, match=str(size_px)):
            LabelLayout().wrap(self.TEXT, size_px, 2)
