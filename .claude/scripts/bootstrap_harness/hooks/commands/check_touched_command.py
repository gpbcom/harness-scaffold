from __future__ import annotations

# Standard library imports
import json
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.checks.trees.stale_pytest_runs import StalePytestRuns
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.hooks.touched.builtin_checks import BuiltinChecks
from bootstrap_harness.hooks.touched.failure_classifier import FailureClassifier
from bootstrap_harness.hooks.touched.selection.check_planner import CheckPlanner
from bootstrap_harness.hooks.touched.selection.check_selectors import CheckSelectors
from bootstrap_harness.hooks.touched.touched_checks_runner import TouchedChecksRunner
from bootstrap_harness.hooks.touched.touched_scripts import TouchedScripts
from bootstrap_harness.hooks.touched.worker_changes import WorkerChanges
from bootstrap_harness.models.json_types import JsonTypes


class CheckTouchedCommand(HarnessCommand):
    """The SubagentStop hook ``check_touched.py [--dry-run]``: check a worker's own changes before it hands back.

    Attributes:
        DRY_RUN_OPTION (str): The option that prints the checks instead of running them.
        COUNTER_NAME (str): The file of the worker's git directory that counts how often it was sent back.
        DEFAULT_MAX_BLOCKS (int): How often a worker is sent back when the catalogue does not say.
        BLOCKED_CODE (int): The exit code that sends the worker back, with the failures on stderr.
        FIX_MESSAGE (str): The last line sent back to the worker.
        notes (List[str]): The notes for the person, in the order they arise, printed on stderr before the result.
        changes (WorkerChanges): Reads the worker's worktree.
        scripts (TouchedScripts): Loads the harness scripts the checks need.
        planner (CheckPlanner): Plans the checks.
        runner (TouchedChecksRunner): Runs them.
        pytest_runs (StalePytestRuns): Sweeps the folders killed pytest runs left in ``/tmp/pytest-of-<user>``.
        clean (CleanTrees): Sweeps the temporary folders of the worker worktrees that are gone.
        logger (Logger): Logger instance.

    Notes:
        Run, when a worker agent stops, the checks its own changes call for, and send what fails back to it (TKT-13).

        The checks come from ``.claude/hooks/layer-checks.json``. A rule picks the files it checks with a ``match``
        regex, a ``select`` selector (``python-tests``, ``test-roots``), or both. A
        rule with ``builtin`` is checked by the hook itself: ``ownership`` (a file another open ticket owns, TKT-16) and
        ``structure`` (a folder over the limit of AGENT.md once the open tickets are merged), for a ticket's worker
        only.

        The checks run in the worker's own worktree, never in a clean tree: ruff on the changed files, mypy as CI runs
        it for the engine and for the harness, the tests of the changed parts only (the ``tests/`` folder that
        mirrors a changed engine folder, the changed repository test folders, ``tests/convention`` for engine or
        harness code, never the whole ``tests/``). The verifier's ``checks.py`` stays the full
        gate (TKT-6). A change made only of documentation (Markdown, ``docs/``, a ``README``, ``.graphify/``) runs
        nothing at all. The commands hold one of the machine's heavy-work slots (``HS_HEAVY_SLOTS``, shared with
        ``checks.py``), each in a process group of its own (TKT-27). A change made only of tests (Markdown aside) runs
        no test: it loads them, and an import of code not written yet is expected (TKT-4, TKT-19). A missing tool is a
        note, never a failure. The ``PLAN.md`` of a done ticket (``done_tickets()``, TKT-23) is history: the plan
        check leaves it out (``unless_done``), and checks it still when done cannot be read.

        Usage: Claude Code runs it when a sub-agent stops, with the payload on stdin: ``python3
        .claude/hooks/check_touched.py [--dry-run]``. Outside a linked worktree it does nothing. It exits 0 when nothing
        blocks the worker, and 2, with the failures on stderr, to send it back, at most ``max_blocks`` times;
        ``--dry-run`` prints the checks it would run.

        - It runs in a worker's linked worktree only: elsewhere it does nothing and exits 0 (TKT-13).
        - **A failure goes back to the worker at most ``max_blocks`` times** (2 by default), then the verifier
          decides. A missing tool is a note, never a failure.
        - **Each stop sweeps the folders ended or killed pytest runs left in ``/tmp/pytest-of-<user>``**, the ones a
          worker types in its worktree included, never a live run's (``StalePytestRuns``, TKT-27, L-204);
          ``--dry-run`` sweeps nothing.
        - **Each stop of a worker sweeps, too, the temporary folders of the worker worktrees that are gone**, beside
          the main checkout of its own worktree (``CleanTrees.sweep_worker_temps``, TKT-27, L-205).
        - The notes are collected while the checks run and printed on stderr, in the order they arose, before the
          failures, as each part of the hook returns its results rather than printing them.
    """

    DRY_RUN_OPTION: ClassVar[str] = "--dry-run"
    COUNTER_NAME: ClassVar[str] = "erp-check-touched-blocks"
    DEFAULT_MAX_BLOCKS: ClassVar[int] = 2
    BLOCKED_CODE: ClassVar[int] = 2
    FIX_MESSAGE: ClassVar[str] = "Fix these failures within the files of your task, or report the task as blocked."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command, on the harness scripts and the catalogue of the repository.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        claude = self.REPOSITORY / ".claude"
        self.notes: List[str] = []
        self.changes = WorkerChanges()
        self.scripts = TouchedScripts(claude / "scripts", self.notes)
        self.planner = CheckPlanner(claude / "hooks" / "layer-checks.json", CheckSelectors(self.notes))
        builtins = BuiltinChecks(self.scripts, self.changes, self.notes)
        self.runner = TouchedChecksRunner(self.changes, self.planner, FailureClassifier(), builtins, self.notes)
        self.pytest_runs = StalePytestRuns()
        self.clean = CleanTrees()

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_counter(self, path: Path) -> int:
        """Return the number of times the worker was already sent back.

        Args:
            path (Path): The counter.

        Returns:
            int: The count, 0 when there is none.
        """
        try:
            return int(path.read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            return 0

    def _verdict(
        self, git_dir: Path, catalogue: JsonTypes.Object, failures: List[Tuple[str, str]]
    ) -> Tuple[int, List[str]]:
        """Return the exit code of the hook and what it prints last on stderr, and count the worker's blocks.

        Args:
            git_dir (Path): The worker's git directory.
            catalogue (JsonTypes.Object): The catalogue.
            failures (List[Tuple[str, str]]): The blocking failures.

        Returns:
            Tuple[int, List[str]]: The exit code and the messages.
        """
        counter = git_dir / self.COUNTER_NAME
        if not failures:
            counter.unlink(missing_ok=True)
            return 0, []
        blocks = self._read_counter(counter)
        if blocks >= int(catalogue.get("max_blocks", self.DEFAULT_MAX_BLOCKS)):  # type: ignore[call-overload]
            names = ", ".join(name for name, _ in failures)
            self.logger.info("Checks still failing after %d blocks: left to the verifier.", blocks)
            return 0, [f"note: checks still failing ({names}), the verifier will report them."]
        counter.write_text(str(blocks + 1), encoding="utf-8")
        self.logger.info("Sent the worker back on %d failing checks.", len(failures))
        return self.BLOCKED_CODE, [*(f"❌ {name}\n{tail}" for name, tail in failures), self.FIX_MESSAGE]

    def _payload(self) -> JsonTypes.Object:
        """Return the payload Claude Code sends on stdin, empty when it cannot be read.

        Returns:
            JsonTypes.Object: The payload.
        """
        try:
            payload = json.loads(sys.stdin.read() or "{}")
        except json.JSONDecodeError:
            self.logger.debug("The payload is no JSON: read as empty.")
            return {}
        return payload if isinstance(payload, dict) else {}

    def _check(self, argv: List[str], cwd: Path) -> Tuple[int, List[str]]:
        """Check the worker's changes, or print the checks with ``--dry-run``.

        Args:
            argv (List[str]): ``[--dry-run]``.
            cwd (Path): The folder the sub-agent stopped in.

        Returns:
            Tuple[int, List[str]]: The exit code and the messages printed last on stderr.
        """
        dry_run = self.DRY_RUN_OPTION in argv
        info = self.changes.worktree_info(cwd) if cwd.is_dir() else None
        if info is None:
            self.logger.debug("Not in a linked worktree: nothing to check.")
            return 0, []
        top, git_dir = info
        catalogue = self.planner.catalogue(top)
        rules = list(catalogue["rules"])  # type: ignore[call-overload]
        own = self.changes.changed_files(top, git_dir)
        if self.planner.only_documentation(own):
            self.logger.debug("Only documentation changed: nothing to check.")
            return self._verdict(git_dir, catalogue, [])
        checks = self.scripts.load_checks() if own else None
        if dry_run:
            for name, command, env, _ in self.planner.plan_commands(top, rules, own, checks):
                prefix = "".join(f"{key}={value} " for key, value in sorted(env.items()))
                print(f"{name}: {prefix}{' '.join(command)}")
            return 0, []
        failures = self.runner.run_checks(top, git_dir, rules, own, checks) if own else []
        return self._verdict(git_dir, catalogue, failures)

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Check the worker's changes and send what fails back to it.

        Args:
            argv (List[str]): ``[--dry-run]``.

        Returns:
            int: 0 when nothing blocks the worker, 2 to send it back.
        """
        cwd = Path(str(self._payload().get("cwd") or Path.cwd()))
        worktree = self.clean.workers.worktree_of(cwd.absolute())
        if self.DRY_RUN_OPTION not in argv:
            self.pytest_runs.sweep()
            if worktree is not None:
                self.clean.sweep_worker_temps(worktree.parents[2])
        try:
            code, messages = self._check(argv, cwd)
        finally:
            for note in self.notes:
                print(note, file=sys.stderr)
        for message in messages:
            print(message, file=sys.stderr)
        self.logger.debug("The touched checks end with code %d and %d messages.", code, len(messages))
        return code
