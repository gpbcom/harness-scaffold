from __future__ import annotations

# Standard library imports
import argparse
import sys
from logging import Logger
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import yaml

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.layout.paths.ticket_documents_rewriter import TicketDocumentsRewriter


class RewriteTicketDocumentsCommand(HarnessCommand):
    """The command ``rewrite_ticket_documents.py``: the documents of the done tickets follow the moved paths.

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        Usage: ``rewrite_ticket_documents.py --moves <yaml> --ticket <ID> [--ticket <ID> ...] [--root <root>]
        [--check]``.

        The moves file is YAML with one mapping ``moves:`` of old path or dotted module to new one. The command
        prints each file it rewrote and exits 0. With ``--check`` it rewrites nothing, prints each file that would
        change and exits 1 when any would. An unreadable or malformed moves file exits 2, as does a usage error.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Build the parser of the command line.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        parser = argparse.ArgumentParser(
            prog="rewrite_ticket_documents.py",
            description="Rewrite the documents of tickets so that they name the moved paths.",
        )
        parser.add_argument("--moves", required=True, help="YAML file with a mapping `moves:` of old to new names.")
        parser.add_argument("--ticket", action="append", required=True, help="A ticket ID, repeatable.")
        parser.add_argument("--root", default=str(self.REPOSITORY), help="The repository's root.")
        parser.add_argument("--check", action="store_true", help="Rewrite nothing, list what would change.")
        self.logger.debug("Built the parser of the command line.")
        return parser

    def _read_moves(self, path: Path) -> Optional[Dict[str, str]]:
        """Read a moves file.

        Args:
            path (Path): The file.

        Returns:
            Optional[Dict[str, str]]: The moves, or ``None`` after a message on stderr when the file is unusable.
        """
        try:
            document = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.warning("The moves file %s cannot be read: %s.", path, type(error).__name__)
            sys.stderr.write(f"Cannot read the moves file {path}.\n")
            return None
        moves = document.get("moves") if isinstance(document, dict) else None
        if not isinstance(moves, dict) or not all(
            isinstance(key, str) and isinstance(value, str) for key, value in moves.items()
        ):
            self.logger.warning("The moves file %s holds no mapping of names to names.", path)
            sys.stderr.write(f"The moves file {path} must hold a mapping `moves:` of names to names.\n")
            return None
        return moves

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Rewrite, or check, the documents of the tickets.

        Args:
            argv (List[str]): The arguments of the command line, without the program name.

        Returns:
            int: 0 when done or nothing would change, 1 when ``--check`` finds a change, 2 on a usage error or a bad
            moves file.
        """
        try:
            options = self._parser().parse_args(argv)
        except SystemExit as error:
            return error.code if isinstance(error.code, int) else 2
        moves = self._read_moves(Path(options.moves))
        if moves is None:
            return 2
        rewriter = TicketDocumentsRewriter(Path(options.root), moves, self.logger)
        changed: List[str] = []
        for ticket in options.ticket:
            changed.extend(rewriter.would_change(ticket) if options.check else rewriter.rewrite_ticket(ticket))
        for relative in changed:
            sys.stdout.write(f"{relative}\n")
        self.logger.debug("%d documents listed.", len(changed))
        return 1 if options.check and changed else 0
