from __future__ import annotations

# Standard library imports
import json
import os
import shutil
import sys
from pathlib import Path

if __name__ == "__main__":
    arguments = sys.argv[1:]
    log = os.environ.get("HSCAFFOLD_STAND_IN_LOG")
    if log:
        with open(log, "a", encoding="utf-8") as log_file:
            log_file.write(json.dumps(arguments) + "\n")
    if arguments[:1] == ["network"]:
        if arguments[1:2] == ["inspect"]:
            gateway = os.environ.get("HSCAFFOLD_STAND_IN_GATEWAY", "127.0.0.1")
            print(json.dumps([{"IPAM": {"Config": [{"Subnet": "172.30.0.0/16", "Gateway": gateway}]}}]))
        sys.exit(int(os.environ.get("HSCAFFOLD_STAND_IN_NETWORK_EXIT", "0")) if arguments[1:2] == ["create"] else 0)
    output = None
    for index, argument in enumerate(arguments):
        if argument == "--volume" and index + 1 < len(arguments) and arguments[index + 1].endswith(":/out"):
            output = Path(arguments[index + 1][: -len(":/out")])
    if output is not None:
        output.mkdir(parents=True, exist_ok=True)
        (output / "arguments.json").write_text(json.dumps(arguments), encoding="utf-8")
        (output / "environment.json").write_text(json.dumps(sorted(os.environ)), encoding="utf-8")
        copied = os.environ.get("HSCAFFOLD_STAND_IN_COPY")
        if copied:
            shutil.copy(copied, output)
    sys.exit(int(os.environ.get("HSCAFFOLD_STAND_IN_EXIT", "0")))
