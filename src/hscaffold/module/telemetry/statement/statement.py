from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.telemetry.event.event import TelemetryEvent


class TelemetryStatement(TerminalView[TelemetryEvent]):
    """The statement of what telemetry sends: every field, an example, what is never sent and where it goes.

    Attributes:
        TITLE (ClassVar[str]): The first line of the statement.
        FIELD_LINE (ClassVar[str]): The line of one field, with its name and description.
        EXAMPLE_TITLE (ClassVar[str]): The line that heads the example.
        EXAMPLE_LINE (ClassVar[str]): The line of one value of the example.
        NEVER_SENT (ClassVar[str]): The line that says what is never sent.
        ADDRESS_LINE (ClassVar[str]): The line that gives the collector address.
        NO_ADDRESS (ClassVar[str]): The line used when no collector address is set.
        address (Optional[str]): The collector address, ``None`` when none is set.
        console (TerminalConsole): The console the statement is printed through.
        logger (Logger): The logger of the statement.

    Notes:
        - **The fields are read from ``TelemetryEvent.model_fields``**, never from a second list.
        - The statement writes no file.
    """

    TITLE: ClassVar[str] = "Telemetry sends one anonymous event per command, with these fields only:"
    FIELD_LINE: ClassVar[str] = "  {name}: {description}"
    EXAMPLE_TITLE: ClassVar[str] = "An example of one event:"
    EXAMPLE_LINE: ClassVar[str] = "  {name} = {value}"
    NEVER_SENT: ClassVar[str] = "Never sent: no code, no path, no name and no content of your project."
    ADDRESS_LINE: ClassVar[str] = "Events go to the collector at {address}."
    NO_ADDRESS: ClassVar[str] = "No collector address is set, so nothing is sent yet."

    def __init__(
        self, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the statement.

        Args:
            address (Optional[str]): The collector address, ``None`` when none is set.
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.address = address
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, shown: TelemetryEvent) -> None:
        """Print every field telemetry would send, an example, what is never sent and the address.

        Args:
            shown (TelemetryEvent): The event shown as the example.
        """
        lines: List[str] = [self.TITLE]
        for name, field in TelemetryEvent.model_fields.items():
            lines.append(self.FIELD_LINE.format(name=name, description=field.description or ""))
        lines.append(self.EXAMPLE_TITLE)
        for name in TelemetryEvent.model_fields:
            value = getattr(shown, name)
            lines.append(self.EXAMPLE_LINE.format(name=name, value=getattr(value, "value", value)))
        lines.append(self.NEVER_SENT)
        lines.append(self.ADDRESS_LINE.format(address=self.address) if self.address else self.NO_ADDRESS)
        for line in lines:
            self.console.write(line)
        self.logger.info("Showed the %d fields of the telemetry event.", len(TelemetryEvent.model_fields))
