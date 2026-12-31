from __future__ import annotations

# Standard library imports
import re
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.plans.plan_checker import PlanChecker


class CheckPlanCommand(HarnessCommand):
    """The command ``check_plan.py <ID> [--root <repo root>] [--min-parallel N]``: check one ``PLAN.md`` (TKT-3).

    Attributes:
        ID_PATTERN (re.Pattern[str]): A ticket ID, such as ``T1.07``.
        ROOT_OPTION (str): The option that names another repository root.
        MIN_PARALLEL_OPTION (str): The option that sets how many tasks the widest wave must hold.
        WARNINGS_OPTION (str): The option that prints only the importers outside the areas, and exits 0.
        WAITS_OPTION (str): The option that checks only the stale waits of the briefs.
        TASK_OPTION (str): The option that names one task for ``--waits``, repeated.
        USAGE (str): What the command prints to stderr when its arguments are wrong.
        root (Path): The root of the repository read when ``--root`` is not given.
        logger (Logger): Logger instance.

    Notes:
        Check one ``PLAN.md``: its status line, its json block and the task graph it holds (TKT-3, TKT-4, TKT-21).

        Every task with its fields, its dependencies without a cycle, its wave after those of its dependencies, a file
        owned by one task per wave, the tests first, the interfaces pinned (LV-P0-03), and the Playwright task of a
        front-end ticket.

        Usage, from the repository root: ``python3 .claude/skills/ticket/scripts/check_plan.py <ID> [--root <repo root>]
        [--min-parallel N] [--warnings | --waits [--task <id>]...]``
        prints nothing and exits 0 for a valid plan, prints each problem and exits 1 otherwise, and
        exits 2 on wrong arguments. The work is ``CheckPlanCommand`` of ``bootstrap_harness.plans``.

        The command prints nothing and exits 0 for a valid plan, prints one problem per line, each prefixed with
        the path of the plan, and exits 1 otherwise, and prints its usage to stderr and exits 2 when its arguments
        are wrong.

        ``--waits`` runs only the check of the briefs that wait for a ticket already done, of the tasks ``--task``
        names (``ticket-run.js`` runs it before each wave). ``--warnings`` prints the files outside the ticket's areas
        that import a changed name and have no owner, and always exits 0: they refuse nothing.
    """

    ID_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^T\d{1,2}\.\d{2}$")
    ROOT_OPTION: ClassVar[str] = "--root"
    MIN_PARALLEL_OPTION: ClassVar[str] = "--min-parallel"
    WARNINGS_OPTION: ClassVar[str] = "--warnings"
    WAITS_OPTION: ClassVar[str] = "--waits"
    TASK_OPTION: ClassVar[str] = "--task"
    USAGE: ClassVar[str] = (
        "usage: check_plan.py <ID> [--root <repo root>] [--min-parallel N] [--warnings | --waits [--task <id>]...]"
    )

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            root (Optional[Path]): The default root of the repository. Defaults to the one that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.root = root if root else self.REPOSITORY

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Check the plan of the ticket the arguments name and print its problems.

        Args:
            argv (List[str]): ``<ID> [--root <repo root>] [--min-parallel N] [--warnings | --waits [--task <id>]...]``.

        Returns:
            int: 0 for a valid plan, 1 when it has problems, 2 when the arguments are wrong.

        Raises:
            ValueError: Raised on an unknown argument, caught in the method and turned into exit code 2.
        """
        args = list(argv)
        root = self.root
        min_parallel = 1
        ticket_id: Optional[str] = None
        mode = ""
        only: Set[str] = set()
        try:
            while args:
                arg = args.pop(0)
                if arg == self.ROOT_OPTION:
                    root = Path(args.pop(0))
                elif arg in (self.WARNINGS_OPTION, self.WAITS_OPTION):
                    mode = arg
                elif arg == self.TASK_OPTION:
                    only.add(args.pop(0))
                elif arg == self.MIN_PARALLEL_OPTION:
                    min_parallel = int(args.pop(0))
                elif ticket_id is None and not arg.startswith("--"):
                    ticket_id = arg
                else:
                    self.logger.error("Unknown argument of check_plan.py.")
                    raise ValueError(arg)
        except (IndexError, ValueError) as error:
            self.logger.info("Refused the arguments of check_plan.py: %s.", type(error).__name__)
            print(self.USAGE, file=sys.stderr)
            return 2
        if ticket_id is None or not self.ID_PATTERN.match(ticket_id):
            self.logger.info("Refused the ticket ID of check_plan.py: %r.", ticket_id)
            print(f"{self.USAGE}\nbad ticket id: {ticket_id!r}.", file=sys.stderr)
            return 2
        relative = f"docs/tickets/{ticket_id}/PLAN.md"
        checker = PlanChecker()
        if mode == self.WARNINGS_OPTION:
            for warning in checker.importer_warnings(root / relative):
                print(f"{relative}: {warning}")
            return 0
        if mode == self.WAITS_OPTION:
            problems = checker.stale_waits(root / relative, only)
        else:
            problems = checker.check_plan(root / relative, min_parallel)
        for problem in problems:
            print(f"{relative}: {problem}")
        return 1 if problems else 0
