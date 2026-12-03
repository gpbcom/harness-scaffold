from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import NamedTuple


class WriteTarget(NamedTuple):
    """The file a write tool call changes, as the ownership guard judges it.

    Attributes:
        tool (str): The tool of the call: ``Write``, ``Edit``, ``MultiEdit`` or ``NotebookEdit``.
        path (Path): The written path, absolute: a relative one is taken from the working folder.
        cwd (Path): The working folder of the call, resolved.
    """

    tool: str
    path: Path
    cwd: Path
