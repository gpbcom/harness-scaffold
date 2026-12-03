from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
    from bootstrap_harness.tickets.commands.check_ticket_command import CheckTicketCommand

    sys.exit(CheckTicketCommand().main(sys.argv[1:]))
