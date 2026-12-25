from __future__ import annotations

# Standard library imports
from dataclasses import replace
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.reports.progress.live.agent_state import AgentState
from bootstrap_harness.reports.progress.live.run_reader import RunReader
from bootstrap_harness.reports.progress.models.report.live_run import LiveRun
from bootstrap_harness.reports.progress.models.report.run_agent import RunAgent
from bootstrap_harness.reports.progress.progress_format import ProgressFormat
from bootstrap_harness.reports.progress.report.progress_bars import ProgressBars
from bootstrap_harness.tickets.start.live_workflows import LiveWorkflows
from bootstrap_harness.tickets.start.ticket_ledger import TicketLedger


class RunsSection:
    """The 👥 Live runs section of the progress report: every live run, its bars and every agent (TKT-9).

    Attributes:
        RECENT_END_S (int): How long a run that ended normally stays listed, to show its last state.
        REASON_WIDTH (int): The characters of a hand stop's reason the heading shows, before it is cut.
        TABLE_HEAD (List[str]): The head of the table of a run's agents.
        runs (RunReader): Reads a run.
        workflows (LiveWorkflows): Finds the transcripts and tells a live run from a killed one.
        ledger (TicketLedger): Finds a ticket's plan and its integrated tasks.
        bars (ProgressBars): The bars.
        formatter (ProgressFormat): Writes the times and the tokens.
        logger (Logger): Logger instance.

    Notes:
        - A run is live while it has no end event, a file of it changed in the last 20 minutes (``LiveWorkflows``'
          limit, after which a run counts as killed) and an agent still works or its journal changed in the last 90
          seconds. **A run waiting on a tool call within its timeout stays live** until the call's deadline, at most
          one hour, so its journal is read when it changed within that hour. ``LiveWorkflows.stalled`` is that rule,
          the same for this section and for the milestone's ``⏹️ stopped``.
        - **A run that failed is not listed**, and one that ended normally, a hand stop included, only for
          ``RECENT_END_S``. **A hand-stopped run shows ⏹️ and the person's reason in its heading** (``ended: stopped
          by hand: <reason>``), the phase it cut ⏹️ and its unfinished agents ⏹️, never ⏳ or 🔄 (L-191).
        - **Deadlocked agents show 🪢**: blocked tasks whose blocking files belong to each other, the owners read from
          the ``PLAN.md`` through ``ProgressBars.plan_file_owners``. The count line adds the failed, stopped, capped,
          silent and deadlocked counts only when they are above 0.
        - The run a ``progress.py watch --run`` follows is always listed, so its last report shows how it ended.
    """

    RECENT_END_S: ClassVar[int] = 5 * 60
    REASON_WIDTH: ClassVar[int] = 160
    TABLE_HEAD: ClassVar[List[str]] = [
        "| | Agent | Model | ⏱️ | 🪙 | 📝 Result |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    def __init__(
        self,
        runs: Optional[RunReader] = None,
        workflows: Optional[LiveWorkflows] = None,
        ledger: Optional[TicketLedger] = None,
        bars: Optional[ProgressBars] = None,
        formatter: Optional[ProgressFormat] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the section.

        Args:
            runs (Optional[RunReader]): Reads a run. Defaults to a new one.
            workflows (Optional[LiveWorkflows]): Finds the transcripts. Defaults to a new one.
            ledger (Optional[TicketLedger]): Finds a ticket's plan and state. Defaults to a new one.
            bars (Optional[ProgressBars]): The bars. Defaults to new ones.
            formatter (Optional[ProgressFormat]): Writes the figures. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.runs = runs if runs else RunReader(logger=self.logger)
        self.workflows = workflows if workflows else LiveWorkflows()
        self.ledger = ledger if ledger else TicketLedger(logger=self.logger)
        self.bars = bars if bars else ProgressBars(self.logger)
        self.formatter = formatter if formatter else ProgressFormat(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _shown(self, run: LiveRun, now: float) -> bool:
        """Return whether a run read from its journal is listed: live, or ended normally a moment ago.

        Args:
            run (LiveRun): The run read from its journal.
            now (float): The current time, in seconds since the epoch.

        Returns:
            bool: ``True`` when the run is listed.
        """
        self.logger.debug(
            "Returning whether a run read from its journal is listed: live, or ended normally a moment ago."
        )
        if not run.ended:
            return not self.workflows.stalled(run.last_change, run.waiting_until, now)
        return not run.failed and now - run.last_change <= self.RECENT_END_S

    def _count(self, agents: List[RunAgent], icon: str) -> int:
        """Return how many agents show an icon.

        Args:
            agents (List[RunAgent]): The agents.
            icon (str): The state icon.

        Returns:
            int: The count.
        """
        return sum(1 for agent in agents if agent.state == icon)

    def _deadlocked(self, main: Path, run: LiveRun) -> List[RunAgent]:
        """Return the agents of a run, those deadlocked with each other shown as 🪢.

        Args:
            main (Path): The main checkout.
            run (LiveRun): The run to describe.

        Returns:
            List[RunAgent]: Its agents, the deadlocked ones with their state and result changed.
        """
        self.logger.debug("Returning the agents of a run, those deadlocked with each other shown as 🪢.")
        if len(run.tickets) != 1:
            return list(run.agents)
        owners = self.bars.plan_file_owners(self.ledger.folder_of(main, run.tickets[0]) / "PLAN.md")
        blocked: Dict[str, Tuple[str, ...]] = {
            agent.task: agent.blocked_files for agent in run.agents if agent.state == AgentState.BLOCKED and agent.task
        }
        dead = self.runs.states.deadlocked(blocked, owners)
        agents: List[RunAgent] = []
        for agent in run.agents:
            if agent.task and agent.task in dead:
                others = ", ".join(sorted(dead - {agent.task}))
                self.logger.debug("Task %s is deadlocked with %s.", agent.task, others)
                agent = replace(
                    agent,
                    state=AgentState.DEADLOCKED,
                    result=f"{AgentState.DEADLOCKED} deadlocked with {others} · {agent.result}",
                )
            agents.append(agent)
        return agents

    def _run_lines(self, main: Path, run: LiveRun) -> List[str]:
        """Return the part of one run: its heading, its bars, its agents and its tokens by model.

        Args:
            main (Path): The main checkout.
            run (LiveRun): The run to describe.

        Returns:
            List[str]: The lines of the run's part.
        """
        self.logger.debug("Returning the part of one run: its heading, its bars, its agents and its tokens by model.")
        fmt = self.formatter
        head = "⏹️" if run.stopped else ("❌" if run.failed else "🏁") if run.ended else "⏳"
        name = " ".join(run.tickets) or run.workflow
        ended = f" · ended: {run.ended}" if run.ended else ""
        if run.stopped:
            reason = " ".join(run.stop_reason.split()) or "no reason given"
            cut = reason if len(reason) <= self.REASON_WIDTH else reason[: self.REASON_WIDTH - 1] + "…"
            ended = f" · ended: stopped by hand: {cut}"
        lines = [
            f"### {head} {name} · {run.workflow} · run {run.run_id} · ⏱️ {int(run.elapsed_s // 60)} min"
            f" · 🪙 {fmt.figure(run.tokens)}{ended}",
            "",
        ]
        plan_ids: List[str] = []
        integrated: List[str] = []
        if len(run.tickets) == 1:
            ticket = run.tickets[0]
            plan_ids = self.bars.plan_task_ids(self.ledger.folder_of(main, ticket) / "PLAN.md")
            states = self.ledger.states
            integrated = states.current_ids(main, ticket, states.load_state(main, ticket))
        tasks_done = bool(plan_ids) and all(task in integrated for task in plan_ids)
        lines.append(f"- {self.bars.steps_line(self.bars.step_states(run.phases, tasks_done))}")
        lines.append(f"- {self.bars.tasks_line(plan_ids, integrated)}")
        agents = self._deadlocked(main, run)
        count = f"- 👥 Agents: ✅ {self._count(agents, AgentState.DONE)} done"
        count += f" · 🔄 {self._count(agents, AgentState.WORKING)} working"
        count += f" · ⛔ {self._count(agents, AgentState.BLOCKED)} blocked"
        for icon, word in (
            (AgentState.FAILED, "failed"),
            (AgentState.STOPPED, "stopped"),
            (AgentState.CAPPED, "capped"),
            (AgentState.SILENT, "silent"),
            (AgentState.DEADLOCKED, "deadlocked"),
        ):
            number = self._count(agents, icon)
            if number > 0:
                count += f" · {icon} {number} {word}"
        lines += [count, "", *self.TABLE_HEAD]
        for agent in agents:
            lines.append(
                f"| {agent.state} | {fmt.cell(agent.label)} | {agent.model} | {fmt.short(agent.duration_s)} | "
                f"{fmt.figure(agent.tokens)} | {fmt.cell(agent.result)} |"
            )
        by_model = " · ".join(f"{icon} {fmt.figure(used)}" for icon, used in run.by_model) or "none yet"
        lines += ["", f"💰 Tokens by model: {by_model}"]
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def live_runs(self, main: Path, target: Optional[Path]) -> List[LiveRun]:
        """Return every live run of the project, the run followed first.

        Args:
            main (Path): The main checkout, whose project folder holds the transcripts.
            target (Optional[Path]): The run a ``progress.py watch --run`` follows, listed whatever its state.

        Returns:
            List[LiveRun]: The runs, the followed one first, then the others, the most recently changed first.
        """
        now = self.runs.now()
        found: List[LiveRun] = [self.runs.read(target)] if target else []
        folders = {
            journal.parent
            for project in self.workflows.claude_projects(main)
            for journal in project.glob("*/subagents/workflows/*/journal.jsonl")
        }
        others: List[LiveRun] = []
        for folder in folders:
            if target and folder.resolve() == target.resolve():
                continue
            if now - self.runs.last_change(folder) > max(self.workflows.RUN_STALLED_S, AgentState.CALL_TIMEOUT_MAX_S):
                continue
            run = self.runs.read(folder)
            if self._shown(run, now):
                others.append(run)
        others.sort(key=lambda run: run.last_change, reverse=True)
        self.logger.debug("Found %d live runs.", len(found) + len(others))
        return found + others

    def lines(self, main: Path, runs: List[LiveRun]) -> List[str]:
        """Return the 👥 Live runs section.

        Args:
            main (Path): The main checkout, where the tickets' plans and states are.
            runs (List[LiveRun]): The live runs.

        Returns:
            List[str]: Each run's part, or one line saying no run is live.
        """
        self.logger.debug("Returning the 👥 Live runs section.")
        if not runs:
            return ["💤 no workflow run is live (none changed in the last 20 minutes, or each was stopped)"]
        lines: List[str] = []
        for run in runs:
            lines += [*self._run_lines(main, run), ""]
        return lines[:-1]
