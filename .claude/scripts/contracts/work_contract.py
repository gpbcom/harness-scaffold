from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bootstrap_harness.contracts.commands.work_contract_command import WorkContractCommand

    sys.exit(WorkContractCommand().main(sys.argv[1:]))
