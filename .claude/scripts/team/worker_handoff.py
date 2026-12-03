from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bootstrap_harness.team.commands.worker_handoff_command import WorkerHandoffCommand

    sys.exit(WorkerHandoffCommand().main(sys.argv[1:]))
