from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple


class ShellSegment(NamedTuple):
    """One simple command of a Bash command line, as the guards read it.

    Attributes:
        words (List[str]): The words of the command, quotes removed.
        in_session (bool): Whether it runs in the session's shell: a command on either side of a ``|`` or before a
            ``&`` runs in a subshell, so that its ``cd`` and its assignments do not reach the next command.
    """

    words: List[str]
    in_session: bool
