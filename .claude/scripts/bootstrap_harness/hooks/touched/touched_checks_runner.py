from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_tools import CheckTools
from bootstrap_harness.checks.load.group_runs import GroupRuns
from bootstrap_harness.checks.load.heavy_slots import HeavySlots
from bootstrap_harness.checks.models.exceptions import SESlotWaitError
from bootstrap_harness.hooks.touched.builtin_checks import BuiltinChecks
from bootstrap_harness.hooks.touched.failure_classifier import FailureClassifier
from bootstrap_harness.hooks.touched.models.failure_owners import FailureOwners
from bootstrap_harness.hooks.touched.selection.check_planner import CheckPlanner
from bootstrap_harness.hooks.touched.slot.give_up_record import SlotGiveUpRecord
from bootstrap_harness.hooks.touched.worker_changes import WorkerChanges
from bootstrap_harness.models.json_types import JsonTypes


class TouchedChecksRunner:
    """The run of every check a worker's own files call for, in its own worktree, when the worker stops (TKT-13).

    Attributes:
        TIMEOUT_S (int): How long one check may run.
        WAIT_LIMIT_S (int): How long the hook waits for a heavy-work slot before it leaves its checks to the verifier.
        TAIL_LINES (int): How many lines of a failed check's output are sent back.
        NOT_FOUND_CODE (int): The exit code given when a check's program is not installed.
        TIMED_OUT_CODE (int): The exit code given when a check runs too long.
        PYTEST_EXIT_NO_TESTS (int): pytest's exit code when it collects no test.
        changes (WorkerChanges): Reads the worker's worktree.
        planner (CheckPlanner): Plans the checks.
        classifier (FailureClassifier): Judges a failed check.
        builtins (BuiltinChecks): The checks the hook makes itself.
        notes (List[str]): The notes for the person, in the order they arise: the hook prints them on stderr.
        slots (HeavySlots): The machine-wide queue of the heavy work, shared with ``checks.py``.
        groups (GroupRuns): Runs each check in its own process group, and kills the whole group.
        give_ups (SlotGiveUpRecord): Records a hook that gave up on a slot (TKT-30).
        logger (Logger): Logger instance.

    Notes:
        - **The checks run in the worker's own worktree, never in a clean tree** (2026-12-01): a clean tree is a
          checkout of about 94,000 files with a new ``.venv``, and up to 8 workers made one each at every stop while
          the verifiers made theirs, which took the load to 100 to 150 on 22 cores and filled memory and swap. The
          worktree keeps its ``.venv`` and ``node_modules`` from one stop to the next. What a clean tree caught here,
          a file the worktree built but git ignores (T0.15's ``dist/tokens.css``), the verifier's ``checks.py``
          still catches in its own clean tree, the full gate (TKT-6).
        - **The commands hold a heavy-work slot** (``HeavySlots``, ``HS_HEAVY_SLOTS``, TKT-16) for the whole run,
          taken only once a command is planned. A hook that has none after ``WAIT_LIMIT_S`` leaves its checks to the
          verifier with a note, before Claude Code's own timeout of the hook (1,800 s) ends it, and records it
          (``SlotGiveUpRecord``): an event of its ticket, or a line of the collector's record.
        - Each check runs in a process group of its own, killed whole on its timeout or when the hook is stopped
          (``GroupRuns``, TKT-27).
    """

    TIMEOUT_S: ClassVar[int] = 600
    TAIL_LINES: ClassVar[int] = 20
    NOT_FOUND_CODE: ClassVar[int] = 127
    TIMED_OUT_CODE: ClassVar[int] = 124
    PYTEST_EXIT_NO_TESTS: ClassVar[int] = 5
    WAIT_LIMIT_S: ClassVar[int] = 1200

    def __init__(
        self,
        changes: WorkerChanges,
        planner: CheckPlanner,
        classifier: FailureClassifier,
        builtins: BuiltinChecks,
        notes: List[str],
        slots: Optional[HeavySlots] = None,
        groups: Optional[GroupRuns] = None,
        logger: Optional[Logger] = None,
        give_ups: Optional[SlotGiveUpRecord] = None,
    ) -> None:
        """Create the runner.

        Args:
            changes (WorkerChanges): Reads the worker's worktree.
            planner (CheckPlanner): Plans the checks.
            classifier (FailureClassifier): Judges a failed check.
            builtins (BuiltinChecks): The checks the hook makes itself.
            notes (List[str]): The notes for the person, shared with the other parts of the hook.
            slots (Optional[HeavySlots]): The queue of the heavy work. Defaults to the repository's.
            groups (Optional[GroupRuns]): Runs the checks in their own process groups. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
            give_ups (Optional[SlotGiveUpRecord]): Records a give-up on a slot. Defaults to a new one.
        """
        self.changes = changes
        self.planner = planner
        self.classifier = classifier
        self.builtins = builtins
        self.notes = notes
        self.slots = slots if slots else HeavySlots()
        self.groups = groups if groups else GroupRuns()
        self.give_ups = give_ups if give_ups else SlotGiveUpRecord()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _run_command(self, root: Path, argv: List[str], env: Dict[str, str]) -> Tuple[int, str]:
        """Run one check from the worktree, in a process group of its own.

        Args:
            root (Path): The worktree.
            argv (List[str]): The command line.
            env (Dict[str, str]): The variables it adds to the environment.

        Returns:
            Tuple[int, str]: Its exit code and its output.
        """
        try:
            code, output = self.groups.run_group(argv, root, env, self.TIMEOUT_S)
        except FileNotFoundError:
            self.logger.warning("The command %s was not found.", argv[0])
            return self.NOT_FOUND_CODE, f"command not found: {argv[0]}"
        if code is None:
            self.logger.warning("The command %s timed out after %s s.", argv[0], self.TIMEOUT_S)
            return self.TIMED_OUT_CODE, f"timed out after {self.TIMEOUT_S} s"
        self.logger.debug("The command %s ended with exit code %d.", argv[0], code)
        return code, output

    def _owners(self, top: Path, git_dir: Path, ticket: str, own: List[str]) -> FailureOwners:
        """Return who holds the files a failed check may name: the worker, the other tasks, the other open tickets.

        Args:
            top (Path): The worker's worktree.
            git_dir (Path): Its git directory.
            ticket (str): The worker's ticket, or an empty string.
            own (List[str]): The worker's own files.

        Returns:
            FailureOwners: The holders of the files.
        """
        open_tickets = self.builtins.open_ticket_owners(top, ticket) or {}
        owners = FailureOwners(
            own=set(own),
            other_tests=self.changes.other_task_tests(top, git_dir, own),
            other_files=self.changes.other_task_files(top, git_dir, own),
            open_tickets=open_tickets,
        )
        self.logger.debug(
            "The other tasks hold %d files, the other open tickets %d.", len(owners.other_files), len(open_tickets)
        )
        return owners

    def _run_planned(
        self,
        top: Path,
        rules: List[JsonTypes.Object],
        own: List[str],
        checks: Optional[CheckTools],
        owners: FailureOwners,
    ) -> List[Tuple[str, str]]:
        """Run the planned checks in the worktree and return the blocking failures.

        Args:
            top (Path): The worker's worktree.
            rules (List[JsonTypes.Object]): The rules of the catalogue.
            own (List[str]): The worker's own files.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.
            owners (FailureOwners): Who holds the files a failure may name.

        Returns:
            List[Tuple[str, str]]: The blocking failures, each with the name of its check and the tail of its output.
        """
        failures: List[Tuple[str, str]] = []
        tests_only = self.planner.only_tests(own)
        for name, argv, env, kind in self.planner.plan_commands(top, rules, own, checks):
            code, output = self._run_command(top, argv, env)
            if code == 0 or (kind == "pytest-collect" and code == self.PYTEST_EXIT_NO_TESTS):
                continue
            if self.classifier.missing_tool(code, output, top, checks):
                self.notes.append(f"note: {name} skipped, a tool or a third-party module is missing.")
                continue
            blocking, note = self.classifier.classify(kind, output, top, tests_only, owners, checks)
            if not blocking:
                self.notes.append(f"note: {name}: {note}")
                continue
            self.logger.info("The check %s failed with exit code %d.", name, code)
            failures.append((name, "\n".join(output.splitlines()[-self.TAIL_LINES :])))
        return failures

    def _builtin_names(self, rules: List[JsonTypes.Object]) -> Dict[str, str]:
        """Return the built-in rules the catalogue lists, by kind, with their names.

        Args:
            rules (List[JsonTypes.Object]): The rules of the catalogue.

        Returns:
            Dict[str, str]: For each built-in kind, the name of its rule.
        """
        return {str(rule["builtin"]): str(rule.get("name", rule["builtin"])) for rule in rules if rule.get("builtin")}

    ############################
    # Publicly Exposed Methods #
    ############################

    def run_checks(
        self,
        top: Path,
        git_dir: Path,
        rules: List[JsonTypes.Object],
        own: List[str],
        checks: Optional[CheckTools],
    ) -> List[Tuple[str, str]]:
        """Run every check the worker's own files call for.

        Args:
            top (Path): The worker's worktree.
            git_dir (Path): Its git directory.
            rules (List[JsonTypes.Object]): The rules of the catalogue.
            own (List[str]): The worker's own files.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            List[Tuple[str, str]]: The blocking failures, each with the name of its check and the tail of its output.
        """
        ticket = self.changes.worker_ticket(git_dir)
        failures: List[Tuple[str, str]] = []
        builtins = self._builtin_names(rules) if ticket else {}
        for kind, problems in (
            ("ownership", self.builtins.ownership_problems(top, ticket, own) if "ownership" in builtins else []),
            (
                "structure",
                self.builtins.structure_problems(top, ticket, own, checks) if "structure" in builtins else [],
            ),
            ("interface", self.builtins.interface_problems(top, ticket, own) if "interface" in builtins else []),
        ):
            if problems:
                failures.append((builtins[kind], "\n".join(sorted({text for _, text in problems}))))
        if not self.planner.plan_commands(top, rules, own, checks):
            return failures
        owners = self._owners(top, git_dir, ticket, own)
        holder = f"hook {ticket or 'worker'} {top.name}"
        try:
            with self.slots.held(top, holder, wait_limit_s=self.WAIT_LIMIT_S):
                failures.extend(self._run_planned(top, rules, own, checks, owners))
        except SESlotWaitError as error:
            self.logger.warning("%s had no heavy-work slot: its checks are left to the verifier.", holder)
            self.give_ups.record(top, ticket, self.WAIT_LIMIT_S)
            self.notes.append(
                f"note: no heavy-work slot freed itself within {self.WAIT_LIMIT_S} s (held by {error.holders}), "
                "so the checks were not run here: the verifier runs them."
            )
        return failures
