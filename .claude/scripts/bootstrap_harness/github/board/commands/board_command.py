from __future__ import annotations

# Standard library imports
import argparse
from logging import Logger
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.github.board.board import Board
from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.github.board.board_view import BoardView
from bootstrap_harness.reports.gantt.models.exceptions import SERoadmapError


class BoardCommand(HarnessCommand):
    """The command ``board.py bootstrap|move|sync|refresh|show``: the roadmap mirrored on GitHub (TKT-17).

    Attributes:
        DESCRIPTION (str): What the command's help says it does.
        logger (Logger): Logger instance.

    Notes:
        Mirror the roadmap on GitHub: issues, sub-issues, "blocked by" links and the Kanban project (TKT-15).

        Usage, from the repository root:
            python3 .claude/scripts/github/board.py bootstrap [--dry-run]
            python3 .claude/scripts/github/board.py move --ticket T0.09 --status running
            python3 .claude/scripts/github/board.py sync
            python3 .claude/scripts/github/board.py refresh [--dry-run]
            python3 .claude/scripts/github/board.py show [--all]

        ``bootstrap`` creates, once and in this order, what does not exist yet: the labels, one milestone per phase, the
        project named in ``.claude/harness.json`` (``project_title``, "SimpleERP roadmap") with its Status columns and
        views, one issue per phase, epic and ticket, the sub-issue tree (phase > epic > ticket), a "blocked by" link per
        prerequisite of ``docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json``, every issue on the project with
        its status, and the merged tickets closed. The repository is the ``repo`` of ``.claude/harness.json``. Every
        step is recorded in ``.claude/github.json`` as soon as it is done, so a stop (GitHub throttles content creation)
        is resumed by running it again. ``move`` sets one ticket's column, and a move to Done also moves to Ready each
        ticket it unblocked. ``sync`` recomputes Ready, the parents' columns and the closed issues from the tickets
        merged on ``develop``, repairs any missed or hand-moved card and empties the pending moves. ``refresh`` brings
        GitHub in line after the roadmap or the specifications changed (new issues and links created, changed titles,
        bodies, roadmap labels and milestone dates updated), and ``show`` prints the board from the local cache
        ``.git/erp/board.json``.

        Columns: 📥 Backlog (prerequisites open), ✅ Ready (every prerequisite merged), 📝 Planned (PLAN.md awaits
        approval), 🔄 Running (``/ticket-run``), 👀 In review (pull request open), 🏁 Done (merged into ``develop``).

        The phases are the pages ``docs/specs/00-vision/roadmap/phases/NN-pK-<slug>.md``, however many there are. Every
        command but ``show`` stops with a clear message while the roadmap has no phase page or no ticket graph yet.
        ``HS_REPOSITORY`` names another repository to read the roadmap and the tickets from (the tests use it).

        **A roadmap that cannot be read stops the command with its message** (a missing phase page, a graph that
        differs from the pages): it is printed on stderr and the exit code is 1, as the command always did.
    """

    DESCRIPTION: ClassVar[str] = (
        'Mirror the roadmap on GitHub: issues, sub-issues, "blocked by" links and the Kanban project (TKT-15).'
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self, config: BoardConfig) -> argparse.ArgumentParser:
        """Build the parser of the five sub-commands.

        Args:
            config (BoardConfig): Where the board lives, which names the columns.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        parser = argparse.ArgumentParser(description=self.DESCRIPTION)
        sub = parser.add_subparsers(dest="command", required=True)
        boot = sub.add_parser("bootstrap")
        boot.add_argument("--dry-run", action="store_true")
        move = sub.add_parser("move")
        move.add_argument("--ticket", required=True)
        move.add_argument("--status", required=True, choices=[s[0] for s in config.STATUSES])
        sub.add_parser("sync")
        fresh = sub.add_parser("refresh")
        fresh.add_argument("--dry-run", action="store_true")
        view = sub.add_parser("show")
        view.add_argument("--all", action="store_true")
        self.logger.debug("Built the parser of the five sub-commands.")
        return parser

    def _run(self, argv: List[str]) -> int:
        """Parse the command line and run its sub-command.

        Args:
            argv (List[str]): The arguments, without the program name.

        Returns:
            int: The exit code, 0.
        """
        config = BoardConfig()
        args = self._parser(config).parse_args(argv)
        self.logger.debug("Running the sub-command %s.", args.command)
        if args.command == "show":
            BoardView(config).show(args.all)
            return 0
        board = Board(dry_run=getattr(args, "dry_run", False), config=config)
        if args.command == "bootstrap":
            board.bootstrap()
        elif args.command == "refresh":
            board.refresh()
        elif args.command == "move":
            board.move(args.ticket, args.status)
        else:
            board.place()
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run the sub-command, and stop with the message of a roadmap that cannot be read.

        Args:
            argv (List[str]): The arguments of the command line, without the program name.

        Returns:
            int: The exit code, 0.

        Raises:
            SystemExit: With the message of a roadmap that cannot be read.
        """
        try:
            return self._run(argv)
        except SERoadmapError as error:
            self.logger.error("The roadmap cannot be read: %s", error)
            raise SystemExit(str(error)) from error
