"""Stand in for the project's ``qa.build-environment`` command: ``<mode> <commit>``, run in the project folder."""

from __future__ import annotations

# Standard library imports
import json
import os
import sys
import time
from pathlib import Path

if __name__ == "__main__":
    mode = sys.argv[1]
    commit = sys.argv[-1]
    folder = Path.cwd()
    (folder / "started").write_text("started", encoding="utf-8")
    (folder / "argument").write_text(commit, encoding="utf-8")
    (folder / "commit").write_text(os.environ.get("HSCAFFOLD_COMMIT", ""), encoding="utf-8")
    if mode == "fail":
        sys.exit(1)
    print("Building the environment noise-secret-4471.", flush=True)
    print('{"status": "starting"}', flush=True)
    if mode == "noise":
        sys.exit(0)
    if mode == "refused":
        print(json.dumps({"address": "http://127.0.0.1:8080"}), flush=True)
        sys.exit(0)
    if mode != "hang":
        print(json.dumps({"address": "http://127.0.0.1:8080", "build": f"build-{commit}"}), flush=True)
    if mode == "once":
        sys.exit(0)
    if mode == "flood":
        for _ in range(20000):
            print("x" * 100)
        sys.stdout.flush()
        (folder / "flooded").write_text("flooded", encoding="utf-8")
    # The lifetime is bounded, so that a failed test never leaves a process behind for long.
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        with (folder / "heartbeat").open("a", encoding="utf-8") as handle:
            handle.write(".")
        time.sleep(0.05)
