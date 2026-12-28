from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple

# First-party imports
from tests.e2e.parity.checklist.row import ChecklistRow
from tests.e2e.parity.inventory.item import InventoryItem


class CheckVerdict(NamedTuple):
    """What the parity check found, which holds the removal of the bootstrap while anything is listed.

    Attributes:
        missing (List[InventoryItem]): The items of the bootstrap with no row.
        stale (List[ChecklistRow]): The rows whose item is no item of the bootstrap.
        untested (List[ChecklistRow]): The rows that name no test that exists.
        undecided (List[ChecklistRow]): The dropped rows without their why or the owner's decision.
        failing (List[ChecklistRow]): The rows in the state ``failing``.
    """

    missing: List[InventoryItem]
    stale: List[ChecklistRow]
    untested: List[ChecklistRow]
    undecided: List[ChecklistRow]
    failing: List[ChecklistRow]

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def held(self) -> bool:
        """Say whether the removal of the bootstrap is held.

        Returns:
            bool: True when any of the five lists holds an entry.
        """
        return any((self.missing, self.stale, self.untested, self.undecided, self.failing))

    def lines(self) -> List[str]:
        """Word every finding, one line each.

        Returns:
            List[str]: The lines of the missing, stale, untested, undecided and failing entries, in that order.
        """
        return [
            *(f"No row for {item.source} {item.item}." for item in self.missing),
            *(f"Line {row.line}: {row.source} {row.item} is no item of the bootstrap." for row in self.stale),
            *(f"Line {row.line}: {row.source} {row.item} names no test that exists." for row in self.untested),
            *(
                f"Line {row.line}: {row.source} {row.item} is dropped without its why and the owner's decision."
                for row in self.undecided
            ),
            *(
                f"Line {row.line}: {row.source} {row.item} fails, the engine lacks {row.feature}."
                for row in self.failing
            ),
        ]
