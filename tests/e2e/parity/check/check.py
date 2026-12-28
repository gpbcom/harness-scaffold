from __future__ import annotations

# Standard library imports
import ast
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from tests.e2e.parity.check.verdict import CheckVerdict
from tests.e2e.parity.checklist.checklist import ParityChecklist
from tests.e2e.parity.checklist.row import ChecklistRow
from tests.e2e.parity.inventory.inventory import BootstrapInventory
from tests.e2e.parity.inventory.item import InventoryItem


class ParityCheck:
    """Compare the parity checklist with what the bootstrap holds, before the engine replaces it.

    Attributes:
        PAGE (ClassVar[str]): The checklist page, from the repository root.
        root (Path): The repository root.
        checklist (ParityChecklist): The checklist page read.
        inventory (BootstrapInventory): What the bootstrap holds.

    Notes:
        It only reads, and changes no file of the bootstrap (D34).
    """

    PAGE: ClassVar[str] = "docs/technical/parity.md"

    def __init__(
        self,
        root: Path,
        checklist: Optional[ParityChecklist] = None,
        inventory: Optional[BootstrapInventory] = None,
    ) -> None:
        """Keep what is compared.

        Args:
            root (Path): The repository root.
            checklist (Optional[ParityChecklist]): The checklist, ``None`` for the page of the root.
            inventory (Optional[BootstrapInventory]): The inventory, ``None`` for the one of the root.
        """
        self.root = root
        self.checklist = checklist if checklist else ParityChecklist(root / self.PAGE)
        self.inventory = inventory if inventory else BootstrapInventory(root)

    ############################
    # Internal Helpers Methods #
    ############################

    def _names_a_test(self, row: ChecklistRow) -> bool:
        """Say whether the test a row names exists, reading its file's text and never importing it.

        Args:
            row (ChecklistRow): The row.

        Returns:
            bool: True when the file has a top-level class of that name holding a function of that name.
        """
        path = self.root / row.test_file
        names = row.test.split(".")
        if not row.test_file or not path.is_file() or len(names) != 2 or not all(names):
            return False
        class_name, function_name = names
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=row.test_file)
        return any(
            isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)) and member.name == function_name
            for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == class_name
            for member in node.body
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def missing(self) -> List[InventoryItem]:
        """List the items of the bootstrap with no row.

        Returns:
            List[InventoryItem]: The items, in inventory order.
        """
        listed: Set[Tuple[str, str]] = {(row.source, row.item) for row in self.checklist.rows()}
        return [item for item in self.inventory.items() if (item.source, item.item) not in listed]

    def stale(self) -> List[ChecklistRow]:
        """List the rows whose item the bootstrap does not hold.

        Returns:
            List[ChecklistRow]: The rows, in page order.
        """
        held: Set[Tuple[str, str]] = {(item.source, item.item) for item in self.inventory.items()}
        return [row for row in self.checklist.rows() if (row.source, row.item) not in held]

    def untested(self) -> List[ChecklistRow]:
        """List the rows that name no test that exists.

        Returns:
            List[ChecklistRow]: The rows, in page order.
        """
        return [row for row in self.checklist.rows() if not self._names_a_test(row)]

    def undecided(self) -> List[ChecklistRow]:
        """List the dropped rows without their why or the owner's decision.

        Returns:
            List[ChecklistRow]: The rows, in page order.
        """
        return [row for row in self.checklist.rows() if row.state == "dropped" and not (row.why and row.decision)]

    def failing(self) -> List[ChecklistRow]:
        """List the rows in the state ``failing``.

        Returns:
            List[ChecklistRow]: The rows, in page order.
        """
        return [row for row in self.checklist.rows() if row.state == "failing"]

    def verdict(self) -> CheckVerdict:
        """Run the whole check.

        Returns:
            CheckVerdict: Every finding.
        """
        return CheckVerdict(
            missing=self.missing(),
            stale=self.stale(),
            untested=self.untested(),
            undecided=self.undecided(),
            failing=self.failing(),
        )
