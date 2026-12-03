from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.models.timings.timing_run import TimingRun
from bootstrap_harness.reports.progress.models.timings.timing_step import TimingStep
from bootstrap_harness.reports.progress.progress_format import ProgressFormat
from bootstrap_harness.reports.progress.progress_paths import ProgressPaths
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader


class TimingsReport:
    """The timings of a ticket, measured from the transcripts of every workflow run that worked on it (TKT-10).

    Attributes:
        paths (ProgressPaths): Finds the runs of the ticket.
        reader (TranscriptReader): Reads the journals and the transcripts.
        formatter (ProgressFormat): Writes the figures.
        logger (Logger): Logger instance.

    Notes:
        The Markdown holds the overall time, the time agents worked, the time between runs, the tokens in total and
        by model, then, per run, per phase and per step, the start, the end, the elapsed time and the tokens.
    """

    def __init__(
        self,
        paths: Optional[ProgressPaths] = None,
        reader: Optional[TranscriptReader] = None,
        formatter: Optional[ProgressFormat] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the report.

        Args:
            paths (Optional[ProgressPaths]): Finds the runs. Defaults to a new one.
            reader (Optional[TranscriptReader]): Reads the transcripts. Defaults to a new one.
            formatter (Optional[ProgressFormat]): Writes the figures. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.reader = reader if reader else TranscriptReader(self.logger)
        self.paths = paths if paths else ProgressPaths(self.reader, logger=self.logger)
        self.formatter = formatter if formatter else ProgressFormat(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _steps_of(self, folder: Path) -> List[TimingStep]:
        """Measure each step a run's journal started.

        Args:
            folder (Path): The folder of the run.

        Returns:
            List[TimingStep]: The steps measured.
        """
        self.logger.debug("Measuring each step a run's journal started.")
        results: JsonTypes.Object = {}
        events = self.reader.read_jsonl(folder / "journal.jsonl")
        for event in events:
            if event.get("type") == "result":
                results[str(event.get("key"))] = event.get("result")
        steps: List[TimingStep] = []
        for event in events:
            if event.get("type") != "started":
                continue
            window = self.reader.agent_window(folder, str(event.get("agentId", "")))
            result = results.get(str(event.get("key")))
            status = result.get("status") if isinstance(result, dict) else None
            icon = "🔄" if result is None else ("❌" if status in ("failed", "blocked") else "✅")
            steps.append(
                TimingStep(
                    str(event.get("label", "agent")),
                    str(event.get("phase", "")),
                    window.first,
                    window.last,
                    window.used,
                    self.formatter.model_icon(window.model),
                    icon,
                    window.first_context,
                )
            )
        return steps

    def _timing_runs(self, ticket: str) -> List[TimingRun]:
        """Measure every run of the ticket that has steps with a moment.

        Args:
            ticket (str): The ID of the ticket.

        Returns:
            List[TimingRun]: The runs measured.
        """
        self.logger.debug("Measuring every run of the ticket that has steps with a moment.")
        runs: List[TimingRun] = []
        for run in self.paths.ticket_runs(ticket):
            meta = self.paths.workflow_meta(run)
            steps = self._steps_of(run)
            starts = [step.first for step in steps if step.first]
            ends = [step.last for step in steps if step.last]
            if starts:
                runs.append(TimingRun(run.name, meta.name, meta.phases, steps, min(starts), max(ends)))
        return runs

    def _add(self, total: Dict[str, int], used: Dict[str, int]) -> None:
        """Add tokens by kind into a total.

        Args:
            total (Dict[str, int]): The totals by kind, changed in place.
            used (Dict[str, int]): The tokens by kind to add.
        """
        for name, amount in used.items():
            total[name] = total.get(name, 0) + amount

    def _cells(self, used: Dict[str, int]) -> str:
        """Return the tokens by kind as the cells of a table row, with their total in bold.

        Args:
            used (Dict[str, int]): The tokens by kind.

        Returns:
            str: The cells of a table row.
        """
        self.logger.debug("Returning the tokens by kind as the cells of a table row, with their total in bold.")
        kinds = " | ".join(self.formatter.figure(used.get(name, 0)) for _, name in self.reader.TOKEN_KINDS)
        return f"{kinds} | **{self.formatter.figure(sum(used.values()))}**"

    def _context_cell(self, runs: List[TimingRun]) -> str:
        """Return the smallest, median and largest context of the steps' first API calls, as ``37k · 52k · 90k``.

        Args:
            runs (List[TimingRun]): The runs measured.

        Returns:
            str: The smallest, median and largest context, as one cell.
        """
        self.logger.debug(
            "Returning the smallest, median and largest context of the steps' first API calls, as ``37k · 52k · 90k``."
        )
        sizes = sorted(step.context for run in runs for step in run.steps if step.context)
        if not sizes:
            return "not known"
        middle = (
            sizes[len(sizes) // 2] if len(sizes) % 2 else (sizes[len(sizes) // 2 - 1] + sizes[len(sizes) // 2]) // 2
        )
        return " · ".join(f"{value // 1000}k" for value in (sizes[0], middle, sizes[-1]))

    def _run_lines(self, number: int, run: TimingRun) -> List[str]:
        """Return the section of one run: its phases, its tokens and its steps.

        Args:
            number (int): The number of the run.
            run (TimingRun): The run measured.

        Returns:
            List[str]: The lines of the run's section.
        """
        self.logger.debug("Returning the section of one run: its phases, its tokens and its steps.")
        fmt = self.formatter
        lines = [
            "",
            f"### {number}. {run.name} · {fmt.clock(run.start)} to {fmt.clock(run.end)[11:]}"
            f" · ⏱️ {fmt.span(run.end - run.start)}",
            "",
            "| Phase | Start | End | Elapsed | Steps |",
            "| --- | --- | --- | --- | --- |",
        ]
        for phase in run.phases or sorted({step.phase for step in run.steps}):
            members = [step for step in run.steps if step.phase == phase and step.first]
            if members:
                p_start = min(step.first for step in members if step.first)
                p_end = max(step.last for step in members if step.last)
                lines.append(
                    f"| {phase} | {fmt.clock(p_start)[11:]} | {fmt.clock(p_end)[11:]} | {fmt.span(p_end - p_start)}"
                    f" | {len(members)} |"
                )
            else:
                lines.append(f"| {phase} | | | not run | 0 |")
        run_tokens: Dict[str, int] = {}
        for step in run.steps:
            self._add(run_tokens, step.tokens)
        lines += [
            "",
            f"Tokens of this run: {self._cells(run_tokens).replace(' | ', ' · ')}"
            " (input · output · cache write · cache read · total)",
            "",
            "| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for step in sorted(run.steps, key=lambda each: each.first or 0):
            elapsed = (step.last - step.first) if step.first and step.last else None
            lines.append(
                f"| {step.icon} {step.label} | {step.model} | {fmt.clock(step.first)[11:]} | "
                f"{fmt.clock(step.last)[11:]} | {fmt.span(elapsed)} | {self._cells(step.tokens)} |"
            )
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(self, ticket: str) -> str:
        """Return the timings of a ticket as Markdown.

        Args:
            ticket (str): The ticket ID.

        Returns:
            str: The ``## ⏱️ Timings`` section, or ``No workflow run found for <ticket>.`` when no run worked on it.
        """
        runs = self._timing_runs(ticket)
        if not runs:
            self.logger.info("No workflow run found for %s.", ticket)
            return f"No workflow run found for {ticket}."
        runs.sort(key=lambda run: run.start)
        start, end = runs[0].start, max(run.end for run in runs)
        active = sum(run.end - run.start for run in runs)
        fmt = self.formatter
        ticket_tokens: Dict[str, int] = {}
        by_model: Dict[str, Dict[str, int]] = {}
        for run in runs:
            for step in run.steps:
                self._add(ticket_tokens, step.tokens)
                self._add(by_model.setdefault(step.model, {}), step.tokens)
        lines = [
            "## ⏱️ Timings",
            "",
            "Measured from the agents' transcripts by "
            f"`python3 .claude/scripts/reports/progress.py timings --ticket {ticket}` (TKT-10).",
            "",
            "| Measure | Value |",
            "| --- | --- |",
            f"| 🕒 Ticket started | {fmt.clock(start)} |",
            f"| 🕒 Last activity | {fmt.clock(end)} |",
            f"| ⏱️ **Overall ticket time** (first start to last activity) | **{fmt.span(end - start)}** |",
            f"| 🤖 Time with agents working (sum of runs) | {fmt.span(active)} |",
            f"| ⏸️ Time between runs (approvals, fixes) | {fmt.span((end - start) - active)} |",
            f"| 🔁 Workflow runs | {len(runs)} |",
            "| 🪙 **Tokens consumed** (input, output, cache write, cache read) | "
            f"**{fmt.figure(sum(ticket_tokens.values()))}** |",
            f"| 📦 Context of a step's first call (smallest · median · largest) | {self._context_cell(runs)} |",
            "",
            "#### 🪙 Tokens by model",
            "",
            "| Model | Input | Output | Cache write | Cache read | Total |",
            "| --- | --- | --- | --- | --- | --- |",
            *[f"| {model} | {self._cells(used)} |" for model, used in by_model.items()],
            f"| **All models** | {self._cells(ticket_tokens)} |",
        ]
        for number, run in enumerate(runs, 1):
            lines += self._run_lines(number, run)
        return "\n".join(lines)
