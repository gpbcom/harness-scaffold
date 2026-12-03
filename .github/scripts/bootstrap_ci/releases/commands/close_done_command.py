from __future__ import annotations

# Standard library imports
import argparse
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_ci.commands.ci_command import CiCommand
from bootstrap_ci.releases.done_closer import DoneCloser


class CloseDoneCommand(CiCommand):
    """The command ``close_done.py``: close what a merged pull request finished (TKT-15, TKT-17).

    Attributes:
        DESCRIPTION (str): The description ``--help`` prints.
        logger (Logger): Logger instance.

    Notes:
        Close what a merged pull request finished: its issues, their parents and their milestones (TKT-15, TKT-17).

        Usage:
            python3 .github/scripts/releases/close_done.py --repo <owner/name> --pr <number>
            python3 .github/scripts/releases/close_done.py --repo <owner/name> --issue <number> [--issue <number> ...]

        GitHub closes the issues a pull request names (``Closes #12``) only when a person merges it: a merge made by the
        ``automerge`` workflow with ``GITHUB_TOKEN`` leaves them open, and GitHub never closes a parent issue or a
        milestone by itself. With ``--pr``, the pull request must be merged; its issues are the ones GitHub links to it
        and the ones its body names with a closing keyword. With ``--issue``, the given issues are the starting point (a
        repair).

        Each of those issues is closed as completed. Then, going up, every parent issue (an epic, then its phase) whose
        sub-issues are all closed is closed too, and every milestone of those issues that holds no open issue any more
        is closed. It changes nothing on a pull request that is not merged, and running it again does nothing twice.

        With ``--pr`` the pull request must be merged. With ``--issue`` the given issues are the starting point, as a
        repair. Running it again closes nothing twice.
    """

    DESCRIPTION: ClassVar[str] = (
        "Close what a merged pull request finished: its issues, their parents and their milestones (TKT-15, TKT-17)."
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Close what the pull request or the given issues finished.

        Args:
            argv (List[str]): ``--repo <owner/name>`` and ``--pr <number>`` or ``--issue <number>`` (repeatable).

        Returns:
            int: 0 once everything is closed, or when the pull request is not merged.
        """
        self.logger.debug("Closing the done issues from %d arguments.", len(argv))
        parser = argparse.ArgumentParser(description=self.DESCRIPTION)
        parser.add_argument("--repo", required=True)
        target = parser.add_mutually_exclusive_group(required=True)
        target.add_argument("--pr", type=int)
        target.add_argument("--issue", type=int, action="append")
        args = parser.parse_args(argv)
        closer = DoneCloser(args.repo, print)
        numbers = closer.issues_of(args.pr) if args.pr is not None else list(args.issue)
        closer.close_done(numbers)
        self.logger.info("Closed %d issues and %d milestones.", len(closer.closed), len(closer.milestones_closed))
        print(f"Closed {len(closer.closed)} issues and {len(closer.milestones_closed)} milestones.")
        return 0
