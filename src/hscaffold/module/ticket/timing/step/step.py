from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.catalog.exception import SECatalogError
from hscaffold.model.extension.adapter.ai.exception import SEAdapterTierUnknown
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.model.module.ticket.timing.step.exception import SEInvalidAgentStepException
from hscaffold.model.module.ticket.timing.step.step import AgentStep
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.timing.exception import SETicketTimingUnreadable


class TicketSteps:
    """The steps section of the ``PROGRESS.md`` of a ticket (REQ-T06-18).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file.
        HEADING (ClassVar[str]): The heading of the section.
        NOT_KNOWN (ClassVar[str]): The cell of a value that is not known.
        HEADER (ClassVar[str]): The header line of the table of steps.
        SEPARATOR (ClassVar[str]): The separator line of the table of steps.
        CELLS (ClassVar[int]): The number of cells of a row.
        folder (Path): The folder of the ticket.
        path (Path): The file, in the folder.
        text_file (TextFile): The reader and writer of the text.
        heading (DocumentHeading): Compares headings by their words.
        logger (Logger): The logger of the class.

    Notes:
        - One row is kept per agent call, and a call id is never written twice.
        - A value that cannot be read is written ``not known`` and never guessed.
        - Every other line of the file is kept as it is.
        - **No ticket text is logged**, only counts and paths.
    """

    FILE_NAME: ClassVar[str] = "PROGRESS.md"
    HEADING: ClassVar[str] = "## Steps"
    NOT_KNOWN: ClassVar[str] = "not known"
    HEADER: ClassVar[str] = "| Call | Task | Agent | Provider | Model | Reasoning | Turns |"
    SEPARATOR: ClassVar[str] = "| --- | --- | --- | --- | --- | --- | --- |"
    CELLS: ClassVar[int] = 7

    def __init__(
        self,
        folder: Path,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the steps of a ticket.

        Args:
            folder (Path): The folder of the ticket.
            text_file (Optional[TextFile]): The reader and writer to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.folder = folder
        self.path = folder / self.FILE_NAME
        self.text_file = text_file if text_file else TextFile()
        self.heading = DocumentHeading()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _lines(self) -> List[str]:
        """Read the lines of the file.

        Returns:
            List[str]: The lines, empty when the file is absent.
        """
        if not self.path.exists():
            self.logger.debug("%s is absent.", self.path)
            return []
        return self.text_file.read(self.path).split(TextFile.LINE_END)

    def _bounds(self, lines: List[str]) -> Optional[List[int]]:
        """Find the bounds of the section.

        Args:
            lines (List[str]): The lines of the file.

        Returns:
            Optional[List[int]]: The index of the heading and of the next ``## `` line or the end, or ``None``.
        """
        found = [index for index, line in enumerate(lines) if self.heading.same(line, self.HEADING)]
        if not found:
            self.logger.debug("No %s section.", self.HEADING)
            return None
        start = found[0]
        end = len(lines)
        for index in range(start + 1, len(lines)):
            if lines[index].startswith("## "):
                end = index
                break
        return [start, end]

    def _unreadable(self) -> SETicketTimingUnreadable:
        """Build the error of a row that cannot be read.

        Returns:
            SETicketTimingUnreadable: The error to raise.
        """
        return SETicketTimingUnreadable(
            f"A row of the steps of {self.path} cannot be read.",
            "Fix the row or remove it, then record the call again.",
        )

    def _cell(self, value: Optional[str]) -> Optional[str]:
        """Read a cell that may be not known.

        Args:
            value (Optional[str]): The cell.

        Returns:
            Optional[str]: The cell, or ``None`` when not known.
        """
        return None if value == self.NOT_KNOWN else value

    def _row(self, row: str) -> AgentStep:
        """Read a row of the table of steps.

        Args:
            row (str): The row.

        Returns:
            AgentStep: The step.

        Raises:
            SETicketTimingUnreadable: If the row cannot be read back into a step.
        """
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        self.logger.debug("Reading a row of %d cells.", len(cells))
        if len(cells) != self.CELLS:
            self.logger.error("Cannot read a row of %d cells in the steps of %s.", len(cells), self.path)
            raise self._unreadable()
        try:
            turns = self._cell(cells[6])
            return AgentStep.model_validate(
                {
                    "call-id": cells[0],
                    "task": cells[1],
                    "agent": cells[2],
                    "provider": self._cell(cells[3]),
                    "model": self._cell(cells[4]),
                    "reasoning": self._cell(cells[5]),
                    "turns": None if turns is None else int(turns),
                }
            )
        except (ValueError, ValidationError, SEInvalidAgentStepException) as error:
            self.logger.error("Cannot read a row of the steps of %s.", self.path)
            raise self._unreadable() from error

    def _provider(self, adapter: AiToolAdapter) -> Optional[str]:
        """Read the provider of an adapter from its catalogue.

        Args:
            adapter (AiToolAdapter): The adapter.

        Returns:
            Optional[str]: The id of the provider, or ``None`` when it has no catalogue or it cannot be read.
        """
        try:
            catalog = adapter.catalog()
        except SECatalogError as error:
            self.logger.warning("The provider is not known: %s.", type(error).__name__)
            return None
        self.logger.debug("Read the catalogue of the adapter.")
        return None if catalog is None else catalog.provider

    def _model(self, adapter: AiToolAdapter, request: AgentRequest) -> Optional[str]:
        """Read the model an adapter runs a request on.

        Args:
            adapter (AiToolAdapter): The adapter.
            request (AgentRequest): The request.

        Returns:
            Optional[str]: The name of the model, or ``None`` when it cannot be read.
        """
        try:
            model = adapter.model_for_tier(request.tier)
        except (SECatalogError, SEAdapterTierUnknown) as error:
            self.logger.warning("The model is not known: %s.", type(error).__name__)
            return None
        self.logger.debug("Read the model of the %s tier.", request.tier.value)
        return model

    ############################
    # Publicly Exposed Methods #
    ############################

    def steps(self) -> List[AgentStep]:
        """Read the steps of the section.

        Returns:
            List[AgentStep]: The steps, in file order, empty when the file or the section is absent.

        Raises:
            SETicketTimingUnreadable: If a row of the table of steps cannot be read back.
        """
        lines = self._lines()
        bounds = self._bounds(lines)
        if bounds is None:
            return []
        rows: List[str] = []
        inside = False
        for line in lines[bounds[0] + 1 : bounds[1]]:
            if line == self.HEADER:
                inside = True
            elif inside and line.startswith("|") and line != self.SEPARATOR:
                rows.append(line)
            elif inside and not line.startswith("|"):
                break
        steps = [self._row(row) for row in rows]
        self.logger.debug("Read %d steps from %s.", len(steps), self.path)
        return steps

    def section(self, steps: Sequence[AgentStep]) -> str:
        """Write the section.

        Args:
            steps (Sequence[AgentStep]): The steps, written in the order given.

        Returns:
            str: The heading and the table of steps, ending with one line feed.
        """
        lines = [self.HEADING, "", self.HEADER, self.SEPARATOR]
        for step in steps:
            values = [step.call_id, step.task, step.agent, step.provider, step.model, step.reasoning, step.turns]
            cells = [self.NOT_KNOWN if value is None else str(value) for value in values]
            lines.append("| " + " | ".join(cells) + " |")
        self.logger.debug("Wrote a section of %d steps.", len(steps))
        return TextFile.LINE_END.join(lines) + TextFile.LINE_END

    def record(self, step: AgentStep) -> bool:
        """Record one step.

        Args:
            step (AgentStep): The step.

        Returns:
            bool: ``False`` when a recorded step has the same call id, and the file is left as it is, else ``True``.

        Raises:
            SETicketTimingUnreadable: If a row already recorded cannot be read back.
        """
        recorded = self.steps()
        if any(known.call_id == step.call_id for known in recorded):
            self.logger.debug("A step with this call id is already recorded in %s.", self.path)
            return False
        if not self.path.exists():
            TicketProgressFile(self.folder).create()
        text = self.section([*recorded, step]).rstrip(TextFile.LINE_END).split(TextFile.LINE_END)
        lines = self._lines()
        bounds = self._bounds(lines)
        if bounds is None:
            while lines and lines[-1] == "":
                lines.pop()
            lines = [*lines, "", *text, ""]
        else:
            after = lines[bounds[1] :]
            lines = [*lines[: bounds[0]], *text, "", *after] if after else [*lines[: bounds[0]], *text, ""]
        self.text_file.write(self.path, TextFile.LINE_END.join(lines))
        self.logger.info("Recorded a step, %d in all, in %s.", len(recorded) + 1, self.path)
        return True

    def step(
        self,
        call: AgentCall,
        request: AgentRequest,
        adapter: AiToolAdapter,
        turns: Optional[int],
    ) -> AgentStep:
        """Build the step of one agent call.

        Args:
            call (AgentCall): The call, which gives the call id, the task and the agent.
            request (AgentRequest): The request of the call, which gives the tier and the reasoning level.
            adapter (AiToolAdapter): The adapter that ran the call, which gives the provider and the model.
            turns (Optional[int]): The turns used, or ``None`` when not known.

        Returns:
            AgentStep: The step, with ``None`` for each value that cannot be read.
        """
        step = AgentStep.model_validate(
            {
                "call-id": call.call_id,
                "task": call.task,
                "agent": call.agent,
                "provider": self._provider(adapter),
                "model": self._model(adapter, request),
                "reasoning": None if request.reasoning is None else request.reasoning.value,
                "turns": turns,
            }
        )
        self.logger.debug("Built a step of the call.")
        return step
