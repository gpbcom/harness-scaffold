from __future__ import annotations

# Standard library imports
from typing import NamedTuple, Optional


class PathReference(NamedTuple):
    """One path of the repository that a task of a ``PLAN.md`` cites in its ``brief``, ``interface`` or ``done_when``.

    Attributes:
        path (str): The path, relative to the repository root, without a trailing slash.
        field (str): The field of the task that cites it: ``brief``, ``interface`` or ``done_when``.
        attributed_to (Optional[str]): The other ticket the text says built it (``T1.06's <path>``), or ``None``.
        folder_argument (bool): Whether a command names it as a folder (``--folder <path>``).
    """

    path: str
    field: str
    attributed_to: Optional[str]
    folder_argument: bool
