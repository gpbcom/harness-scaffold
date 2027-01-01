from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.fix.area.area import TicketArea
from hscaffold.engine.orchestrator.fix.claim.claim import ClaimReader
from hscaffold.engine.orchestrator.fix.drift.drift import DevelopmentDrift
from hscaffold.engine.orchestrator.fix.proof.proof import ClaimProver
from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision
from hscaffold.model.engine.orchestrator.fix.judgement.judgement import ClaimJudgement
from hscaffold.model.engine.orchestrator.fix.proof.enums import ClaimOutcome
from hscaffold.model.engine.orchestrator.fix.proof.proof import ClaimProof
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class ClaimJudge:
    """Decides what happens to the file of one blocker claim (BR-F5-15).

    Attributes:
        TESTS_AGENT (ClassVar[str]): The agent kind that writes the tests.
        REBUILD_REASON (ClassVar[str]): Why the run stops for a rebuild.
        PLAN_REASON (ClassVar[str]): Why the run stops for a change of the plan.
        UNOWNED_REASON (ClassVar[str]): Why the run stops on a file nobody owns.
        RETURN_REASON (ClassVar[str]): Why a claim goes back to its worker.
        OUTSIDE_REASON (ClassVar[str]): Why the run stops on a file outside the ticket's areas.
        tasks (List[PlanTask]): The tasks of the plan, in plan order.
        ownership (FileOwnership): The one reading of the files of the tasks.
        reader (ClaimReader): The reader of the claims of the plan.
        prover (ClaimProver): The prover of the claims.
        drift (DevelopmentDrift): What the development branch changed.
        area (Optional[TicketArea]): The areas of the ticket, ``None`` when no areas limit the files.
        logger (Logger): The logger of the class.
    """

    TESTS_AGENT: ClassVar[str] = "test-writer"
    REBUILD_REASON: ClassVar[str] = (
        "The development branch has changed {path} since the ticket started. "
        "Rebuild the ticket on the development branch, with no plan change."
    )
    PLAN_REASON: ClassVar[str] = (
        "{task} is a test-writer and {path} is a source file that no coding task of its fix can take. "
        "Change the plan and have it approved."
    )
    UNOWNED_REASON: ClassVar[str] = "{path} is owned by no task and no check could prove the claim on it."
    RETURN_REASON: ClassVar[str] = (
        "The check {target} passes on the ticket's tree and with your change, so the claim on {path} is not proved. "
        "Its output: {output}"
    )
    OUTSIDE_REASON: ClassVar[str] = (
        "{path} is outside the ticket's areas and no task owns it. Give it to a task in the plan and have the plan "
        "approved."
    )

    def __init__(
        self,
        tasks: Sequence[PlanTask],
        ownership: Mapping[str, Sequence[str]],
        prover: ClaimProver,
        drift: DevelopmentDrift,
        areas: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the judge of the claims of a plan.

        Args:
            tasks (Sequence[PlanTask]): The tasks of the plan, in plan order.
            ownership (Mapping[str, Sequence[str]]): The files of each task id.
            prover (ClaimProver): The prover of the claims.
            drift (DevelopmentDrift): What the development branch changed.
            areas (Optional[Sequence[str]]): The areas of the ticket, ``None`` when no areas limit the files.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tasks: List[PlanTask] = list(tasks)
        self.ownership = FileOwnership(ownership)
        self.reader = ClaimReader(self.tasks, ownership)
        self.prover = prover
        self.drift = drift
        self.area: Optional[TicketArea] = None if areas is None else TicketArea(areas)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_test_writer(self, task_id: str) -> bool:
        """Tell whether a task writes tests.

        Args:
            task_id (str): The id of the task.

        Returns:
            bool: True for a test-writer task.
        """
        return any(task.id == task_id and task.agent == self.TESTS_AGENT for task in self.tasks)

    def _judgement(
        self, proof: ClaimProof, decision: ClaimDecision, owner: Optional[str] = None, reason: str = ""
    ) -> ClaimJudgement:
        """Build and report the judgement of a claim.

        Args:
            proof (ClaimProof): What the check showed.
            decision (ClaimDecision): What the engine does.
            owner (Optional[str]): The task the file goes to.
            reason (str): The sentences of a returned or stopping decision.

        Returns:
            ClaimJudgement: The judgement.
        """
        claim = proof.claim
        self.logger.info("The claim of task %s on %s gets %s.", claim.task, claim.file, decision.value)
        return ClaimJudgement(proof=proof, decision=decision, owner=owner, reason=reason)

    def _decide(self, proof: ClaimProof) -> ClaimJudgement:
        """Decide what a proof means for the file of its claim.

        Args:
            proof (ClaimProof): What the check showed.

        Returns:
            ClaimJudgement: The judgement, by the rules 4 to 8 of BR-F5-15 and the ticket's areas (REQ-T06-35).
        """
        claim = proof.claim
        if proof.outcome == ClaimOutcome.NOT_PROVED:
            reason = self.RETURN_REASON.format(target=proof.target, path=claim.file, output=proof.output)
            return self._judgement(proof, ClaimDecision.RETURN, reason=reason)
        owner = self.owner_of(claim.file)
        if owner is not None:
            return self._judgement(proof, ClaimDecision.FIX, owner=owner)
        if not proof.proved:
            reason = self.UNOWNED_REASON.format(path=claim.file)
            return self._judgement(proof, ClaimDecision.STOP_UNOWNED, reason=reason)
        if not (self._is_test_writer(claim.task) and self.is_source(claim.file)):
            if self.in_areas(claim.file):
                return self._judgement(proof, ClaimDecision.GIVE, owner=claim.task)
            self.logger.warning("No task owns %s and it is outside the ticket's areas, so the run stops.", claim.file)
            reason = self.OUTSIDE_REASON.format(path=claim.file)
            return self._judgement(proof, ClaimDecision.STOP_OUTSIDE, reason=reason)
        coder = self.coding_task(claim.task)
        if coder is None:
            self.logger.warning("No coding task can take %s from task %s.", claim.file, claim.task)
            reason = self.PLAN_REASON.format(task=claim.task, path=claim.file)
            return self._judgement(proof, ClaimDecision.STOP_PLAN, reason=reason)
        return self._judgement(proof, ClaimDecision.GIVE, owner=coder)

    ############################
    # Publicly Exposed Methods #
    ############################

    def owner_of(self, path: str) -> Optional[str]:
        """Find the task that owns a file, never the closest one.

        Args:
            path (str): The relative POSIX path.

        Returns:
            Optional[str]: The task id, ``None`` when no task owns the file.
        """
        return self.ownership.owner(path)

    def in_areas(self, path: str) -> bool:
        """Tell whether a file may be given to a task by the ticket's areas.

        Args:
            path (str): The relative POSIX path.

        Returns:
            bool: True when the judge has no areas, or when one of them holds the path.
        """
        return self.area is None or self.area.holds(path)

    def is_source(self, path: str) -> bool:
        """Tell whether a file lies outside the top folders of the tests.

        Args:
            path (str): The relative POSIX path.

        Returns:
            bool: True when no file of a test-writer task shares the first path segment of the path.
        """
        first = self.ownership.normalise(path).casefold().split("/")[0]
        shared = any(
            expansion.casefold().split("/")[0] == first
            for task in self.tasks
            if task.agent == self.TESTS_AGENT
            for entry in self.ownership.entries.get(task.id, [])
            for expansion in self.ownership.expand(entry)
        )
        self.logger.debug("Path %s is a source file: %s.", path, not shared)
        return not shared

    def coding_task(self, test_writer: str) -> Optional[str]:
        """Find the task that codes against the tests of a test-writer.

        Args:
            test_writer (str): The id of the test-writer task.

        Returns:
            Optional[str]: The first task in plan order that is no test-writer and depends on it, else ``None``.
        """
        found = next(
            (task.id for task in self.tasks if task.agent != self.TESTS_AGENT and test_writer in task.depends_on),
            None,
        )
        self.logger.debug("The coding task of %s is %s.", test_writer, found)
        return found

    async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement:
        """Judge one claim.

        Args:
            claim (BlockerClaim): The claim.
            patch (Optional[Path]): The pending patch of the blocked task, ``None`` when it has none.
            round_number (int): The round of the run.

        Returns:
            ClaimJudgement: What the engine does with the claim and its file.

        Raises:
            SEGitError: If Git fails to compare the branches or to create the worktree of the proof.

        Notes:
            - A claim that needs no proof, and a file nobody owns that the development branch changed, run nothing.
        """
        unchecked = ClaimProof(claim=claim, outcome=ClaimOutcome.UNCHECKED)
        if not self.reader.needs_proof(claim):
            return self._judgement(unchecked, ClaimDecision.NEEDLESS)
        if self.owner_of(claim.file) is None and await self.drift.changed(claim.file):
            self.logger.warning("The development branch changed %s, so the ticket must be rebuilt.", claim.file)
            reason = self.REBUILD_REASON.format(path=claim.file)
            return self._judgement(unchecked, ClaimDecision.STOP_REBUILD, reason=reason)
        return self._decide(await self.prover.prove(claim, patch, round_number))
