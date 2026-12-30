"""A stand-in program for the command sink, run with ``sys.executable``.

Arguments: the file to append to, then, in any place, an optional ``--exit`` code and ``--sleep-s`` seconds. Every other
argument is appended to the file as one JSON line before the program sleeps. Once it has slept to the end, it writes a
file of the same name ending ``.done``, so that a test can tell a killed program from one that ran to its end.
"""

from __future__ import annotations

# Standard library imports
import json
import sys
import time
from pathlib import Path

if __name__ == "__main__":
    record = Path(sys.argv[1])
    arguments = sys.argv[2:]
    options = {"--exit": "0", "--sleep-s": "0"}
    for name in options:
        if name in arguments:
            position = arguments.index(name)
            options[name] = arguments[position + 1]
            del arguments[position : position + 2]
    with record.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(arguments) + "\n")
    print("stand-in-standard-output", flush=True)
    print("stand-in-standard-error", file=sys.stderr, flush=True)
    time.sleep(float(options["--sleep-s"]))
    record.with_suffix(".done").write_text("done", encoding="utf-8")
    sys.exit(int(options["--exit"]))
