from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import JsonValue


class StandInGhCli:
    """An executable ``gh`` that answers the calls of the rebase job from a state file and logs every one."""

    EXECUTABLE: ClassVar[str] = "gh"
    STATE_FILE: ClassVar[str] = "state.json"
    LOG_FILE: ClassVar[str] = "calls.jsonl"
    SCRIPT: ClassVar[str] = """
import json
import re
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
arguments = sys.argv[1:]
with (folder / "calls.jsonl").open("a", encoding="utf-8") as log:
    log.write(json.dumps(arguments) + "\\n")
pulls = json.loads((folder / "state.json").read_text(encoding="utf-8"))
by_number = {str(pull["number"]): pull for pull in pulls}
words = list(arguments)
if "--jq" in words:
    position = words.index("--jq")
    del words[position : position + 2]

if words[:2] == ["pr", "list"]:
    options = dict(zip(words[2::2], words[3::2]))
    if (
        len(words) == 12
        and sorted(options) == ["--base", "--json", "--limit", "--repo", "--state"]
        and options["--state"] == "open"
        and options["--json"] == "number,headRefOid,mergeable"
    ):
        for pull in pulls:
            print(pull["number"], pull["sha"], pull["mergeable"])
        sys.exit(0)
elif words[:1] == ["api"] and len(words) == 2:
    found = re.fullmatch(r"repos/[^/]+/[^/]+/compare/.+[.]{3}(.+)", words[1])
    for pull in pulls:
        if found and pull["sha"] == found.group(1):
            print(pull["behind_by"])
            sys.exit(0)
elif words[:2] == ["pr", "update-branch"] and len(words) == 6:
    if words[2] in by_number and words[3] == "--repo" and words[5] == "--rebase":
        sys.exit(1 if by_number[words[2]]["update_fails"] else 0)
elif words[:2] == ["pr", "comment"] and len(words) == 7:
    if words[2] in by_number and words[3] == "--repo" and words[5] == "--body":
        sys.exit(0)

print("The stand-in gh does not know this call.", file=sys.stderr)
sys.exit(2)
"""

    def __init__(self, folder: Path, pulls: List[Dict[str, JsonValue]]) -> None:
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        (folder / self.STATE_FILE).write_text(json.dumps(pulls), encoding="utf-8")
        executable = folder / self.EXECUTABLE
        executable.write_text(f"#!{sys.executable}\n{self.SCRIPT}", encoding="utf-8")
        executable.chmod(0o755)

    ############################
    # Publicly Exposed Methods #
    ############################

    def calls(self) -> List[List[str]]:
        log = self.folder / self.LOG_FILE
        if not log.is_file():
            return []
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
