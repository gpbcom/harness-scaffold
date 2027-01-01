from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Pattern, Sequence, Tuple


class ColourContrast:
    """The WCAG 2.2 contrast between two colours (NFR-ACC-07).

    Attributes:
        RATIO_MIN (ClassVar[float]): The least ratio a text and its background may have.
        COLOUR (ClassVar[Pattern[str]]): A colour written ``#RRGGBB`` or ``#RGB``.
    """

    RATIO_MIN: ClassVar[float] = 4.5
    COLOUR: ClassVar[Pattern[str]] = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})")

    ############################
    # Internal Helpers Methods #
    ############################

    def _luminance(self, colour: str) -> float:
        """Give the relative luminance of an sRGB colour.

        Args:
            colour (str): The colour, ``#RRGGBB`` or ``#RGB``.

        Returns:
            float: The luminance, from 0 for black to 1 for white.

        Raises:
            ValueError: If the colour is written any other way.
        """
        match = self.COLOUR.fullmatch(colour)
        if match is None:
            raise ValueError(
                f"Invalid colour: {colour!r}. "  # noqa: E501
                f"Must be #RRGGBB or #RGB."
            )
        digits = match.group(1)
        if len(digits) == 3:
            digits = "".join(digit * 2 for digit in digits)
        shares = (int(digits[index : index + 2], 16) / 255 for index in (0, 2, 4))
        red, green, blue = (share / 12.92 if share <= 0.03928 else ((share + 0.055) / 1.055) ** 2.4 for share in shares)
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue

    ############################
    # Publicly Exposed Methods #
    ############################

    def ratio(self, first: str, second: str) -> float:
        """Give the contrast ratio of two colours, the same in either order.

        Args:
            first (str): One colour, ``#RRGGBB`` or ``#RGB``.
            second (str): The other colour, written the same way.

        Returns:
            float: The ratio, from 1 to 21.

        Raises:
            ValueError: If a colour is written any other way.
        """
        darker, lighter = sorted((self._luminance(first), self._luminance(second)))
        return (lighter + 0.05) / (darker + 0.05)

    def too_low(self, pairs: Sequence[Tuple[str, str]]) -> List[str]:
        """List the pairs of colours whose contrast is under the least ratio.

        Args:
            pairs (Sequence[Tuple[str, str]]): The pairs, each a text colour and its background.

        Returns:
            List[str]: ``<first> on <second>: <ratio>`` for each pair that fails, in order.

        Raises:
            ValueError: If a colour is written any other way than ``#RRGGBB`` or ``#RGB``.
        """
        measured = [(first, second, self.ratio(first, second)) for first, second in pairs]
        return [f"{first} on {second}: {ratio:.2f}" for first, second, ratio in measured if ratio < self.RATIO_MIN]
