from __future__ import annotations

# Standard library imports
import math
import unicodedata
from itertools import combinations
from typing import ClassVar, List, Tuple


class LabelLayout:
    """The estimated box of an SVG text label, so that no two labels overlap (REQ-T11-10, NFR-ACC-07).

    Attributes:
        EM_NARROW (ClassVar[float]): The width of a character, in em.
        EM_WIDE (ClassVar[float]): The width of an emoji or a wide character, in em.
        ASCENT (ClassVar[float]): The height above the baseline, in em.
        DESCENT (ClassVar[float]): The height below the baseline, in em.
        ANCHORS (ClassVar[Tuple[str, ...]]): The values of SVG's ``text-anchor``.
        SIZE_PX_MIN (ClassVar[int]): The smallest text a chart may draw.
    """

    EM_NARROW: ClassVar[float] = 0.6
    EM_WIDE: ClassVar[float] = 1.2
    ASCENT: ClassVar[float] = 0.8
    DESCENT: ClassVar[float] = 0.25
    ANCHORS: ClassVar[Tuple[str, ...]] = ("start", "middle", "end")
    SIZE_PX_MIN: ClassVar[int] = 14

    ############################
    # Internal Helpers Methods #
    ############################

    def _width_em(self, character: str) -> float:
        """Estimate the width of one character.

        Args:
            character (str): The character.

        Returns:
            float: Its width in em, 0.0 for a variation selector or a zero-width joiner.
        """
        code = ord(character)
        if 0xFE00 <= code <= 0xFE0F or code == 0x200D:
            return 0.0
        wide = unicodedata.east_asian_width(character) in ("W", "F") or code > 0xFFFF or 0x2600 <= code <= 0x27BF
        return self.EM_WIDE if wide else self.EM_NARROW

    ############################
    # Publicly Exposed Methods #
    ############################

    def width_px(self, text: str, size_px: int) -> float:
        """Estimate the width of a text.

        Args:
            text (str): The text.
            size_px (int): The font size.

        Returns:
            float: The sum of the widths of its characters.

        Raises:
            ValueError: If the size is below 1.
        """
        if size_px < 1:
            raise ValueError(
                f"Invalid size_px: {size_px!r}. "  # noqa: E501
                "Must be at least 1."
            )
        return sum(self._width_em(character) for character in text) * size_px

    def wrap(self, text: str, size_px: int, lines_max: int) -> List[str]:
        """Wrap a text so that its widest line is as narrow as possible.

        Args:
            text (str): The text, its words separated by spaces.
            size_px (int): The font size.
            lines_max (int): The most lines the text may take.

        Returns:
            List[str]: The lines, which joined by a space give the text back.

        Raises:
            ValueError: If the size or ``lines_max`` is below 1.

        Notes:
            - A word is never cut.
            - Of the splits of the same width, the one with the fewest lines and then the earliest breaks is taken.
        """
        if lines_max < 1:
            raise ValueError(
                f"Invalid lines_max: {lines_max!r}. "  # noqa: E501
                "Must be at least 1."
            )
        words = text.split(" ")
        splits = [
            [" ".join(words[start:end]) for start, end in zip((0, *breaks), (*breaks, len(words)), strict=True)]
            for count in range(min(lines_max, len(words)))
            for breaks in combinations(range(1, len(words)), count)
        ]
        return min(splits, key=lambda lines: max(self.width_px(line, size_px) for line in lines))

    def box(
        self, x: float, y: float, text: str, size_px: int, anchor: str, rotate_deg: float
    ) -> Tuple[float, float, float, float]:
        """Estimate the box of a label.

        Args:
            x (float): The horizontal position of the anchor.
            y (float): The baseline.
            text (str): The text.
            size_px (int): The font size.
            anchor (str): Which point of the text ``x`` is.
            rotate_deg (float): The turn about ``(x, y)``, as SVG's ``rotate(deg x y)`` turns it.

        Returns:
            Tuple[float, float, float, float]: ``(left, top, right, bottom)`` of the axis-aligned box around the
            turned label.

        Raises:
            ValueError: If the anchor is unknown or the size is below 1.
        """
        if anchor not in self.ANCHORS:
            raise ValueError(
                f"Invalid anchor: {anchor!r}. "  # noqa: E501
                f"Must be one of {', '.join(self.ANCHORS)}."
            )
        width = self.width_px(text, size_px)
        first = -width * self.ANCHORS.index(anchor) / 2
        cosine = math.cos(math.radians(rotate_deg))
        sine = math.sin(math.radians(rotate_deg))
        corners = [
            (x + along * cosine - across * sine, y + along * sine + across * cosine)
            for along in (first, first + width)
            for across in (-self.ASCENT * size_px, self.DESCENT * size_px)
        ]
        across_page = [corner[0] for corner in corners]
        down_page = [corner[1] for corner in corners]
        return min(across_page), min(down_page), max(across_page), max(down_page)

    def overlap(self, first: Tuple[float, float, float, float], second: Tuple[float, float, float, float]) -> bool:
        """Tell whether two boxes share an area.

        Args:
            first (Tuple[float, float, float, float]): One ``(left, top, right, bottom)`` box.
            second (Tuple[float, float, float, float]): The other one.

        Returns:
            bool: ``True`` when they do, ``False`` when they are apart or only touch.
        """
        return first[0] < second[2] and second[0] < first[2] and first[1] < second[3] and second[1] < first[3]
