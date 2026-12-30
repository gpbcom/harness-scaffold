from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from rich.cells import cell_len
from rich.text import Text

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.model.engine.orchestrator.reach.reach import TicketReach
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading
from hscaffold.model.engine.orchestrator.run.progress.report.report import ProgressReport


class ProgressReportPrinter:
    """Print the progress report of a run as one block, through the console, rich or plain.

    Attributes:
        NOT_KNOWN (str): The text of a figure that could not be read.
        TERMINAL_WIDTH_COLS_MIN (int): The width below which the tier and tokens columns are left out.
        DOING_WIDTH_CHARS (int): The most characters of the "doing now" text.
        REPORT_WIDTH_COLS (int): The widest rule, in columns.
        GIB_BYTES (int): The number of bytes in one gibibyte.
        STATE_KINDS (Dict[AgentLineState, LineKind]): The kind of line of each agent state.
        STOPPED_WORD (str): The word that ends the header of a run that is not live.
        REACH_LINE (str): The line that names how the person reaches the ticket.
        console (TerminalConsole): The console the report is printed through.
        logger (Logger): Logger of the printer.

    Notes:
        - **A report is never redrawn**: no live display, no carriage return, no cursor movement.
    """

    NOT_KNOWN: ClassVar[str] = "not known"
    TERMINAL_WIDTH_COLS_MIN: ClassVar[int] = 80
    DOING_WIDTH_CHARS: ClassVar[int] = 34
    REPORT_WIDTH_COLS: ClassVar[int] = 100
    GIB_BYTES: ClassVar[int] = 1073741824
    STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] = {
        AgentLineState.RUNNING: LineKind.RUNNING,
        AgentLineState.WAITING: LineKind.WAITING,
        AgentLineState.CAPPED: LineKind.REFUSED,
        AgentLineState.DEADLOCKED: LineKind.FAILED,
        AgentLineState.FAILED: LineKind.FAILED,
        AgentLineState.SILENT: LineKind.WARNING,
        AgentLineState.STOPPED: LineKind.SKIPPED,
    }
    STOPPED_WORD: ClassVar[str] = "stopped"
    REACH_LINE: ClassVar[str] = "Reach: {parts}"

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the printer.

        Args:
            console (TerminalConsole): The console to print through.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _header(self, report: ProgressReport) -> str:
        """Build the header line.

        Args:
            report (ProgressReport): The report.

        Returns:
            str: The header.
        """
        snapshot = report.snapshot
        if snapshot is None:
            self.logger.debug("Report %d has no snapshot.", report.number)
            return f"Run not known: the journal could not be read.   report {report.number}"
        if snapshot.elapsed_s is None:
            elapsed = self.NOT_KNOWN
        else:
            total = int(snapshot.elapsed_s)
            elapsed = f"{total // 3600:02d}:{total % 3600 // 60:02d}:{total % 60:02d}"
        header = (
            f"{snapshot.ticket_id} {snapshot.title}   wave {snapshot.wave} of {snapshot.waves}"
            f"   run {elapsed}   report {report.number}"
        )
        if snapshot.stopped:
            self.logger.debug("Report %d is of a stopped run.", report.number)
            return f"{header}   {self.STOPPED_WORD}"
        return header

    def _rule(self) -> str:
        """Build a rule as wide as the terminal, up to ``REPORT_WIDTH_COLS``.

        Returns:
            str: The rule.
        """
        width = min(self.console.probe.width() or self.REPORT_WIDTH_COLS, self.REPORT_WIDTH_COLS)
        character = TerminalConsole.PLAIN_RULE if self.console.probe.is_plain() else TerminalConsole.RICH_RULE
        self.logger.debug("Built a rule of %d columns.", width)
        return character * width

    def _tokens(self, tokens: Optional[int]) -> str:
        """Shorten a token count.

        Args:
            tokens (Optional[int]): The count, or ``None`` when not known.

        Returns:
            str: The count, as ``41k`` from a thousand.
        """
        if tokens is None:
            self.logger.debug("The tokens are not known.")
            return self.NOT_KNOWN
        if tokens < 1000:
            return str(tokens)
        return f"{tokens // 1000}k"

    def _badge(self, agent: ProgressAgentLine) -> str:
        """Build the badge of an agent's state.

        Args:
            agent (ProgressAgentLine): The agent line.

        Returns:
            str: The badge, markers in plain mode and icons in rich mode.
        """
        return self.console.theme.badge(self.STATE_KINDS[agent.state], self.console.probe.is_plain())

    def _is_narrow(self) -> bool:
        """Tell whether the terminal is too narrow for every column.

        Returns:
            bool: ``True`` when the width is known and below ``TERMINAL_WIDTH_COLS_MIN``.
        """
        width = self.console.probe.width()
        if width is None:
            text = self.console.probe.environment.get(ModeProbe.COLUMNS_VARIABLE, "").strip()
            width = int(text) if text.isdecimal() else None
        self.logger.debug("The terminal width is %s columns.", width)
        return width is not None and width < self.TERMINAL_WIDTH_COLS_MIN

    def _table(self, agents: List[ProgressAgentLine]) -> List[str]:
        """Build the column header and one line per agent, columns aligned.

        Args:
            agents (List[ProgressAgentLine]): The agents, in order.

        Returns:
            List[str]: The column header, then the agent lines.
        """
        narrow = self._is_narrow()
        rows = [["Task", "Agent", "Tier", "Doing now", "Result so far", "Tokens"]]
        for agent in agents:
            doing = f"{self._badge(agent)} {agent.doing[: self.DOING_WIDTH_CHARS]}"
            rows.append([agent.task_id, agent.agent, agent.tier, doing, agent.result, self._tokens(agent.tokens)])
        if narrow:
            rows = [row[:2] + row[3:5] for row in rows]
        widths = [max(cell_len(row[index]) for row in rows) + 2 for index in range(len(rows[0]))]
        lines = []
        for row in rows:
            cells = [cell + " " * (width - cell_len(cell)) for cell, width in zip(row[:-1], widths, strict=False)]
            lines.append("".join(cells) + row[-1])
        self.logger.debug("Built %d table lines, narrow: %s.", len(lines), narrow)
        return lines

    def _marked(self, figure: str, low: bool) -> str:
        """Start a figure with the warning badge while it is below its threshold.

        Args:
            figure (str): The text of the figure.
            low (bool): Whether the figure is below its threshold.

        Returns:
            str: The text, after the badge and one space when ``low``.
        """
        if not low:
            self.logger.debug("The figure %r is not marked.", figure)
            return figure
        return f"{self.console.theme.badge(LineKind.WARNING, self.console.probe.is_plain())} {figure}"

    def _temp_inodes(self, reading: MachineReading) -> str:
        """Build the figure of the temporary folder's free inodes.

        Args:
            reading (MachineReading): The reading of the machine.

        Returns:
            str: The figure with its threshold, marked while low.
        """
        percent = reading.temp_free_inodes_percent()
        share = self.NOT_KNOWN if percent is None else f"{percent:.1f}% free"
        self.logger.debug("Built the temporary inodes figure: %s.", share)
        figure = f"Temp inodes {share} (min {MachineReading.TEMP_FREE_INODES_PERCENT_MIN:.0f}%)"
        return self._marked(figure, reading.temp_inodes_low())

    def _temp_space(self, reading: MachineReading) -> str:
        """Build the figure of the temporary folder's free space.

        Args:
            reading (MachineReading): The reading of the machine.

        Returns:
            str: The figure with its threshold, marked while low.
        """
        free = reading.temp_free_bytes
        total = reading.temp_total_bytes
        if free is None or total is None:
            room = self.NOT_KNOWN
        else:
            room = f"{free / self.GIB_BYTES:.1f} of {total / self.GIB_BYTES:.1f} GB free"
        self.logger.debug("Built the temporary space figure: %s.", room)
        figure = f"Temp space {room} (min {MachineReading.TEMP_FREE_BYTES_PERCENT_MIN:.0f}%)"
        return self._marked(figure, reading.temp_bytes_low())

    def _machine(self, report: ProgressReport) -> str:
        """Build the machine line.

        Args:
            report (ProgressReport): The report.

        Returns:
            str: The agents, CPU, RAM, temporary inodes, temporary space and tasks figures, joined by three spaces.
        """
        limits = report.limits
        running = report.running_agents()
        agents = f"Agents {self.NOT_KNOWN if running is None else running} of {limits.max_agents}"
        cpu_percent = report.machine.cpu_percent
        if cpu_percent is None:
            cpu = f"CPU not known (limit {limits.max_cpu_percent}%)"
        else:
            cpu = f"CPU {cpu_percent:.0f}% of {limits.max_cpu_percent}%"
        used = report.machine.memory_used_bytes
        total = report.machine.memory_total_bytes
        if used is None or total is None:
            ram = f"RAM not known (limit {limits.max_memory_percent}%)"
        else:
            ram = (
                f"RAM {used / self.GIB_BYTES:.1f} of {total / self.GIB_BYTES:.1f} GB "
                f"(limit {limits.max_memory_percent}%)"
            )
        snapshot = report.snapshot
        if snapshot is None:
            tasks = f"Integrated {self.NOT_KNOWN}"
        else:
            tasks = f"Integrated {snapshot.integrated} of {snapshot.tasks} tasks"
        self.logger.debug("Built the machine line of report %d.", report.number)
        temporary = [self._temp_inodes(report.machine), self._temp_space(report.machine)]
        return "   ".join([agents, cpu, ram, *temporary, tasks])

    def _reach(self, reach: TicketReach) -> str:
        """Build the reach line.

        Args:
            reach (TicketReach): The way the person reaches the ticket.

        Returns:
            str: The ticket, its address, the skill to call and the hint, leaving out what is not known.
        """
        parts = [reach.ticket, reach.address, f"call {reach.skill} {reach.ticket}", reach.hint]
        self.logger.debug("Built the reach line of %s.", reach.ticket)
        return self.REACH_LINE.format(parts=" · ".join(part for part in parts if part is not None))

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, report: ProgressReport) -> List[str]:
        """Build the text lines of a report, with no style code.

        Args:
            report (ProgressReport): The report.

        Returns:
            List[str]: The header, a rule, the agent table, a rule, the machine line and, with a reach, its line.
        """
        result = [self._header(report), self._rule()]
        if report.snapshot is not None:
            if report.snapshot.agents:
                result.extend(self._table(report.snapshot.agents))
            else:
                result.append("No agent is running.")
        result.append(self._rule())
        result.append(self._machine(report))
        if report.reach is not None:
            result.append(self._reach(report.reach))
        self.logger.debug("Built %d lines for report %d.", len(result), report.number)
        return result

    def print_report(self, report: ProgressReport) -> None:
        """Print a report as one block.

        Args:
            report (ProgressReport): The report.

        Notes:
            - In plain mode each line is written as it is, so no escape, return or box drawing is written.
            - In rich mode the badges and the rules are styled by the theme's roles.
        """
        lines = self.lines(report)
        agents = report.snapshot.agents if report.snapshot is not None else []
        if self.console.probe.is_plain():
            for line in lines:
                self.console.write(line)
        else:
            renderer = self.console.renderer()
            first_agent = 3
            last_rule = len(lines) - (2 if report.reach is None else 3)
            for index, line in enumerate(lines):
                text = Text(line)
                if index in (1, last_rule):
                    text.stylize(ThemeRole.MUTED.value)
                elif first_agent <= index < first_agent + len(agents):
                    badge = self._badge(agents[index - first_agent])
                    start = line.find(badge)
                    kind = self.STATE_KINDS[agents[index - first_agent].state]
                    text.stylize(self.console.theme.role(kind).value, start, start + len(badge))
                renderer.print(text, soft_wrap=True)
        self.logger.info("Printed report %d with %d agent lines.", report.number, len(agents))
