from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional, Tuple

# First-party imports
from bootstrap_harness.reports.progress.coordinator.coordinator_work import CoordinatorWork
from bootstrap_harness.reports.progress.models.coordinator.coordinator_facts import CoordinatorFacts
from bootstrap_harness.reports.progress.progress_format import ProgressFormat
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader


class CoordinatorPage:
    """The page ``docs/tickets/HARNESS-WORK-P<n>.md``: the coordinator's work of a phase, as Markdown (TKT-30).

    Attributes:
        WORK_KINDS (Tuple[Tuple[str, str], ...]): Each kind of work with the label of its row.
        WORK_FILE (str): The name of the page, with the number of the phase.
        START (str): The marker that opens the figures.
        END (str): The marker that closes them.
        work (CoordinatorWork): Names the kind of a branch.
        formatter (ProgressFormat): Writes the figures.
        logger (Logger): Logger instance.

    Notes:
        ``efficiency.py collect`` reads the page between its markers: it is never edited by hand.
    """

    WORK_KINDS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("harness", "🧰 Harness and fix branches (feature/harness-*, bugfix/*, hotfix/*)"),
        ("tickets", "🎫 Tickets' branch (feature/tickets)"),
        ("other", "⚪ Other branches (develop, specifications, none)"),
    )
    WORK_FILE: ClassVar[str] = "HARNESS-WORK-P{number}.md"
    START: ClassVar[str] = "<!-- coordinator -->"
    END: ClassVar[str] = "<!-- /coordinator -->"

    def __init__(
        self,
        work: Optional[CoordinatorWork] = None,
        formatter: Optional[ProgressFormat] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the page writer.

        Args:
            work (Optional[CoordinatorWork]): Names the kind of a branch. Defaults to a new one.
            formatter (Optional[ProgressFormat]): Writes the figures. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.work = work if work else CoordinatorWork(logger=self.logger)
        self.formatter = formatter if formatter else ProgressFormat(self.logger)

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(self, phase: str, facts: CoordinatorFacts) -> str:
        """Return the page of the coordinator's work of a phase, its figures between the ``coordinator`` markers.

        Args:
            phase (str): The phase, such as ``P1``.
            facts (CoordinatorFacts): What was measured.

        Returns:
            str: The Markdown page.
        """
        self.logger.debug(
            "Returning the page of the coordinator's work of a phase, its figures between the ``coordinator`` markers."
        )
        fmt = self.formatter
        short_names = [name for _, name in TranscriptReader.TOKEN_KINDS]
        every = {name: sum(facts.tokens[kind][name] for kind, _ in self.WORK_KINDS) for name in short_names}
        active = sum(facts.active_s[kind] for kind, _ in self.WORK_KINDS)
        lines = [
            f"# 🧭 {phase}: The coordinator's work",
            "",
            "Measured from the transcripts by "
            f"`python3 .claude/scripts/reports/progress.py coordinator --phase {phase} "
            "--write` (TKT-10, TKT-30): the main session and the agents it started outside the ticket workflows (the "
            "Agent tool), by the branch they worked on. `efficiency.py collect` reads it; never edit it by hand.",
            "",
            self.START,
            "| Measure | Value |",
            "| --- | --- |",
            f"| 🕒 From | {fmt.clock(facts.since)} |",
            f"| 🕒 To | {fmt.clock(facts.until)} |",
            f"| 💬 Main sessions | {facts.sessions} |",
            f"| 🤖 Helper agents (outside the workflows) | {facts.agents} |",
            f"| ⏱️ Active time (rows at most {CoordinatorWork.ACTIVE_GAP_S // 60} minutes apart) | {fmt.span(active)} |",
            f"| 🪙 Tokens (input, output, cache write, cache read) | {fmt.figure(sum(every.values()))} |",
            "",
            "| Work | Active time | Input | Output | Cache write | Cache read | Total |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for kind, label in self.WORK_KINDS:
            used = facts.tokens[kind]
            cells = " | ".join(fmt.figure(used[name]) for name in short_names)
            lines.append(f"| {label} | {fmt.span(facts.active_s[kind])} | {cells} | {fmt.figure(sum(used.values()))} |")
        lines += ["", "| Branch | Kind | Active time | Tokens |", "| --- | --- | --- | --- |"]
        for name in sorted(facts.branch_tokens, key=lambda branch: -facts.branch_tokens[branch]):
            lines.append(
                f"| `{name}` | {self.work.branch_kind(name)} | {fmt.span(facts.branch_active_s[name])} |"
                f" {fmt.figure(facts.branch_tokens[name])} |"
            )
        return "\n".join([*lines, self.END, ""])
