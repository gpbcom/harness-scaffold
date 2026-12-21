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
        linked (bool): Whether it is the target of a Markdown link (``[UC-F4-10](docs/specs/...)``): a page the text
            cites, never the data of a fixture.
        listed (bool): Whether it is one of several quoted strings of a collection in code
            (``("docs/specs", "docs/specifications")``): a candidate the product looks for in a project it reads.
        included (bool): Whether the text writes it after an ``@`` (``@docs/rules.md``, ``@./docs/rules.md``): the
            target of an include line of an instruction file, which the product parses.
    """

    path: str
    field: str
    attributed_to: Optional[str]
    folder_argument: bool
    linked: bool = False
    listed: bool = False
    included: bool = False
