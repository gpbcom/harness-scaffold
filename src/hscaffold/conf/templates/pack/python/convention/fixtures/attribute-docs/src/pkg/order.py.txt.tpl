from __future__ import annotations

# Standard library imports
from typing import ClassVar, List


class Order:
    """An order of the shop.

    Attributes:
        LINES_MAX (int): The most lines an order holds.
        total (int): The total, in cents.
    """

    LINES_MAX: ClassVar[int] = 50

    def __init__(self, total: int) -> None:
        """Create an order.

        Args:
            total (int): The total, in cents.
        """
        self.total = total
        self.lines: List[str] = []
