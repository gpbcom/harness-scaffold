from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.failures.merge_conflicts import MergeConflicts
from bootstrap_harness.checks.kinds.code_check import CodeCheck
from bootstrap_harness.checks.kinds.convention_checks import ConventionChecks
from bootstrap_harness.checks.kinds.documentation.site_checks import SiteChecks
from bootstrap_harness.checks.kinds.layout.folder_counts import FolderCounts
from bootstrap_harness.checks.kinds.layout.structure_checks import StructureChecks
from bootstrap_harness.checks.kinds.python_checks import PythonChecks
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.models.check_base import CheckBase
from bootstrap_harness.checks.models.check_entry import CheckEntry
from bootstrap_harness.checks.models.check_status import CheckStatus
from bootstrap_harness.checks.models.suite_selection import SuiteSelection
from bootstrap_harness.checks.selection.suite_mode import SuiteMode
from bootstrap_harness.checks.ticket_checks import TicketChecks
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.checks.verdicts.times_file import CheckTimesFile
from bootstrap_harness.checks.verdicts.verdict_file import VerdictFile
from bootstrap_harness.models.json_types import JsonTypes


class TicketVerifier:
    """The checks of one ticket, every applicable one: the code checks, then the checks of its documents (TKT-6).

    Attributes:
        TICKET_REFS (str): The check that the ticket's documents refer to the specification (TKT-2).
        PLAN_VIEW (str): The check that the readable view of ``PLAN.md`` is up to date.
        PLAN_VIEW_FIX (str): How a failed ``PLAN_VIEW`` is fixed, the ticket's ID to fill in, added to its detail.
        ONTO_DEVELOP (str): The check that the ticket's changes merge onto ``origin/develop``, where the others run.
        HEAVY_SLOT (str): The wait for a heavy-work slot, a failure when it lasts until the run's deadline.
        runner (CheckCommands): Runs the commands of the checks.
        repository (Path): The repository of the checks, whose ``docs/tickets/<ID>/`` holds the evidence.
        kinds (List[CodeCheck]): The kinds of code checks, in the order they run.
        conventions (ConventionChecks): The one test run of a push run.
        verdict_file (VerdictFile): Writes the verdict file of the done check (REQ-T06-12).
        conflicts (MergeConflicts): Writes the merge of each file that does not merge onto ``origin/develop``.
        times_file (CheckTimesFile): Keeps the times of every run of the code checks (TKT-30).
        slot_wait_s (Optional[float]): How long this run waited for its heavy-work slot, ``None`` when it took none.
        logger (Logger): Logger instance.

    Notes:
        Which checks apply is decided here, never by a model (TKT-6): a check whose target does not exist yet is
        reported under ``not_applicable`` with its reason.
        Whichever path the check takes (the checks run, changes that do not merge, a reused verdict, a push run), the
        verdict file of the ticket is written before the verdict is returned, and the verdict keeps its keys. A verdict
        of checks that ran or were reused names its ``mode``: ``full``, ``selected`` (a selected round, TKT-6),
        ``push`` or ``reused``, and its ``selection``.
    """

    TICKET_REFS: ClassVar[str] = "ticket refs"
    PLAN_VIEW: ClassVar[str] = "plan view"
    ONTO_DEVELOP: ClassVar[str] = "onto develop"
    HEAVY_SLOT: ClassVar[str] = "heavy slot"
    PLAN_VIEW_FIX: ClassVar[str] = (
        "Draw the view with python3 .claude/scripts/tickets/checks.py --ticket {ticket} --render-plan, "
        "never with plan.py render in the main checkout: it draws the view with the renderer of the tree this check "
        "ran in, which another running ticket's uncommitted renderer in the main checkout may not match."
    )

    def __init__(
        self,
        runner: Optional[CheckCommands] = None,
        repository: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the verifier.

        Args:
            runner (Optional[CheckCommands]): Runs the commands. Defaults to a new one.
            repository (Optional[Path]): The repository of the checks. Defaults to the one of this package.
            logger (Optional[Logger]): Logger instance.
        """
        self.runner = runner if runner else CheckCommands()
        self.repository = repository if repository is not None else CheckRepository.ROOT
        reads = CheckRepository(self.runner)
        self.kinds: List[CodeCheck] = [
            PythonChecks(PythonPackages(CleanTrees(self.runner, reads))),
            StructureChecks(reads, FolderCounts()),
            SiteChecks(PythonPackages(CleanTrees(self.runner, reads))),
        ]
        self.conventions = ConventionChecks(PythonPackages(CleanTrees(self.runner, reads)))
        self.verdict_file = VerdictFile(self.repository)
        self.conflicts = MergeConflicts()
        self.times_file = CheckTimesFile(self.repository)
        self.slot_wait_s: Optional[float] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _with_recorded(
        self, checks: TicketChecks, recorded: JsonTypes.Object, mode: str, note: str
    ) -> JsonTypes.Object:
        """Return and write the verdict of the checks run again, with the recorded code checks that were not.

        Args:
            checks (TicketChecks): The checks run again.
            recorded (JsonTypes.Object): The recorded verdict.
            mode (str): How the code was judged, ``push`` or ``reused``.
            note (str): What the evidence says of it.

        Returns:
            JsonTypes.Object: The verdict, with ``reused``, ``mode`` and a ``full`` selection: only a verdict of the
            whole suite is recorded (TKT-6).

        Notes:
            A check run again keeps its new result, never the recorded one.
        """
        again = [entry.name for entry in checks.entries]
        checks.save("reused verdict", "# checks.py", "the code checks were not run again (TKT-18)", note)
        verdict = self.verdict_of(checks)
        listed = recorded.get("passed_checks", [])
        skipped = recorded.get("not_applicable", [])
        reused = [str(name) for name in listed if str(name) not in again] if isinstance(listed, list) else []
        kept = (
            [str(text) for text in skipped if str(text).partition(": ")[0] not in again]
            if isinstance(skipped, list)
            else []
        )
        verdict["passed_checks"] = [*reused, *checks.passed]
        verdict["not_applicable"] = [*kept, *checks.not_applicable]
        verdict["reused"] = {"tree": str(recorded.get("tree")), "at": str(recorded.get("at"))}
        verdict["mode"] = mode
        at = recorded.get("at")
        verdict["selection"] = SuiteSelection(SuiteMode.FULL, f"{mode}: reused the full verdict of {at}").to_json()
        entries = [
            CheckEntry(name, "", None, CheckStatus.PASSED, "", reason=f"reused from the verdict of {at}")
            for name in reused
        ]
        for text in kept:
            name, separator, reason = text.partition(": ")
            entries.append(CheckEntry(name if separator else text, "", None, CheckStatus.SKIPPED, "", reason=reason))
        self.write_verdict(checks, verdict, [*entries, *checks.entries])
        self.logger.info("%s: verdict in %s mode, %d checks reused.", checks.ticket, mode, len(reused))
        return verdict

    ############################
    # Publicly Exposed Methods #
    ############################

    def new_checks(self, ticket: str, root: Path, changed: List[str]) -> TicketChecks:
        """Return the checks of a ticket, in a tree, on the files it changed.

        Args:
            ticket (str): The ticket ID.
            root (Path): The tree the checks run in.
            changed (List[str]): The files the ticket changed.

        Returns:
            TicketChecks: The checks, none run yet.
        """
        return TicketChecks(ticket, root, changed, self.runner, self.repository)

    def code_checks(self, checks: TicketChecks, changed: List[str]) -> None:
        """Run every applicable check of the code, the tools of ``AGENT.md`` and CI's jobs.

        Args:
            checks (TicketChecks): The checks of the ticket.
            changed (List[str]): The files the ticket changed.
        """
        for kind in self.kinds:
            kind.apply(checks, changed)
        self.logger.debug("Ran the code checks of %s.", checks.ticket)

    def document_checks(self, checks: TicketChecks, ticket: str) -> None:
        """Check the ticket's documents: they refer to the specification, and the view of ``PLAN.md`` is up to date.

        Args:
            checks (TicketChecks): The checks of the ticket.
            ticket (str): The ticket ID.

        Notes:
            A failed ``plan view`` names the command that draws the view in the same tree (``PLAN_VIEW_FIX``): the
            hint of ``plan.py check`` draws it in the main checkout, with a renderer that may not be this tree's.
        """
        folder = f"docs/tickets/{ticket}"
        checks.check(
            self.TICKET_REFS, ["python3", ".claude/scripts/tickets/ticket_refs.py", "check", "--ticket", ticket], folder
        )
        self.logger.debug("Checked the references of %s.", ticket)
        if (checks.root / folder / "PLAN.md").is_file():
            start = len(checks.failures)
            passed = checks.check(
                self.PLAN_VIEW,
                ["python3", ".claude/scripts/tickets/plan.py", "check", "--ticket", ticket],
                f"{folder}/PLAN.md",
            )
            if not passed:
                self.logger.warning("The view of %s's PLAN.md is out of date.", ticket)
                for failure in [failure for failure in checks.failures[start:] if not failure.get("environment")]:
                    failure["detail"] = f"{failure['detail']}\n{self.PLAN_VIEW_FIX.format(ticket=ticket)}"

    def base_check(self, checks: TicketChecks, onto: Optional[CheckBase]) -> None:
        """Record the commit the code checks run on: onto ``origin/develop``, or the shared branch's alone, and why.

        Args:
            checks (TicketChecks): The checks of the ticket.
            onto (Optional[CheckBase]): The commits the tree was made from, None when the caller gave none.

        Notes:
            Without ``origin/develop`` the check is not applicable, with its reason: the verdict says that the code was
            checked on the old base, never in silence (TKT-24).
            The merges an earlier run wrote for files that did not merge are removed: they no longer apply.
        """
        self.conflicts.clear(checks.evidence)
        if onto is None:
            self.logger.debug("No base is given: the base is not recorded.")
            return
        if onto.reason:
            self.logger.warning("The code checks do not run onto origin/develop: %s", onto.reason)
            checks.skip(self.ONTO_DEVELOP, onto.reason)
            return
        where = (
            f"the ticket's own changes merged onto origin/develop {onto.develop[:12]}, as CI merges them"
            if onto.ahead
            else f"the shared branch's commit {onto.head[:12]}, which holds origin/develop {onto.develop[:12]}"
        )
        checks.record(self.ONTO_DEVELOP, f"The code checks ran on {where}.", [])

    def conflict_checks(self, ticket: str, onto: CheckBase, files: List[str]) -> JsonTypes.Object:
        """Return the verdict of a ticket whose changes do not merge onto ``origin/develop``, its documents checked.

        Args:
            ticket (str): The ticket ID.
            onto (CheckBase): The commits the changes were merged onto.
            files (List[str]): The files that conflict.

        Returns:
            JsonTypes.Object: The verdict, failed on each file that conflicts.

        Notes:
            - The code checks do not run on the old base instead: CI builds the merge with ``develop``, and refuses it.
            - **Each file's detail hands its owner the merge** (TKT-19): its 3-way merge with conflict markers is
              written to ``tests-evidences/onto-develop/``, and the detail names that file, quotes each conflicting
              hunk, the ticket's side and develop's, and says how the file merges. The detail is kept whole.
        """
        checks = self.new_checks(ticket, self.repository, files)
        self.conflicts.clear(checks.evidence)
        problems = [(name, self.conflicts.detail(self.repository, onto, name, checks.evidence)) for name in files]
        report = f"The ticket's changes do not merge onto origin/develop {onto.develop[:12]}:\n" + "\n\n".join(
            detail for _, detail in problems
        )
        checks.record(self.ONTO_DEVELOP, report, problems, whole=True)
        self.document_checks(checks, ticket)
        self.logger.info("%s: %d files conflict with origin/develop.", ticket, len(files))
        verdict = self.verdict_of(checks)
        self.write_verdict(checks, verdict)
        return verdict

    def slot_checks(self, ticket: str, detail: str) -> JsonTypes.Object:
        """Return the verdict of a run whose wait for a heavy-work slot lasted until its deadline.

        Args:
            ticket (str): The ticket ID.
            detail (str): Why the wait ended, with who held the slots.

        Returns:
            JsonTypes.Object: The verdict, failed on ``heavy slot``, flagged ``environment`` and timed out.

        Notes:
            - No check runs: the run has no time left for one, and a full machine is no fault of the ticket's code,
              so the failure goes to the person, as the verifier's own Bash timeout does (TKT-6, L-201).
        """
        checks = self.new_checks(ticket, self.repository, [])
        checks.save(self.HEAVY_SLOT, f"# {self.HEAVY_SLOT}", "waited for by checks.py itself", detail)
        checks.judge(self.HEAVY_SLOT, CheckCommands.TIMED_OUT_CODE, detail, "", route=False, blame_environment=True)
        self.logger.warning("%s: no heavy-work slot freed itself before the run's deadline.", ticket)
        verdict = self.verdict_of(checks)
        self.write_verdict(checks, verdict)
        return verdict

    def write_verdict(
        self, checks: TicketChecks, verdict: JsonTypes.Object, entries: Optional[List[CheckEntry]] = None
    ) -> Path:
        """Write the verdict file of the ticket.

        Args:
            checks (TicketChecks): The checks of the ticket.
            verdict (JsonTypes.Object): The verdict to write.
            entries (Optional[List[CheckEntry]]): The entries to write, those of the checks by default.

        Returns:
            Path: The verdict file.
        """
        written = entries if entries is not None else checks.entries
        path = self.verdict_file.write(checks.ticket, verdict, written, self.slot_wait_s)
        if self.slot_wait_s is not None:
            self.times_file.append(checks.ticket, self.slot_wait_s, written)
        self.logger.info("Wrote the verdict file %s.", path)
        return path

    def verdict_of(self, checks: TicketChecks) -> JsonTypes.Object:
        """Return the verdict of the checks run.

        Args:
            checks (TicketChecks): The checks of the ticket.

        Returns:
            JsonTypes.Object: Whether every check passed, the failures, the checks not applicable and the checks
            passed.
        """
        return {
            "passed": not checks.failures,
            "failures": checks.failures,
            "not_applicable": checks.not_applicable,
            "passed_checks": checks.passed,
        }

    def run_checks(
        self,
        ticket: str,
        base: str,
        changed: List[str],
        root: Path,
        onto: Optional[CheckBase] = None,
        selection: Optional[SuiteSelection] = None,
    ) -> JsonTypes.Object:
        """Run every applicable check of the ticket in ``root`` and return the verdict.

        Args:
            ticket (str): The ticket ID.
            base (str): The branch the ticket's branch left.
            changed (List[str]): The files the ticket changed.
            root (Path): The tree the checks run in.
            onto (Optional[CheckBase]): The commits the tree was made from, recorded as ``onto develop``.
            selection (Optional[SuiteSelection]): What the round runs, the whole suite when None.

        Returns:
            JsonTypes.Object: The verdict, with its ``selection`` when one is given.

        Notes:
            The verdict and its file name the selection that ran (TKT-6): ``full``, or ``selected`` with its test paths.
        """
        checks = self.new_checks(ticket, root, changed)
        checks.selection = selection
        self.base_check(checks, onto)
        self.code_checks(checks, changed)
        self.document_checks(checks, ticket)
        self.logger.info("%s: %d checks passed, %d failures.", ticket, len(checks.passed), len(checks.failures))
        verdict = self.verdict_of(checks)
        verdict["mode"] = selection.mode.value if selection is not None else SuiteMode.FULL.value
        if selection is not None:
            verdict["selection"] = selection.to_json()
        self.write_verdict(checks, verdict)
        return verdict

    def push_checks(
        self,
        ticket: str,
        recorded: JsonTypes.Object,
        changed: List[str],
        root: Path,
        onto: Optional[CheckBase] = None,
    ) -> JsonTypes.Object:
        """Return the verdict of a push run: the recorded code checks, plus what may differ since (TKT-18).

        Args:
            ticket (str): The ticket ID.
            recorded (JsonTypes.Object): The last verdict that passed, of the same own tree.
            changed (List[str]): The files the ticket changed.
            root (Path): The tree the checks run in, the ticket's changes merged onto ``origin/develop``.
            onto (Optional[CheckBase]): The commits the tree was made from, recorded as ``onto develop``.

        Returns:
            JsonTypes.Object: The verdict, with ``reused`` and the mode ``push``.

        Notes:
            The merge onto ``develop``, the ticket's documents and ``tests/convention`` are checked again; CI runs the
            whole suite on the merge before ``automerge.yml`` merges it (TKT-15).
        """
        checks = self.new_checks(ticket, root, changed)
        self.base_check(checks, onto)
        self.conventions.apply(checks, changed)
        self.document_checks(checks, ticket)
        note = (
            f"Push mode: reused the code checks of the verdict of {recorded.get('at')}, the ticket's own files and "
            "the checks' code unchanged since. Run again: onto develop, the documents and the convention tests. "
            "CI runs the whole suite on the merge before automerge.yml merges it (TKT-15)."
        )
        return self._with_recorded(checks, recorded, "push", note)

    def reused_checks(self, ticket: str, recorded: JsonTypes.Object, root: Optional[Path] = None) -> JsonTypes.Object:
        """Return the verdict of a run whose code is unchanged since it passed, its documents checked again (TKT-18).

        Args:
            ticket (str): The ticket ID.
            recorded (JsonTypes.Object): The recorded verdict.
            root (Optional[Path]): The tree the documents are checked in, the repository by default.

        Returns:
            JsonTypes.Object: The verdict, with ``reused`` and a ``full`` selection: only a full verdict is recorded.

        Notes:
            The documents change between runs, so they are always checked again, in ``root``: ``checks.py`` gives the
            tree of the code checks, so that ``plan view`` is judged by the renderer that judged it before.
        """
        checks = self.new_checks(ticket, root if root is not None else self.repository, [])
        self.document_checks(checks, ticket)
        note = (
            f"Reused the verdict of {recorded.get('at')}: the code is the tree {recorded.get('tree')}, "
            "unchanged since it passed."
        )
        return self._with_recorded(checks, recorded, "reused", note)
