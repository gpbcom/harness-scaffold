from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from bootstrap_harness.docs.graph_drawer import GraphDrawer


class QuickDrawer(GraphDrawer):
    """A drawer whose graphify runs may last two seconds at least, not minutes, so a hung one is stopped at once."""

    TIMEOUT_S_MIN: ClassVar[int] = 2
