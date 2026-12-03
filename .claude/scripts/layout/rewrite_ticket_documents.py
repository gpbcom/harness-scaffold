#!/usr/bin/env python3
from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bootstrap_harness.layout.commands.rewrite_ticket_documents_command import RewriteTicketDocumentsCommand

    sys.exit(RewriteTicketDocumentsCommand().main(sys.argv[1:]))
