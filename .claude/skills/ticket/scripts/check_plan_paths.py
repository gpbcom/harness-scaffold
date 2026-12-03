from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
    from bootstrap_harness.plans.commands.check_plan_paths_command import CheckPlanPathsCommand

    sys.exit(CheckPlanPathsCommand().main(sys.argv[1:]))
