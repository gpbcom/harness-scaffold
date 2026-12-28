from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class ChecklistRow(NamedTuple):
    """One row of the parity checklist page.

    Attributes:
        line (int): The line number of the row on the page, counted from 1.
        source (str): Where the item comes from, ``rule``, ``command`` or ``script``.
        item (str): The item of the bootstrap: a rule, a command's skill or a path from the repository root.
        feature (str): The engine's feature that replaces it.
        test_file (str): The test file's path from the repository root, empty when none.
        test (str): The test, as ``<TestClass>.<test_function>``, empty when none.
        state (str): The state of the item, ``carried``, ``failing`` or ``dropped``.
        why (str): Why the item is dropped, empty when none.
        decision (str): The owner's decision, empty when none.
    """

    line: int
    source: str
    item: str
    feature: str
    test_file: str
    test: str
    state: str
    why: str
    decision: str
