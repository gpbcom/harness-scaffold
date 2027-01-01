from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple, Tuple


class ShellSegment(NamedTuple):
    """One simple command of a Bash command line, as the guards read it.

    Attributes:
        words (List[str]): The words of the command, quotes removed.
        in_session (bool): Whether it runs in the session's shell: a command on either side of a ``|`` or before a
            ``&`` runs in a subshell, so that its ``cd`` and its assignments do not reach the next command.
        scope (Tuple[int, ...]): The subshells ``( ... )`` it sits in, outermost first, each by its number in the
            command line: ``()`` in the session's shell. ``in_session`` is then whether it runs in that subshell's own
            shell, so that its ``cd`` reaches the next commands of the same subshell and no command after it.
        piped_in (bool): Whether a ``|`` or ``|&`` feeds its standard input: it is on the right side of a pipe.
    """

    words: List[str]
    in_session: bool
    scope: Tuple[int, ...] = ()
    piped_in: bool = False
