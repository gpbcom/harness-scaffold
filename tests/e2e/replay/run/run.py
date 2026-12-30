"""One replay of the frozen reference tickets under a variant of the engine (REQ-T11-07)."""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Sequence, Tuple

# First-party imports
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.enums import CheckStatus
from hscaffold.model.module.ticket.verdict.record.record import VerdictRecord
from hscaffold.module.ticket.review.record.record import ReviewRecordFile
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.e2e.benchmark.agent.usage import UsageLog
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.step.result import MeasuredStep
from tests.e2e.benchmark.step.step import StepRunner
from tests.e2e.replay.reference.ticket import FrozenTicket
from tests.e2e.replay.run.variant import EngineVariant


class ReplayRun:
    """The orchestration of one replay, one set of measures for each reference ticket.

    Attributes:
        JUDGE_FOLDER (ClassVar[str]): The folder of a replay that holds the verdict of its done check.
        PLACEHOLDERS (ClassVar[Tuple[str, ...]]): The placeholders the replay fills, which no override may name.
        tickets (List[FrozenTicket]): The frozen reference tickets, in the order they are replayed.
        work (Path): The folder the replays are built under, absolute.
        environment (Dict[str, str]): The environment of every command.
        usage (UsageLog): The usage log the agent's wrapper appends to.
    """

    JUDGE_FOLDER: ClassVar[str] = "judge"
    PLACEHOLDERS: ClassVar[Tuple[str, ...]] = ("engine", "project", "ticket", "id", "run", "acceptance")

    def __init__(
        self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog
    ) -> None:
        """Keep what every replay is made of.

        Args:
            tickets (Sequence[FrozenTicket]): The frozen reference tickets.
            work (Path): The folder the replays are built under.
            environment (Dict[str, str]): The environment of every command.
            usage (UsageLog): The usage log the agent's wrapper appends to.
        """
        self.tickets = list(tickets)
        self.work = work.absolute()
        self.environment = environment
        self.usage = usage

    ############################
    # Internal Helpers Methods #
    ############################

    def _values(self, variant: EngineVariant, ticket: FrozenTicket, project: Path, acceptance: Path) -> Dict[str, str]:
        """Give the value of each placeholder of a ticket's commands.

        Args:
            variant (EngineVariant): The variant replayed.
            ticket (FrozenTicket): The ticket replayed.
            project (Path): The folder of the starting project.
            acceptance (Path): The folder of the hidden acceptance tests.

        Returns:
            Dict[str, str]: The values, by placeholder name, the variant's overrides included.

        Raises:
            ValueError: If the descriptor's id is wrong.
        """
        return {
            "engine": str(variant.engine),
            "project": str(project),
            "ticket": str(ticket.folder),
            "id": ticket.ticket_id(),
            "run": str(self.folder(variant, ticket)),
            "acceptance": str(acceptance),
            **variant.overrides,
        }

    def _judge(self, variant: EngineVariant, ticket: FrozenTicket, runner: StepRunner, project: Path) -> VerdictRecord:
        """Run the done check of a ticket and write its verdict file.

        Args:
            variant (EngineVariant): The variant replayed.
            ticket (FrozenTicket): The ticket replayed.
            runner (StepRunner): The runner of the commands.
            project (Path): The project after the last step.

        Returns:
            VerdictRecord: The verdict written, passed when every command exits 0.

        Raises:
            ValueError: If the done check is malformed, or a placeholder has no value.
            SEVerdictFileUnreadable: If the verdict file cannot be written.
        """
        checks: List[VerdictCheck] = []
        for command in ticket.done_check():
            exit_code = runner.run(variant.name, ticket.name, command, project).exit_code
            checks.append(
                VerdictCheck(
                    name=command.step,
                    command=runner.arguments(command),
                    exit_code=exit_code,
                    status=CheckStatus.PASSED if exit_code == 0 else CheckStatus.FAILED,
                )
            )
        record = VerdictRecord(
            ticket=ticket.ticket_id(), passed=all(check.exit_code == 0 for check in checks), checks=checks
        )
        self.verdict_file(variant, ticket).write(record)
        return record

    def _measures(self, steps: Sequence[MeasuredStep], verdict: VerdictRecord, project: Path) -> Dict[str, float]:
        """Give the measures of one replayed ticket.

        Args:
            steps (Sequence[MeasuredStep]): The measured frozen steps.
            verdict (VerdictRecord): The verdict of the done check.
            project (Path): The project after the last step.

        Returns:
            Dict[str, float]: The measures, by name. A missing or unusable review record gives no round and no finding.
        """
        review = ReviewRecordFile(project / "docs" / "tickets" / verdict.ticket).read()
        rounds, findings = (0, 0) if review is None else (review.rounds, len(review.blocking) + len(review.follow_ups))
        return {
            "done-passed": 1.0 if verdict.passed else 0.0,
            "tokens": float(sum(step.input_tokens + step.output_tokens for step in steps)),
            "cost-usd": sum((step.cost_usd for step in steps), 0.0),
            "time-s": sum((step.time_s for step in steps), 0.0),
            "rework-rounds": float(rounds),
            "review-findings": float(findings),
        }

    def _replay(self, variant: EngineVariant, ticket: FrozenTicket) -> ContenderMeasures:
        """Replay one ticket from its frozen start and measure it.

        Args:
            variant (EngineVariant): The variant replayed.
            ticket (FrozenTicket): The ticket replayed.

        Returns:
            ContenderMeasures: The measures of the pair.

        Raises:
            ValueError: If the ticket fails its check, or a placeholder has no value.
        """
        ticket.check()
        folder = self.folder(variant, ticket)
        project = ticket.start(folder / "project")
        acceptance = ticket.acceptance(folder / "acceptance")
        runner = StepRunner(self.environment, self._values(variant, ticket, project, acceptance), self.usage)
        steps = [runner.run(variant.name, ticket.name, command, project) for command in ticket.steps()]
        verdict = self._judge(variant, ticket, runner, project)
        measured = self._measures(steps, verdict, project)
        return ContenderMeasures(variant.name, ticket.name, variant.name, measured, steps)

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self, variant: EngineVariant, ticket: FrozenTicket) -> Path:
        """Give the folder of one replay.

        Args:
            variant (EngineVariant): The variant replayed.
            ticket (FrozenTicket): The ticket replayed.

        Returns:
            Path: ``<work>/<variant>/<ticket>``.
        """
        return self.work / variant.name / ticket.name

    def verdict_file(self, variant: EngineVariant, ticket: FrozenTicket) -> VerdictFile:
        """Give the verdict file of one replay.

        Args:
            variant (EngineVariant): The variant replayed.
            ticket (FrozenTicket): The ticket replayed.

        Returns:
            VerdictFile: The file, under ``JUDGE_FOLDER`` of the replay's folder.

        Raises:
            ValueError: If the descriptor's id is wrong.
        """
        return VerdictFile(self.folder(variant, ticket) / self.JUDGE_FOLDER, ticket.ticket_id())

    def run(self, variant: EngineVariant) -> List[ContenderMeasures]:
        """Replay every ticket under one variant.

        Args:
            variant (EngineVariant): The variant.

        Returns:
            List[ContenderMeasures]: One for each ticket, in order.

        Raises:
            ValueError: If an override names a placeholder of ``PLACEHOLDERS``, a ticket fails its check, or a
                placeholder has no value.
        """
        reserved = sorted(set(variant.overrides) & set(self.PLACEHOLDERS))
        if reserved:
            raise ValueError(f"Invalid overrides: {reserved!r}. Must not name a placeholder of the replay.")
        return [self._replay(variant, ticket) for ticket in self.tickets]
