from __future__ import annotations

import pytest

from tests.layout.documentation.demo.contrast.contrast import ColourContrast


class TestColourContrast:
    def test_the_least_ratio_is_four_and_a_half_to_one(self) -> None:
        assert ColourContrast.RATIO_MIN == 4.5

    def test_black_on_white_is_twenty_one_to_one(self) -> None:
        assert ColourContrast().ratio("#000000", "#FFFFFF") == pytest.approx(21.0)

    @pytest.mark.parametrize(
        ("first", "second", "expected"),
        [
            ("#FFFFFF", "#FFFFFF", 1.0),
            ("#FF0000", "#FFFFFF", 3.998),
            ("#00FF00", "#000000", 15.304),
            ("#0000FF", "#FFFFFF", 8.592),
            ("#767676", "#FFFFFF", 4.542),
        ],
        ids=["same-colour", "red", "green", "blue", "grey"],
    )
    def test_the_ratio_follows_the_relative_luminance(self, first: str, second: str, expected: float) -> None:
        assert ColourContrast().ratio(first, second) == pytest.approx(expected, abs=0.001)

    @pytest.mark.parametrize(("first", "second"), [("#000000", "#FFFFFF"), ("#123456", "#ABCDEF")])
    def test_the_ratio_is_the_same_in_either_order(self, first: str, second: str) -> None:
        contrast = ColourContrast()
        assert contrast.ratio(first, second) == pytest.approx(contrast.ratio(second, first))

    @pytest.mark.parametrize(
        ("short", "long"),
        [("#FFF", "#ffffff"), ("#fff", "#FFFFFF"), ("#1aF", "#11AAFF")],
    )
    def test_the_short_spelling_and_either_case_name_the_same_colour(self, short: str, long: str) -> None:
        contrast = ColourContrast()
        assert contrast.ratio(short, "#000000") == pytest.approx(contrast.ratio(long, "#000000"))

    @pytest.mark.parametrize(
        "colour",
        ["", "#", "white", "FFFFFF", "#FF", "#FFFF", "#FFFFFFF", "#GGGGGG", "#+1+1+1", "#ffffff ", "0xFFFFFF"],
    )
    def test_a_colour_that_is_not_hexadecimal_is_refused(self, colour: str) -> None:
        with pytest.raises(ValueError):  # noqa: PT011
            ColourContrast().ratio(colour, "#000000")
        with pytest.raises(ValueError):  # noqa: PT011
            ColourContrast().ratio("#000000", colour)

    def test_only_the_pairs_under_the_least_ratio_are_listed_in_order(self) -> None:
        pairs = [
            ("#777777", "#FFFFFF"),
            ("#000000", "#FFFFFF"),
            ("#767676", "#FFFFFF"),
            ("#fff", "#FFF"),
        ]
        assert ColourContrast().too_low(pairs) == ["#777777 on #FFFFFF: 4.48", "#fff on #FFF: 1.00"]

    def test_pairs_that_all_pass_give_an_empty_list(self) -> None:
        assert ColourContrast().too_low([("#000000", "#FFFFFF")]) == []
