from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Optional


class ScorePalette:
    """The colours of every chart of the benchmark, each drawn on its own light background (REQ-T11-10, NFR-ACC-07).

    Attributes:
        BACKGROUND (ClassVar[str]): The background of every chart.
        BORDER (ClassVar[str]): The border of that background.
        CORNER_PX (ClassVar[int]): The radius of its corners.
        TEXT_COLOUR (ClassVar[str]): The colour of every label.
        FILLS (ClassVar[Dict[Optional[str], str]]): The fill of each score, ``None`` standing for a criterion with no
            cell.
        STROKES (ClassVar[Dict[Optional[str], str]]): The outline of each score.
        TEXT_CONTRAST_MIN (ClassVar[float]): The least contrast of a label.
        SHAPE_CONTRAST_MIN (ClassVar[float]): The least contrast of an outline.
        FILL_CONTRAST_MIN (ClassVar[float]): The least contrast between the fills of the compared scores and of no
            cell.
        COLOUR_PATTERN (ClassVar[str]): The shape of a ``#rrggbb`` colour.

    Notes:
        - A chart has one version, readable on any page, since it carries its own background.
        - The fills differ in luminance, and every chart also draws the symbol of a score, so no meaning rests on
          colour alone.
    """

    BACKGROUND: ClassVar[str] = "#ffffff"
    BORDER: ClassVar[str] = "#d0d7de"
    CORNER_PX: ClassVar[int] = 6
    TEXT_COLOUR: ClassVar[str] = "#1f2328"
    FILLS: ClassVar[Dict[Optional[str], str]] = {
        "✅": "#b4e2b4",
        "🔌": "#a9c9f5",
        "🟡": "#fee59e",
        "❌": "#eea097",
        "❔": "#d3d7dc",
        "➖": "#e4e7ea",
        None: "#f6f8fa",
    }
    STROKES: ClassVar[Dict[Optional[str], str]] = {
        "✅": "#2e7d32",
        "🔌": "#1f5fa8",
        "🟡": "#8a5a00",
        "❌": "#b3261e",
        "❔": "#5f6368",
        "➖": "#6e7378",
        None: "#80858b",
    }
    TEXT_CONTRAST_MIN: ClassVar[float] = 4.5
    SHAPE_CONTRAST_MIN: ClassVar[float] = 3.0
    FILL_CONTRAST_MIN: ClassVar[float] = 1.15
    COLOUR_PATTERN: ClassVar[str] = r"#[0-9a-f]{6}"

    ############################
    # Internal Helpers Methods #
    ############################

    def _of_score(self, colours: Dict[Optional[str], str], score: Optional[str]) -> str:
        """Find the colour of a score.

        Args:
            colours (Dict[Optional[str], str]): The colour of each score.
            score (Optional[str]): The symbol, ``None`` without a cell.

        Returns:
            str: The colour.

        Raises:
            ValueError: If the score is unknown.
        """
        if score not in colours:
            known = ", ".join(symbol for symbol in colours if symbol is not None)
            raise ValueError(
                f"Invalid score: {score!r}. "  # noqa: E501
                f"Must be None or one of {known}."
            )
        return colours[score]

    def _luminance(self, colour: str) -> float:
        """Compute the WCAG 2 relative luminance of a colour.

        Args:
            colour (str): The ``#rrggbb`` colour.

        Returns:
            float: Its luminance, from 0.0 to 1.0.

        Raises:
            ValueError: If the colour is no ``#rrggbb``.
        """
        if not re.fullmatch(self.COLOUR_PATTERN, colour):
            raise ValueError(
                f"Invalid colour: {colour!r}. "  # noqa: E501
                "Must be written as #rrggbb."
            )
        shares = [int(colour[start : start + 2], 16) / 255 for start in (1, 3, 5)]
        red, green, blue = [share / 12.92 if share <= 0.04045 else ((share + 0.055) / 1.055) ** 2.4 for share in shares]
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue

    ############################
    # Publicly Exposed Methods #
    ############################

    def background(self) -> str:
        """Give the background of every chart.

        Returns:
            str: The colour.
        """
        return self.BACKGROUND

    def border(self) -> str:
        """Give the border of the background.

        Returns:
            str: The colour.
        """
        return self.BORDER

    def text(self) -> str:
        """Give the colour of every label.

        Returns:
            str: The colour.
        """
        return self.TEXT_COLOUR

    def fill(self, score: Optional[str]) -> str:
        """Give the fill of a cell or bar segment.

        Args:
            score (Optional[str]): The symbol, ``None`` for a criterion with no cell.

        Returns:
            str: The colour.

        Raises:
            ValueError: If the score is unknown.
        """
        return self._of_score(self.FILLS, score)

    def stroke(self, score: Optional[str]) -> str:
        """Give the outline of a cell or bar segment.

        Args:
            score (Optional[str]): The symbol, ``None`` for a criterion with no cell.

        Returns:
            str: The colour.

        Raises:
            ValueError: If the score is unknown.
        """
        return self._of_score(self.STROKES, score)

    def contrast(self, first: str, second: str) -> float:
        """Compute the WCAG 2 contrast ratio of two colours.

        Args:
            first (str): One ``#rrggbb`` colour.
            second (str): The other one.

        Returns:
            float: The ratio, from 1.0 to 21.0, the same in either order.

        Raises:
            ValueError: If a colour is no ``#rrggbb``.
        """
        darker, lighter = sorted((self._luminance(first), self._luminance(second)))
        return (lighter + 0.05) / (darker + 0.05)
