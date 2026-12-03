#!/usr/bin/env python3
from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
    from bootstrap_harness.hooks.commands.session.sync_branches_command import SyncBranchesCommand

    sys.exit(SyncBranchesCommand().main(sys.argv[1:]))
