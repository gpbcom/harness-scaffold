from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, cast

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.ci.close_done.closing import Closing

REPO = "gpbcom/harness-scaffold"
FAKE_GH = r"""#!/usr/bin/env python3
# A stand-in for gh over a small GitHub kept in world.json: issues, parents, milestones, pull requests.
# With "lagging", every count and list reads the states the issues had before this run, as GitHub's own counts lag
# behind its writes; only an issue's own state is fresh.
import json, sys
from pathlib import Path

here = Path(__file__).resolve().parent
world = json.loads((here / "world.json").read_text())
args = sys.argv[1:]
with (here / "calls.jsonl").open("a") as log:
    log.write(json.dumps(args) + "\n")
fields = {}
for flag, value in zip(args, args[1:]):
    if flag in ("-f", "-F") and "=" in value:
        key, _, raw = value.partition("=")
        fields[key] = raw
issues = world["issues"]
before = world.setdefault("before", {n: i["state"] for n, i in issues.items()})

def counted(number):
    return before[number] if world.get("lagging") else issues[number]["state"]

def save():
    (here / "world.json").write_text(json.dumps(world))

save()
if args[:2] == ["api", "graphql"]:
    number = fields["number"]
    query = fields["query"]
    if "pullRequest(" in query:
        pr = world["prs"][number]
        node = {"merged": pr["merged"], "body": pr["body"],
                "closingIssuesReferences": {"nodes": [{"number": n} for n in pr["closing"]]}}
        print(json.dumps({"data": {"repository": {"pullRequest": node}}}))
    elif "subIssues(" in query:
        mine = [n for n, i in issues.items() if str(i.get("parent")) == number]
        children = [{"number": int(n), "state": counted(n)} for n in mine]
        node = {"number": int(number), "state": issues[number]["state"],
                "subIssues": {"totalCount": len(children), "nodes": children}}
        print(json.dumps({"data": {"repository": {"issue": node}}}))
    else:
        issue = issues[number]
        parent = None
        if issue.get("parent"):
            parent = {"number": issue["parent"], "state": issues[str(issue["parent"])]["state"]}
        milestone = {"number": issue["milestone"]} if issue.get("milestone") else None
        node = {"number": int(number), "state": issue["state"], "milestone": milestone, "parent": parent}
        print(json.dumps({"data": {"repository": {"issue": node}}}))
elif "-X" in args and "PATCH" in args:
    path = next(a for a in args if a.startswith("repos/"))
    kind, number = path.split("/")[-2:]
    if kind == "issues":
        issues[number]["state"] = "CLOSED"
    else:
        world["milestones"][number]["state"] = "closed"
    save()
elif args[0] == "api" and "/issues?milestone=" in args[1]:
    number = args[1].split("milestone=")[1].split("&")[0]
    for n, i in issues.items():
        if str(i.get("milestone")) == number and counted(n) == "OPEN":
            print(n)
elif args[0] == "api" and "/milestones/" in args[1]:
    number = args[1].split("/")[-1]
    milestone = world["milestones"][number]
    print(json.dumps({"number": int(number), "title": milestone["title"], "state": milestone["state"]}))
else:
    print("unexpected gh call: " + " ".join(args), file=sys.stderr)
    sys.exit(2)
"""


def issue(state: str = "OPEN", parent: Optional[int] = None, milestone: Optional[int] = 1) -> Dict[str, JsonValue]:
    return {"state": state, "parent": parent, "milestone": milestone}


def phase_world() -> Dict[str, JsonValue]:
    """Return a phase #1 with two epics: #10 holding tickets #100 and #101, #20 holding ticket #200 already closed."""
    issues: Dict[str, JsonValue] = {
        "1": issue(),
        "10": issue(parent=1),
        "20": issue(parent=1),
        "100": issue(parent=10),
        "101": issue(parent=10),
        "200": issue(state="CLOSED", parent=20),
        "300": issue(milestone=2),
    }
    milestones: Dict[str, JsonValue] = {"1": {"title": "P0: Foundations", "state": "open"}}
    milestones["2"] = {"title": "P1: DevOps agents", "state": "open"}
    return {"issues": issues, "milestones": milestones, "prs": {}}


def closed(world: Dict[str, JsonValue], *numbers: int) -> None:
    """Mark these issues closed in ``world``, as earlier merges left them."""
    issues = cast(Dict[str, Dict[str, JsonValue]], world["issues"])
    for number in numbers:
        issues[str(number)]["state"] = "CLOSED"


def pull_request(
    world: Dict[str, JsonValue], number: int, closing: List[int], body: str = "", merged: bool = True
) -> None:
    prs = cast(Dict[str, JsonValue], world["prs"])
    prs[str(number)] = {"merged": merged, "body": body, "closing": cast(List[JsonValue], closing)}


def run_close_done(tmp_path: Path, world: Dict[str, JsonValue], *args: str) -> Closing:
    """Run ``close_done.py`` with the stand-in gh over ``world``, and return what it left."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    gh = bin_dir / "gh"
    gh.write_text(FAKE_GH, encoding="utf-8")
    gh.chmod(0o755)
    fresh = {key: value for key, value in world.items() if key != "before"}
    (bin_dir / "world.json").write_text(json.dumps(fresh), encoding="utf-8")
    (bin_dir / "calls.jsonl").write_text("", encoding="utf-8")
    script = Path(__file__).resolve().parents[3] / ".github" / "scripts" / "releases" / "close_done.py"
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
    result = subprocess.run(
        [sys.executable, str(script), "--repo", REPO, *args], env=env, capture_output=True, text=True, check=False
    )
    after = cast(Dict[str, JsonValue], json.loads((bin_dir / "world.json").read_text(encoding="utf-8")))
    lines = (bin_dir / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    return Closing(result, after, [cast(List[str], json.loads(line)) for line in lines])
