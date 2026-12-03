from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bootstrap_harness.team.commands.worker_worktrees_command import WorkerWorktreesCommand

    sys.exit(WorkerWorktreesCommand().main(sys.argv[1:]))
