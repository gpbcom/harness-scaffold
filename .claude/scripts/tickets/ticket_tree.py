#!/usr/bin/env python3
from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bootstrap_harness.tickets.tree.commands.ticket_tree_command import TicketTreeCommand

    sys.exit(TicketTreeCommand().main(sys.argv[1:]))
