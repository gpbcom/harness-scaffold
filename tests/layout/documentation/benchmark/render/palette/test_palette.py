from __future__ import annotations

import inspect
import re
from itertools import combinations
from typing import List, Optional

import pytest

from tests.layout.documentation.benchmark.render.palette.palette import ScorePalette
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder


class TestScorePalette:
    FILLED = (*ScoreOrder.ORDER, None)
    SCORES = (*ScoreOrder.SCORES, None)
    HEX = re.compile(r"#[0-9a-f]{6}")

    def _luminance(self, colour: str) -> float:
        channels: List[float] = []
        for start in (1, 3, 5):
            value = int(colour[start : start + 2], 16) / 255
            channels.append(value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4)
        return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]

    def _ratio(self, first: str, second: str) -> float:
        low, high = sorted((self._luminance(first), self._luminance(second)))
        return (high + 0.05) / (low + 0.05)

    def test_the_background_is_white(self) -> None:
        assert ScorePalette.BACKGROUND == "#ffffff"
        assert ScorePalette().background() == "#ffffff"

    def test_the_border_is_the_one_listed(self) -> None:
        assert ScorePalette.BORDER == "#d0d7de"
        assert ScorePalette().border() == ScorePalette.BORDER

    def test_the_corners_are_rounded_by_six_pixels(self) -> None:
        assert ScorePalette.CORNER_PX == 6

    def test_the_least_contrasts_are_those_of_wcag_and_of_the_fills(self) -> None:
        assert ScorePalette.TEXT_CONTRAST_MIN == 4.5
        assert ScorePalette.SHAPE_CONTRAST_MIN == 3.0
        assert ScorePalette.FILL_CONTRAST_MIN == 1.15

    @pytest.mark.parametrize("name", ["THEMES", "BACKGROUNDS"])
    def test_there_is_no_theme(self, name: str) -> None:
        assert not hasattr(ScorePalette, name)

    @pytest.mark.parametrize(
        ("method", "parameters"),
        [("background", []), ("text", []), ("fill", ["score"]), ("stroke", ["score"])],
    )
    def test_no_method_takes_a_theme(self, method: str, parameters: List[str]) -> None:
        assert list(inspect.signature(getattr(ScorePalette(), method)).parameters) == parameters

    def test_black_on_white_has_the_highest_contrast(self) -> None:
        assert ScorePalette().contrast("#000000", "#ffffff") == pytest.approx(21.0)

    @pytest.mark.parametrize("colour", ["#000000", "#ffffff", "#1e2129", "#c0392b"])
    def test_a_colour_on_itself_has_no_contrast(self, colour: str) -> None:
        assert ScorePalette().contrast(colour, colour) == pytest.approx(1.0)

    @pytest.mark.parametrize(
        ("first", "second"),
        [
            ("#000000", "#ffffff"),
            ("#777777", "#ffffff"),
            ("#ff0000", "#00ff00"),
            ("#0000ff", "#1e2129"),
            ("#030303", "#0a0a0a"),
        ],
    )
    def test_the_contrast_is_the_wcag_ratio_in_either_order(self, first: str, second: str) -> None:
        palette = ScorePalette()
        expected = self._ratio(first, second)

        assert palette.contrast(first, second) == pytest.approx(expected)
        assert palette.contrast(second, first) == pytest.approx(expected)

    @pytest.mark.parametrize("score", SCORES)
    def test_the_text_is_readable_on_every_fill(self, score: Optional[str]) -> None:
        palette = ScorePalette()

        assert self._ratio(palette.text(), palette.fill(score)) >= ScorePalette.TEXT_CONTRAST_MIN

    def test_the_text_is_readable_on_the_background(self) -> None:
        palette = ScorePalette()

        assert self._ratio(palette.text(), palette.background()) >= ScorePalette.TEXT_CONTRAST_MIN

    @pytest.mark.parametrize("score", SCORES)
    def test_every_outline_stands_out_from_the_background(self, score: Optional[str]) -> None:
        palette = ScorePalette()

        assert self._ratio(palette.stroke(score), palette.background()) >= ScorePalette.SHAPE_CONTRAST_MIN

    @pytest.mark.parametrize(("first", "second"), list(combinations(FILLED, 2)))
    def test_the_fills_of_the_compared_scores_stay_apart(self, first: Optional[str], second: Optional[str]) -> None:
        palette = ScorePalette()

        assert self._ratio(palette.fill(first), palette.fill(second)) >= ScorePalette.FILL_CONTRAST_MIN

    @pytest.mark.parametrize("score", SCORES)
    def test_every_colour_is_written_as_lower_case_hexadecimal(self, score: Optional[str]) -> None:
        palette = ScorePalette()
        colours = (
            palette.background(),
            palette.border(),
            palette.text(),
            palette.fill(score),
            palette.stroke(score),
        )

        for colour in colours:
            assert self.HEX.fullmatch(colour), colour

    @pytest.mark.parametrize("score", ["yes", ""])
    @pytest.mark.parametrize("method", ["fill", "stroke"])
    def test_an_unknown_score_is_refused(self, method: str, score: str) -> None:
        with pytest.raises(ValueError, match=re.escape(repr(score))):
            getattr(ScorePalette(), method)(score)

    @pytest.mark.parametrize("colour", ["red", "#fff", "ffffff", "#gggggg", "#ffffff00"])
    def test_a_colour_that_is_not_hexadecimal_is_refused(self, colour: str) -> None:
        palette = ScorePalette()

        with pytest.raises(ValueError, match=re.escape(colour)):
            palette.contrast(colour, "#000000")
        with pytest.raises(ValueError, match=re.escape(colour)):
            palette.contrast("#000000", colour)
