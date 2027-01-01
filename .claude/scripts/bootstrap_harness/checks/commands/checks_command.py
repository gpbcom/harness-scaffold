from __future__ import annotations

# Standard library imports
import json
import sys
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.kinds.guard_checks import GuardChecks
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.load.heavy_slots import HeavySlots
from bootstrap_harness.checks.models.check_base import CheckBase
from bootstrap_harness.checks.models.exceptions import SEDevelopConflictError, SESlotWaitError, SEVerdictFileError
from bootstrap_harness.checks.selection.full_baseline import FullBaseline
from bootstrap_harness.checks.selection.open_failures import OpenFailures
from bootstrap_harness.checks.selection.suite_mode import SuiteMode
from bootstrap_harness.checks.selection.suite_selector import SuiteSelector
from bootstrap_harness.checks.ticket_verifier import TicketVerifier
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.checks.trees.develop_base import DevelopBase
from bootstrap_harness.checks.trees.plan_view import PlanView
from bootstrap_harness.checks.verdicts.verdict_file import VerdictFile
from bootstrap_harness.checks.verdicts.verdict_key import VerdictKey
from bootstrap_harness.checks.verdicts.verdict_store import VerdictStore
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.models.json_types import JsonTypes


class ChecksCommand(HarnessCommand):
    """The command ``checks.py --ticket <ID> [--base develop] [--no-reuse] [--push] [--select] [--render-plan]``.

    Attributes:
        USAGE (str): What the command prints to stderr when its arguments are wrong.
        TICKET_OPTION (str): The option that names the ticket.
        BASE_OPTION (str): The option that names the base branch.
        NO_REUSE_OPTION (str): The option that runs every check whatever was recorded.
        PUSH_OPTION (str): The option of the push run, which reuses the verdict of an unchanged own tree.
        PAGE_OPTION (str): The option that prints one page of the verdict file and runs no check.
        PAGE_SIZE_OPTION (str): The option that sets the size of a page, in characters.
        RENDER_PLAN_OPTION (str): The option that draws the view of ``PLAN.md`` in the tree of the checks.
        SELECT_OPTION (str): The option that runs only the tests the files changed since the last full run reach.
        GUARD_OPTION (str): The option that names a guard test to run again in the tree of the checks, and no check.
        FULL_REASON (str): Why a run without ``SELECT_OPTION`` runs the whole suite.
        DEFAULT_BASE (str): The base branch when none is given.
        runner (CheckCommands): Runs the commands of the checks.
        repository (CheckRepository): Reads the repository and the ticket's own files.
        trees (CleanTrees): Makes and removes the clean tree.
        develop (DevelopBase): Fetches the ``origin/develop`` the ticket's changes are checked onto.
        keys (VerdictKey): The key of what the code checks judge.
        store (VerdictStore): Records and reuses the verdict that passed.
        verifier (TicketVerifier): Runs the checks.
        derived (DerivedFiles): Writes again, in the clean tree, the files that belong to no ticket.
        slots (HeavySlots): The machine-wide queue the code checks wait in, at most ``HS_HEAVY_SLOTS`` at once.
        verdict_file (VerdictFile): The verdict file of a ticket, cleared by a run and read by ``--page``.
        plan_view (PlanView): Draws the view of ``PLAN.md`` in the tree its check runs in.
        guard_checks (GuardChecks): Runs the guard tests of ``GUARD_OPTION`` in the tree of the checks.
        selector (SuiteSelector): Chooses the tests of a selected round.
        baseline (FullBaseline): The last full run of the ticket, that a selected round follows.
        open_failures (OpenFailures): Reads the files a verdict's failed code checks name.
        logger (Logger): Logger instance.

    Notes:
        - Run every applicable check of a ticket deterministically, save the evidence, and print the verdict as JSON.
        - Usage, from the repository root, on the ticket branch:
            python3 .claude/scripts/tickets/checks.py --ticket T0.01 [--base develop] [--no-reuse]
        - Which checks apply is decided here, never by a model (TKT-6): a check whose target does not exist yet (no
          Python source for mypy) is reported under
          ``not_applicable`` with its reason. Only project code is checked with the AGENT.md tools (``src/``,
          ``tests/``, ``.claude/``, ``.github/``), as CI runs them; the
          ticket's documents are covered by ``ticket_refs.py check`` (TICKET.md, PLAN.md and PROGRESS.md refer to the
          specification, TKT-2), which always runs, and ``plan.py check`` (the readable view of PLAN.md is up to
          date). Each check's output is saved to ``docs/tickets/<ID>/tests-evidences/<check>.txt``. The last line
          printed is the JSON verdict: ``{"passed": bool, "failures": [{"check", "file", "detail", "environment"}],
          "not_applicable": [...], "passed_checks": [...]}``. A failure with ``environment: true`` comes from a
          missing tool or module, not from the code. A wrong ticket prints the usage on stderr and exits 2.
        - Several tickets share the main checkout (TKT-16), and the AGENT.md tools read a whole workspace, so another
          ticket's half-built work would fail this one. When the ticket has recorded its own files, every check runs in
          a clean temporary worktree of ``HEAD`` holding only the ticket's own changes (TKT-6), made beside the main
          checkout and removed afterwards, whatever happens (TKT-27); the evidence is still written to the ticket's
          folder.
        - The checks judge the ticket as CI will (TKT-6): once ``origin/develop``, fetched, holds commits the shared
          branch lacks (a rule merged while the tickets run), the clean tree is ``HEAD`` with the ticket's own changes
          merged onto it (``onto develop``). A change that does not merge fails on each file that conflicts, and no
          code check runs on the old base: each failure names the file's 3-way merge, written to
          ``tests-evidences/onto-develop/``, and quotes its conflicting hunks for the file's owner. Without a
          remote, the checks run on ``HEAD`` and ``onto develop`` is not applicable, with its reason (TKT-24).
        - A verdict that passed is recorded with the key of what it checked; a later run with the same key reuses it
          instead of running the code checks again (``"reused"`` in the verdict, TKT-18), and the ticket's documents
          are always checked again. ``--no-reuse`` runs every check whatever was recorded.
        - **The push run** (``--push``) reuses the code checks of the last verdict that passed whenever the ticket's
          own files and the code of the checks are those that passed, even if ``origin/develop`` or the other open
          tickets moved: it runs only the merge onto ``develop``, the documents and ``tests/convention`` (mode
          ``push``), and CI runs the whole suite on the merge. Any change to either runs every check (mode ``full``).
        - **The code checks queue for a heavy-work slot** (``HeavySlots``, TKT-16): from the clean tree to its
          removal, a run holds one of the ``HS_HEAVY_SLOTS`` slots (2 by default) of
          ``<git common dir>/erp/locks/heavy/``, and a third run waits, saying for whom. A reused verdict holds
          none. On 2026-12-01 one or two tickets' checks, with their workers' hooks, took the load to 100 to 150 on
          22 cores and filled memory and swap.
        - **The derived files are written again in the clean tree before the checks** (TKT-16, D576):
          ``backend/models/importers.yaml`` belongs to no ticket, and ``finish`` commits it written from the ticket's
          own files, so the checks judge it as it will be committed. No README graph is drawn: the graphs are drawn
          when the phase ends (TKT-29, L-144).
        - **The verdict file** is ``docs/tickets/<ID>/tests-evidences/verdict.json``. A run clears the one of an earlier
          run once the ticket is valid and before any check, so that a killed run leaves no old verdict to be routed
          (REQ-T06-12). ``--ticket <ID> --page <offset> [--page-size <chars>]`` runs no check and prints, as one JSON
          line, one page of that file: a page is 20000 characters by default and never cuts a check. A file that is
          missing or unreadable, or an offset out of range, prints its message on stderr and exits 1; a page or a
          page size that is no integer prints the usage and exits 2.
        - **The view of ``PLAN.md`` is judged and drawn by the renderer of the same tree** (TKT-6): the ``plan view``
          check runs in the tree of the code checks, and so does the one of a reused verdict, so that another running
          ticket's uncommitted renderer in the main checkout never judges it. ``--ticket <ID> --render-plan`` runs no
          check: it draws the view in that tree (``plan.py render``) and writes back only the ticket's ``PLAN.md``,
          its json blocks unchanged, then removes the tree (TKT-27). It exits 0 once drawn, 1 when it cannot be. A view
          drawn with ``plan.py render`` in the main checkout failed the next round again on T8.05, T9.05 and T5.09
          (2026-12-22), drawn by T5.31's uncommitted renderer.
        - **``--select`` runs only what the changes since the last full run reach** (TKT-6, L-214): a full run that
          judged the code records its tree and the files its failures named (``FullBaseline``); a selected round lists
          the files changed since that tree, adds those failed since, and runs ruff on them, mypy on them and their
          importers, and pytest on the tests that mirror or import them, with the convention tests
          (``SuiteSelector``). A fallback root (the workspace, a ``conftest.py``, the engine's ``core/`` and
          ``conf/``, the checks' own code), no full run to follow, or files that cannot be listed run the whole suite.
          The verdict names its ``selection`` (``full`` or ``selected``, with its test paths), and a selected verdict
          is never recorded for reuse. The engine suite took 19 to 31 minutes at each of about four and a half rounds
          per ticket, its cap at its ceiling (L-163, L-207, L-208).
        - **A guard test is judged on the ticket's own tree, never on the shared checkout** (TKT-19, TKT-6, L-221):
          ``--ticket <ID> --guard <path> [--guard <path> ...]`` runs no other check. In the tree of the code checks,
          made and removed as theirs, in a heavy-work slot, a test file the tree holds runs alone
          (``uv run pytest <path> -q -n 2``), a path under ``tests/convention/`` that is no test file, or a test file
          of it the tree lacks, runs ``tests/convention`` once, and any other path the tree lacks is another ticket's
          file and passes, ``absent from the ticket's own tree``. The last line printed is
          ``{"guards": [{"path", "target", "passed", "exit_code", "reason"}], "passed": bool}``, and it exits 0
          whatever the guards gave: ``ticket-run.js`` reads the JSON. On 2027-01-01 T9.68 stopped in wave 3 on two
          tests that failed in the shared checkout only on T9.71's uncommitted tests first, and passed on T9.68's own
          tree.
    """

    USAGE: ClassVar[
        str
    ] = """Run every applicable check of a ticket deterministically, save the evidence, and print the verdict as JSON.

Usage, from the repository root, on the ticket branch:
    python3 .claude/scripts/tickets/checks.py --ticket T0.01 [--base develop] [--no-reuse] [--push]
    python3 .claude/scripts/tickets/checks.py --ticket T0.01 --page <offset> [--page-size <chars>]
    python3 .claude/scripts/tickets/checks.py --ticket T0.01 --render-plan [--base develop]
    python3 .claude/scripts/tickets/checks.py --ticket T0.01 --select [--base develop]
    python3 .claude/scripts/tickets/checks.py --ticket T0.01 --guard <path> [--guard <path> ...] [--base develop]

Which checks apply is decided here, never by a model (TKT-6): a check whose target does not exist yet (no Python source for
mypy) is reported under
``not_applicable`` with its reason. Only project code is checked with the AGENT.md tools (``src/``, ``tests/``,
``.claude/``, ``.github/``), as CI runs them; the ticket's documents are
covered by ``ticket_refs.py check`` (TICKET.md, PLAN.md and PROGRESS.md refer to the specification, TKT-2), which
always runs, and ``plan.py check`` (the readable view of PLAN.md is up to date). Each check's output is saved to
``docs/tickets/<ID>/tests-evidences/<check>.txt``. The last line printed is the JSON verdict:
``{"passed": bool, "failures": [{"check", "file", "detail", "environment"}], "not_applicable": [...], "passed_checks": [...]}``.
A failure with ``environment: true`` comes from a missing tool or module, not from the code.

Several tickets share the main checkout (TKT-16), and the AGENT.md tools read a whole workspace (``uv`` the
whole project), so another ticket's half-built work would fail this one. When
the ticket has recorded its own files, every check runs in a clean temporary worktree of ``HEAD`` holding only the
ticket's own changes (TKT-6), made on disk beside the main checkout (``.<repository>-erp-checks/``, never ``/tmp``)
and removed afterwards; the evidence is still written to the ticket's folder. Because that tree leaves the other
tickets out, ``structure with open tickets`` counts the Python files of each folder with every open ticket's files.

The code checks wait for one of the machine's heavy-work slots, ``<git common dir>/erp/locks/heavy/slot-<n>.lock``,
and hold it from the clean tree to its removal: at most ``HS_HEAVY_SLOTS`` (2 by default) runs of checks.py and of
the SubagentStop hook do heavy work at once, and the others wait, printing for whom. Every command runs in a process
group of its own, killed whole on a timeout or when checks.py is stopped, so that no child outlives it.

The ticket is checked as CI will check it: ``origin/develop`` is fetched, and when it holds commits the shared branch
lacks (a rule merged while the tickets run), the clean tree is ``HEAD`` with the ticket's own changes merged onto it
(``git merge-tree``, check ``onto develop``). A change that does not merge fails ``onto develop`` on each file that
conflicts, and no code check runs on the old base: the failure names the file's 3-way merge, with its conflict
markers, in ``tests-evidences/onto-develop/``, and quotes each conflicting hunk, the ticket's side and develop's.
Without a remote or an ``origin/develop``, the checks run on
``HEAD`` and ``onto develop`` is not applicable, with its reason.

A verdict that passed is recorded in ``<git common dir>/erp/<ID>/verified.json`` with the key of what it checked: the
tree of ``HEAD`` with the ticket's own changes outside ``docs/tickets/<ID>/`` (a git tree written on a temporary
index, as ``ticket_tree.py`` writes its trees), the files changed, the base, the commit of ``origin/develop``, this
script and the tools on the ``PATH``, and the other open tickets' files. A later run with the same key reuses that verdict instead of running the
code checks again (``"reused"`` in the verdict, TKT-18); the ticket's documents are always checked again, since the
documents change between runs. ``--no-reuse`` runs every check whatever was recorded.

``--push`` is the push run, after the person approved the push: when the ticket's own files and the code of the checks
are those of the last verdict that passed, its code checks are reused even if ``origin/develop`` or the other open
tickets moved, and only ``onto develop``, the documents and ``tests/convention`` run (``"mode": "push"``); CI runs the
whole suite on the merge. The verdict's ``mode`` is ``push``, ``reused`` (nothing moved at all), ``selected`` or ``full``.

The verdict is also written to ``docs/tickets/<ID>/tests-evidences/verdict.json``, and a run clears the file of an
earlier run before any check. ``--page <offset>`` runs no check and prints one page of that file as one JSON line;
``--page-size <chars>`` sets the page (20000 characters by default), and a page never cuts a check.

``--render-plan`` runs no check: it draws the readable view of ``docs/tickets/<ID>/PLAN.md`` with ``plan.py render`` in
the tree the ``plan view`` check runs in, and writes back only that file, its json blocks unchanged. Fix a failed
``plan view`` with it, never with ``plan.py render`` in the main checkout, whose renderer another ticket may change.

``--select`` runs only what the files changed since the ticket's last full run reach: ruff on those files and on the
files that failed since, mypy on them and the files that import them, and pytest on the tests that mirror or import
them, with ``tests/convention`` and ``tests/layout``. The whole suite runs instead when no full run is recorded, when
``origin/develop``, this script or the tools changed since it, when the changed files cannot be listed, or when one is
``pyproject.toml``, ``uv.lock``, a ``conftest.py`` or under ``src/hscaffold/core/``, ``src/hscaffold/conf/`` or the
checks' own code. The verdict names its ``selection``: ``full``, or ``selected`` with its test paths and the changed
modules imported by more than one package (``wide``). A selected verdict is never recorded for reuse.

``--guard <path>``, once per guard test, runs no other check: it runs each guard test again in the tree of the code
checks (the ticket's own changes, onto ``origin/develop`` when it moved), never in the main checkout, where another
ticket's uncommitted work may fail it. A test file the tree holds runs alone, a path under ``tests/convention/`` that
is no test file, or a test file of it the tree lacks, runs ``tests/convention`` once, and any other path the tree lacks
is another ticket's file and passes, ``absent from the ticket's own tree``. The last line printed is
``{"guards": [{"path", "target", "passed", "exit_code", "reason"}], "passed": bool}``, and it exits 0 whatever the
guards gave.
"""  # noqa: E501
    TICKET_OPTION: ClassVar[str] = "--ticket"
    BASE_OPTION: ClassVar[str] = "--base"
    NO_REUSE_OPTION: ClassVar[str] = "--no-reuse"
    PUSH_OPTION: ClassVar[str] = "--push"
    PAGE_OPTION: ClassVar[str] = "--page"
    PAGE_SIZE_OPTION: ClassVar[str] = "--page-size"
    RENDER_PLAN_OPTION: ClassVar[str] = "--render-plan"
    SELECT_OPTION: ClassVar[str] = "--select"
    GUARD_OPTION: ClassVar[str] = "--guard"
    FULL_REASON: ClassVar[str] = "a full run was asked for"
    DEFAULT_BASE: ClassVar[str] = "develop"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.runner = CheckCommands()
        self.repository = CheckRepository(self.runner)
        self.trees = CleanTrees(self.runner, self.repository)
        self.develop = DevelopBase(self.runner)
        self.keys = VerdictKey(self.runner, self.repository, self.trees)
        self.store = VerdictStore(self.repository)
        self.verifier = TicketVerifier(self.runner)
        self.derived = DerivedFiles()
        self.slots = HeavySlots(self.repository)
        self.verdict_file = VerdictFile(self.repository.ROOT)
        self.plan_view = PlanView(self.runner)
        self.guard_checks = GuardChecks(self.runner, PythonPackages(self.trees))
        self.selector = SuiteSelector()
        self.baseline = FullBaseline(self.runner, self.repository)
        self.open_failures = OpenFailures()

    ############################
    # Internal Helpers Methods #
    ############################

    def _option(self, args: List[str], option: str, default: str) -> str:
        """Return the value that follows an option on the command line.

        Args:
            args (List[str]): The arguments.
            option (str): The option.
            default (str): The value when the option is absent.

        Returns:
            str: The value.
        """
        return args[args.index(option) + 1] if option in args else default

    def _page(self, ticket: str, args: List[str]) -> int:
        """Print one page of the verdict file of a ticket.

        Args:
            ticket (str): The ticket ID.
            args (List[str]): The arguments of the command line.

        Returns:
            int: 0 when the page is printed, 1 when the file cannot be paged, 2 on a usage error.
        """
        size_text = self._option(args, self.PAGE_SIZE_OPTION, "")
        try:
            offset = int(self._option(args, self.PAGE_OPTION, ""))
            size_chars = int(size_text) if size_text else None
        except ValueError:
            self.logger.info("Refused the page arguments of checks.py.")
            print(self.USAGE, file=sys.stderr)
            return 2
        try:
            page = self.verdict_file.page(ticket, offset, size_chars)
        except SEVerdictFileError as error:
            self.logger.info("The verdict file of %s cannot be paged.", ticket)
            print(str(error), file=sys.stderr)
            return 1
        print(json.dumps(page))
        return 0

    def _refresh_derived(self, tree: Path, changed: List[str]) -> None:
        """Write again, in the clean tree, the derived files the ticket's changes make stale.

        Args:
            tree (Path): The clean tree.
            changed (List[str]): The files the ticket changed.
        """
        written, notes = self.derived.refresh(tree, changed)
        for note in notes:
            self.logger.warning("A derived file is left as it is: %s", note)
        self.logger.debug("Wrote %d derived files in the clean tree.", len(written))

    def _tree(self, ticket: str, changed: List[str], onto: CheckBase) -> Path:
        """Return the tree the checks run in: onto ``origin/develop`` when it moved, else ``HEAD`` with the changes.

        Args:
            ticket (str): The ticket ID.
            changed (List[str]): The files the ticket changed.
            onto (CheckBase): The commits the changes are checked on.

        Returns:
            Path: A clean tree, or the main checkout for a ticket that recorded no file of its own on an unmoved base.

        Raises:
            SEDevelopConflictError: When the changes do not merge onto ``origin/develop``.
        """
        if onto.ahead:
            self.logger.debug("%s is checked onto origin/develop %s.", ticket, onto.develop[:12])
            return self.trees.develop_tree(changed, onto)
        if self.repository.own_paths(ticket) is not None:
            return self.trees.isolated_tree(changed)
        return self.repository.ROOT

    def _document_tree(self, ticket: str, changed: List[str], onto: CheckBase) -> Path:
        """Return the tree the ``plan view`` check runs in: the tree of the code checks, or the main checkout.

        Args:
            ticket (str): The ticket ID.
            changed (List[str]): The files the ticket changed.
            onto (CheckBase): The commits the changes are checked on.

        Returns:
            Path: The tree of ``_tree``, or the main checkout when the changes do not merge onto ``origin/develop``,
            where ``conflict_checks`` checks the documents.
        """
        try:
            return self._tree(ticket, changed, onto)
        except SEDevelopConflictError:
            self.logger.warning(
                "%s does not merge onto origin/develop: its documents are checked in the checkout.", ticket
            )
            return self.repository.ROOT

    def _follow(self, ticket: str, key: Dict[str, str], verdict: JsonTypes.Object) -> None:
        """Record what the next selected round follows: a full run's tree, or the files a selected round failed on.

        Args:
            ticket (str): The ticket ID.
            key (Dict[str, str]): The key of what the run judged.
            verdict (JsonTypes.Object): The run's verdict.

        Notes:
            A run whose failures cannot be followed (a timeout, the environment, no code check run, a failure that
            names no file) removes the record, so that the next selected round runs the whole suite.
        """
        try:
            document: Optional[JsonTypes.Object] = self.verdict_file.read(ticket)
        except SEVerdictFileError:
            self.logger.warning("The verdict file of %s cannot be read: no selection follows this run.", ticket)
            document = None
        open_files = self.open_failures.files(document, self.repository.ROOT) if document is not None else None
        selection = verdict.get("selection")
        mode = selection.get("mode") if isinstance(selection, dict) else None
        if open_files is None or mode is None:
            self.baseline.clear(ticket)
        elif mode == SuiteMode.SELECTED:
            self.baseline.add_open(ticket, open_files)
        else:
            self.baseline.record(ticket, key, open_files)
        self.logger.debug("%s: the next selected round follows %s.", ticket, "nothing" if open_files is None else mode)

    def _render_plan(self, ticket: str, base: str) -> int:
        """Draw the view of the ticket's ``PLAN.md`` in the tree its ``plan view`` check runs in.

        Args:
            ticket (str): The ticket ID.
            base (str): The branch the ticket's branch left.

        Returns:
            int: 0 when the main checkout's ``PLAN.md`` holds the view drawn there, 1 when it cannot be drawn.

        Notes:
            The tree is removed whatever happens (TKT-27).
        """
        root = self.repository.ROOT
        onto = self.develop.resolve()
        changed = self.repository.changed_files(base, ticket)
        self.trees.sweep_stale_trees()
        tree = self._document_tree(ticket, changed, onto)
        try:
            problems = self.plan_view.draw(ticket, tree, root)
        finally:
            if tree != root:
                self.trees.remove_tree(tree)
        if problems:
            self.logger.warning("The view of %s's PLAN.md was not drawn.", ticket)
            print("\n".join(problems), file=sys.stderr)
            return 1
        where = "the main checkout" if tree == root else "the clean tree of its plan view check"
        print(f"docs/tickets/{ticket}/PLAN.md: the readable view is drawn, in {where}.")
        return 0

    def _guard_paths(self, args: List[str]) -> List[str]:
        """Return the guard tests the command line names, one after each ``GUARD_OPTION``.

        Args:
            args (List[str]): The arguments.

        Returns:
            List[str]: The paths, in the order given, none when an option has no path after it.
        """
        places = [index for index, arg in enumerate(args) if arg == self.GUARD_OPTION]
        if any(index + 1 >= len(args) or args[index + 1].startswith("--") for index in places):
            self.logger.debug("A guard option of checks.py names no path.")
            return []
        return [args[index + 1] for index in places]

    def _guards(self, ticket: str, base: str, paths: List[str]) -> int:
        """Run the guard tests again in the tree of the ticket's code checks and print what each gave, as JSON.

        Args:
            ticket (str): The ticket ID.
            base (str): The branch the ticket's branch left.
            paths (List[str]): The guard tests.

        Returns:
            int: 0 once the JSON is printed, whatever the guards gave.

        Notes:
            - The tree is the code checks' (``_tree``), made in a heavy-work slot and removed whatever happens
              (TKT-27). Changes that do not merge onto ``origin/develop``, or no slot before the deadline, judge no
              guard: each fails with the reason.
        """
        root = self.repository.ROOT
        onto = self.develop.resolve()
        changed = self.repository.changed_files(base, ticket)
        self.trees.sweep_stale_trees()
        try:
            with self.slots.held(root, f"checks.py {ticket} --guard", self.runner.left_s()):
                try:
                    tree = self._tree(ticket, changed, onto)
                except SEDevelopConflictError as error:
                    self.logger.warning("%s does not merge onto origin/develop: no guard test is judged.", ticket)
                    reason = f"the ticket's changes do not merge onto origin/develop: {', '.join(error.files)}"
                    verdict = self.guard_checks.refused_guards(paths, reason)
                else:
                    try:
                        if tree != root:
                            self._refresh_derived(tree, changed)
                        verdict = self.guard_checks.judge_guards(tree, root, paths)
                    finally:
                        if tree != root:
                            self.trees.remove_tree(tree)
        except SESlotWaitError as error:
            self.logger.warning("The guard tests of %s waited for a heavy-work slot until their deadline.", ticket)
            verdict = self.guard_checks.refused_guards(paths, f"no heavy-work slot before the deadline: {error}")
        print(json.dumps(verdict))
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def code_verdict(
        self,
        ticket: str,
        base: str,
        changed: List[str],
        onto: CheckBase,
        recorded: Optional[JsonTypes.Object] = None,
        since: Optional[List[str]] = None,
        reason: str = "",
    ) -> JsonTypes.Object:
        """Run the code checks of a ticket in a heavy-work slot and its clean tree, and return their verdict.

        Args:
            ticket (str): The ticket ID.
            base (str): The branch the ticket's branch left.
            changed (List[str]): The files the ticket changed.
            onto (CheckBase): The commits the changes are checked on.
            recorded (Optional[JsonTypes.Object]): The verdict a push run reuses, whose code checks are not run again.
            since (Optional[List[str]]): The files changed or failed since the last full run, for a selected round;
                None runs the whole suite.
            reason (str): What ``since`` was listed from, or why the whole suite runs.

        Returns:
            JsonTypes.Object: The verdict: the checks', failed on the files that conflict when the changes do not
            merge onto ``origin/develop``, or failed on ``heavy slot`` when no slot freed itself before the deadline.

        Raises:
            Exception: Any error that stops a check, after it is reported on stderr and the clean tree is removed.

        Notes:
            - **The run ends before its deadline** (TKT-6, L-201): the wait for a slot lasts at most the time the
              runner has left, and every command is capped by it, so ``checks.py`` ends inside the verifier's one
              Bash call. The clean tree is removed whatever happens (TKT-27).
        """
        root = self.repository.ROOT
        try:
            began = time.monotonic()
            with self.slots.held(root, f"checks.py {ticket}", self.runner.left_s()) as waited:
                self.verifier.slot_wait_s = round(waited, 1)
                try:
                    tree = self._tree(ticket, changed, onto)
                except SEDevelopConflictError as error:
                    return self.verifier.conflict_checks(ticket, onto, error.files)
                try:
                    if tree != root:
                        self._refresh_derived(tree, changed)
                    if recorded is not None:
                        return self.verifier.push_checks(ticket, recorded, changed, tree, onto)
                    selection = self.selector.select(tree, since, reason or self.FULL_REASON)
                    return self.verifier.run_checks(ticket, base, changed, tree, onto, selection)
                except Exception as error:
                    self.logger.error("The checks of %s stopped on %s.", ticket, type(error).__name__)
                    print(f"The checks stopped: {type(error).__name__}: {error}", file=sys.stderr)
                    raise
                finally:
                    if tree != root:
                        self.trees.remove_tree(tree)
        except SESlotWaitError as error:
            self.logger.warning("The checks of %s waited for a heavy-work slot until their deadline.", ticket)
            self.verifier.slot_wait_s = round(time.monotonic() - began, 1)
            return self.verifier.slot_checks(ticket, f"{error} The slots were held by: {error.holders}")

    def handle(self, argv: List[str]) -> int:
        """Run the checks of the ticket named on the command line and print the JSON verdict.

        Args:
            argv (List[str]): ``--ticket <ID> [--base <branch>] [--no-reuse] [--push] [--select] [--render-plan]``,
                ``--ticket <ID> --page <offset>``, or ``--ticket <ID> --guard <path> [--guard <path> ...]``.

        Returns:
            int: 0 when every check passed (or the view was drawn, or the guard tests were judged), 1 when one failed,
            2 on a usage error.

        Raises:
            Exception: Any error that stops a check, after it is reported on stderr and the clean tree is removed.

        Notes:
            A verdict recorded for the same ticket, base, ``origin/develop`` and files is reused unless ``--no-reuse``
            is given, and the clean tree is removed whatever happens (TKT-27). Changes that do not merge onto
            ``origin/develop`` fail on the files that conflict. A check that stops on an error reports it on stderr, and
            the error ends the command. A run without ``--select`` removes the record of the last full run before any
            check, and writes it again once its code checks judged the code.
        """
        args = list(argv)
        ticket = self._option(args, self.TICKET_OPTION, "")
        base = self._option(args, self.BASE_OPTION, self.DEFAULT_BASE)
        if not self.repository.TICKET_ID.fullmatch(ticket):
            self.logger.info("Refused the arguments of checks.py.")
            print(self.USAGE, file=sys.stderr)
            return 2
        if self.PAGE_OPTION in args:
            return self._page(ticket, args)
        if self.RENDER_PLAN_OPTION in args:
            return self._render_plan(ticket, base)
        if self.GUARD_OPTION in args:
            guards = self._guard_paths(args)
            if not guards:
                self.logger.info("Refused the guard arguments of checks.py.")
                print(self.USAGE, file=sys.stderr)
                return 2
            return self._guards(ticket, base, guards)
        self.verdict_file.clear(ticket)
        root = self.repository.ROOT
        onto = self.develop.resolve()
        changed = self.repository.changed_files(base, ticket)
        self.trees.sweep_stale_trees()
        key = self.keys.verify_key(ticket, base, changed, develop=onto.develop)
        recorded = None if self.NO_REUSE_OPTION in args else self.store.recorded_verdict(ticket, key)
        if recorded is not None:
            documents = self._document_tree(ticket, changed, onto)
            try:
                verdict = self.verifier.reused_checks(ticket, recorded, documents)
            finally:
                if documents != root:
                    self.trees.remove_tree(documents)
            self.baseline.record(ticket, key, [])
            print(json.dumps(verdict))
            return 0 if verdict["passed"] else 1
        if self.PUSH_OPTION in args and self.NO_REUSE_OPTION not in args:
            recorded = self.store.push_verdict(ticket, key)
        if recorded is not None:
            since, reason = None, self.FULL_REASON
        elif self.SELECT_OPTION in args:
            since, reason = self.baseline.since(ticket, key)
        else:
            self.baseline.clear(ticket)
            since, reason = None, self.FULL_REASON
        mode = "push" if recorded is not None else ("selected" if since is not None else "full")
        self.logger.info("Checking %s in %s mode.", ticket, mode)
        verdict = self.code_verdict(ticket, base, changed, onto, recorded, since, reason)
        if recorded is None:
            self._follow(ticket, key, verdict)
        if verdict["passed"] and recorded is None:
            self.store.record_verdict(ticket, key, verdict, self.store.code_check_names(verdict))
        print(json.dumps(verdict))
        return 0 if verdict["passed"] else 1
