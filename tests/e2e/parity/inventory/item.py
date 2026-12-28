from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class InventoryItem(NamedTuple):
    """One thing the bootstrap harness holds and the engine must replace.

    Attributes:
        source (str): Where it comes from: ``rule``, ``command`` or ``script``.
        item (str): The rule's ID, the command's skill name, or the POSIX path of the script or workflow.
    """

    source: str
    item: str
