from __future__ import annotations

# Standard library imports
import json
import os
import sys
import time
from pathlib import Path

if __name__ == "__main__":
    marker, address, build, contract, mode, commit = sys.argv[1:]
    Path(marker).write_text(
        json.dumps({"commit": commit, "variable": os.environ.get("HSCAFFOLD_COMMIT"), "folder": os.getcwd()}),
        encoding="utf-8",
    )
    if mode == "fail":
        sys.exit(1)
    description = {"address": address, "build": build}
    if contract != "-":
        description["contract"] = contract
    sys.stdout.write(json.dumps(description) + "\n")
    sys.stdout.flush()
    deadline_s = time.monotonic() + 120
    while time.monotonic() < deadline_s:
        time.sleep(0.1)
