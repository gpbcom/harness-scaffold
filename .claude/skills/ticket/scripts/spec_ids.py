from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
    from bootstrap_harness.specs.commands.spec_ids_command import SpecIdsCommand

    sys.exit(SpecIdsCommand().main(sys.argv[1:]))
