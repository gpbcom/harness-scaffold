from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.module.lifecycle.company.choice.choice import CompanyChoice


class FixedChoice(CompanyChoice):
    """A company choice that answers a fixed pin without a network, and records the pins undone.

    With ``interrupted``, a Ctrl+C comes once the pin is chosen, when its ``extends`` text is asked.
    """

    UNDONE_LINE: ClassVar[str] = "The company pin is undone."

    def __init__(
        self,
        root: Path,
        console: TerminalConsole,
        pin: Optional[PackPin] = None,
        interrupted: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(root, console, logger=logger)
        self.console = console
        self.fixed = pin
        self.interrupted = interrupted
        self.asked = 0
        self.undone: List[PackPin] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def a_pin() -> PackPin:
        return PackPin(
            kind=PackKind.COMPANY,
            name="acme",
            source="https://example.test/acme/harness.git",
            version="1.2.0",
            engine=">=0.4",
            signature="ssh:SHA256:abc",
            hash="sha256:" + "a" * 64,
        )

    def extends(self, pin: PackPin) -> str:
        if self.interrupted:
            raise KeyboardInterrupt
        return super().extends(pin)

    def undo(self, pin: PackPin) -> None:
        self.undone.append(pin)
        self.console.write(self.UNDONE_LINE)

    async def choose(self) -> Optional[PackPin]:
        self.asked += 1
        return self.fixed
