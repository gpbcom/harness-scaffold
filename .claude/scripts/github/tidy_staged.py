#!/usr/bin/env python3
from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bootstrap_harness.github.staged.commands.tidy_staged_command import TidyStagedCommand

    sys.exit(TidyStagedCommand().main(sys.argv[1:]))
