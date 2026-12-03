from __future__ import annotations

# Standard library imports
import json
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.github.publishing.branch_publisher import BranchPublisher
from bootstrap_harness.github.publishing.models.exceptions import SEPublishingError


class PublishCommand(HarnessCommand):
    """The command ``publish.py --title <title> --body-file <file>``: push the current branch and open its pull request.

    Attributes:
        USAGE (str): What the command prints to stderr when an option is missing.
        publisher (BranchPublisher): Pushes the branch and opens its pull request.
        logger (Logger): Logger instance.

    Notes:
        Push the current branch and open or update its pull request, always labelled automerge (TKT-28).

        Usage, from the branch's own checkout or worktree:
            python3 .claude/scripts/github/publish.py --title "<title>" --body-file <file>

        Every branch of the person's work that is not a ticket's (``feature/harness-*``, other ``feature/``,
        ``bugfix/``, ``hotfix/``) goes to GitHub the same way: pushed, its pull request opened to ``develop``
        (``master`` for a hotfix) with the ``automerge`` label, so that ``automerge.yml`` merges it once every check
        passes. Nobody asks before the push and nobody merges by hand, except a pull request that changes
        ``.github/workflows/``, which ``automerge.yml`` leaves to the person (``needs-person``). An open pull request of
        the branch is updated: it gets the label if it lacks it. ``develop``, ``master`` and ``main`` are refused, and
        so is ``feature/tickets``: the tickets' commits are published by ``ticket_tree.py finish`` only (TKT-5). Prints
        ``{"pushed", "branch", "base", "pull_request"}`` as JSON. The exit code is 0 when published, 1 when refused and
        2 when an option is missing.
    """

    USAGE: ClassVar[
        str
    ] = """Push the current branch and open or update its pull request, always labelled automerge (TKT-28).

Usage, from the branch's own checkout or worktree:
    python3 .claude/scripts/github/publish.py --title "<title>" --body-file <file>

Every branch of the person's work that is not a ticket's (``feature/harness-*``, other ``feature/``, ``bugfix/``,
``hotfix/``) goes to GitHub the same way: pushed, its pull request opened to ``develop`` (``master`` for a hotfix)
with the ``automerge`` label, so that ``automerge.yml`` merges it once every check passes. Nobody asks before the push
and nobody merges by hand, except a pull request that changes ``.github/workflows/``, which ``automerge.yml`` leaves
to the person (``needs-person``). An open pull request of the branch is updated: it gets the label if it lacks it.
``develop``, ``master`` and ``main`` are refused, and so is ``feature/tickets``: the tickets' commits are published by
``ticket_tree.py finish`` only (TKT-5). Prints ``{"pushed", "branch", "base", "pull_request"}`` as JSON.
"""  # noqa: E501

    def __init__(self, publisher: Optional[BranchPublisher] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            publisher (Optional[BranchPublisher]): Pushes the branch. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.publisher = publisher if publisher else BranchPublisher()

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Read ``--title`` and ``--body-file``, publish the current branch and print the result as JSON.

        Args:
            argv (List[str]): The arguments of the command line, without the program name.

        Returns:
            int: 0 when published, 1 when refused, 2 when an option is missing.
        """
        if "--title" not in argv or "--body-file" not in argv:
            self.logger.info("An option is missing: printing the usage.")
            print(self.USAGE, file=sys.stderr)
            return 2
        title = argv[argv.index("--title") + 1]
        body = Path(argv[argv.index("--body-file") + 1]).read_text(encoding="utf-8")
        try:
            result = self.publisher.publish(Path.cwd(), title, body)
        except SEPublishingError as error:
            self.logger.info("The branch is not published.")
            print(f"Not published: {error}", file=sys.stderr)
            return 1
        print(json.dumps(result))
        return 0
