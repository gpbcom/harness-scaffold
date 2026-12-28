from __future__ import annotations

# Standard library imports
import colorsys
import re
from pathlib import Path
from typing import ClassVar, List, Set, Tuple
from xml.etree import ElementTree

# Third-party imports
import pytest


class TestLogo:
    ASSETS: ClassVar[Path] = Path(__file__).resolve().parents[4] / "assets"
    SVG: ClassVar[str] = "{http://www.w3.org/2000/svg}"
    XLINK_HREF: ClassVar[str] = "{http://www.w3.org/1999/xlink}href"
    FILES: ClassVar[List[str]] = ["logo-mark.svg", "logo.svg"]
    PAINT_ATTRIBUTES: ClassVar[List[str]] = ["fill", "stroke", "stop-color", "style"]
    SATURATION_MIN: ClassVar[float] = 0.9
    LIGHTNESS_MIN: ClassVar[float] = 0.45
    LIGHTNESS_MAX: ClassVar[float] = 0.65
    NEON_COUNT_MIN: ClassVar[int] = 3
    BACKGROUND_RATIO_MIN: ClassVar[float] = 0.9

    def _root(self, name: str) -> ElementTree.Element:
        return ElementTree.parse(self.ASSETS / name).getroot()

    def _size(self, name: str) -> Tuple[float, float]:
        view_box = self._root(name).attrib["viewBox"].split()
        return float(view_box[2]), float(view_box[3])

    def _colours(self, name: str) -> Set[str]:
        colours: Set[str] = set()
        for element in self._root(name).iter():
            for attribute in self.PAINT_ATTRIBUTES:
                value = re.sub(r"url\([^)]*\)", "", element.get(attribute, ""))
                for digits in re.findall(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", value):
                    full = digits if len(digits) == 6 else "".join(digit * 2 for digit in digits)
                    colours.add(full.lower())
        return colours

    def _is_neon(self, colour: str) -> bool:
        red, green, blue = (int(colour[start : start + 2], 16) / 255 for start in (0, 2, 4))
        _, lightness, saturation = colorsys.rgb_to_hls(red, green, blue)
        return saturation >= self.SATURATION_MIN and self.LIGHTNESS_MIN <= lightness <= self.LIGHTNESS_MAX

    def test_the_mark_is_square(self) -> None:
        width, height = self._size("logo-mark.svg")

        assert width == height

    def test_the_wordmark_is_wider_than_it_is_high(self) -> None:
        width, height = self._size("logo.svg")

        assert width > height

    @pytest.mark.parametrize("name", FILES)
    def test_each_file_has_a_glow(self, name: str) -> None:
        blurs = self._root(name).findall(f".//{self.SVG}filter/{self.SVG}feGaussianBlur")

        assert blurs

    @pytest.mark.parametrize("name", FILES)
    def test_each_file_uses_at_least_three_neon_colours(self, name: str) -> None:
        neon = {colour for colour in self._colours(name) if self._is_neon(colour)}

        assert len(neon) >= self.NEON_COUNT_MIN, neon

    def test_the_mark_has_a_painted_background_that_covers_it(self) -> None:
        width, height = self._size("logo-mark.svg")

        backgrounds = [
            rect
            for rect in self._root("logo-mark.svg").findall(f"{self.SVG}rect")
            if float(rect.get("width", "0")) >= self.BACKGROUND_RATIO_MIN * width
            and float(rect.get("height", "0")) >= self.BACKGROUND_RATIO_MIN * height
            and rect.get("fill", "") != "none"
        ]

        assert backgrounds

    @pytest.mark.parametrize("word", ["Harness", "Scaffold"])
    def test_the_wordmark_writes_the_name(self, word: str) -> None:
        texts = ["".join(text.itertext()) for text in self._root("logo.svg").iter(f"{self.SVG}text")]

        assert any(word in text for text in texts), texts

    @pytest.mark.parametrize("name", FILES)
    def test_each_file_holds_no_script(self, name: str) -> None:
        assert not list(self._root(name).iter(f"{self.SVG}script"))

    @pytest.mark.parametrize("name", FILES)
    def test_each_file_links_to_no_external_file(self, name: str) -> None:
        links = [
            element.get(attribute, "") for element in self._root(name).iter() for attribute in ("href", self.XLINK_HREF)
        ]

        assert not [link for link in links if link.startswith(("http://", "https://"))]
