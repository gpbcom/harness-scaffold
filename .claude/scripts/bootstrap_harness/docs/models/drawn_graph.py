from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, NamedTuple, Optional


class DrawnGraph(NamedTuple):
    """The graph of one folder, as the drawer drew it.

    Attributes:
        svg (Optional[Path]): The SVG written, ``None`` when the folder holds no code.
        most_connected (List[str]): Its most connected nodes, such as ``Store (12 edges)``, the most connected first.
    """

    svg: Optional[Path]
    most_connected: List[str]
