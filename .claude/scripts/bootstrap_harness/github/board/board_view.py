from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.github.board.board_printer import BoardPrinter
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText


class BoardView:
    """The board as the person reads it in the terminal: counts per phase, then the tickets that move.

    Attributes:
        config (BoardConfig): Where the board lives.
        printer (BoardPrinter): Where the lines go.
        text (TicketText): The reading of ticket IDs.
        logger (Logger): Logger instance.

    Notes:
        It reads only the local cache ``.git/erp/board.json``: it never calls GitHub, and runs without a roadmap.
    """

    def __init__(
        self,
        config: Optional[BoardConfig] = None,
        printer: Optional[BoardPrinter] = None,
        text: Optional[TicketText] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the view.

        Args:
            config (Optional[BoardConfig]): Where the board lives. Defaults to the environment's repository.
            printer (Optional[BoardPrinter]): Where the lines go.
            text (Optional[TicketText]): The reading of ticket IDs.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.config = config if config else BoardConfig()
        self.printer = printer if printer else BoardPrinter()
        self.text = text if text else TicketText()

    ############################
    # Publicly Exposed Methods #
    ############################

    def show(self, include_all: bool) -> None:
        """Print the board from the local cache: counts per phase, then the tickets that move.

        Args:
            include_all (bool): Whether to list every column, the Backlog and the Done ones included.

        Raises:
            SystemExit: When the board has no cache yet.
        """
        key, statuses = self.text.key, self.config.STATUSES
        if not self.config.cache.is_file():
            self.logger.error("The board has no cache yet.")
            raise SystemExit("No board cache yet: run python3 .claude/scripts/github/board.py sync")
        cache = json.loads(self.config.cache.read_text(encoding="utf-8"))
        status, numbers, titles = cache["status"], cache["numbers"], cache["titles"]
        tickets = sorted([t for t in status if re.match(r"^T\d+\.\d+$", t)], key=key)
        self.printer.out(f"🗂️  {self.config.project_title} · {cache['project']} · updated {cache['updated']}")
        self.printer.out("       " + "".join(f"{s[1]:<14}" for s in statuses))
        for phase in sorted({key(t)[0] for t in tickets}):
            mine = [t for t in tickets if key(t)[0] == phase]
            counts = [sum(1 for t in mine if status[t] == s[0]) for s in statuses]
            bar = "".join(f"{(str(c) if c else '·'):<14}" for c in counts)
            self.printer.out(f"  {f'P{phase}':<4} {bar}")
        for column, name, _, _ in statuses if include_all else statuses[1:5]:
            moving = [t for t in tickets if status[t] == column]
            if moving:
                self.printer.out(f"\n{name} ({len(moving)})")
                for t in moving[:40]:
                    self.printer.out(f"   #{numbers.get(t, '?'):<4} {t:<6} {titles.get(t, '')[:80]}")
