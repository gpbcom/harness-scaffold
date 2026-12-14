from __future__ import annotations

# First-party imports
from pkg.exception import SEOrderInvalidTotal


class OrderCheck:
    """The check of an order's total."""

    def check(self, total: int) -> None:
        """Check a total.

        Args:
            total (int): The total, in cents.

        Raises:
            SEOrderInvalidTotal: When the total is negative.
        """
        if total < 0:
            raise SEOrderInvalidTotal(f"Invalid total: {total!r}. Must be positive.")
