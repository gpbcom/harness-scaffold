from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, cast

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.ci.workflows.helpers import runs

REPO = "gpbcom/harness-scaffold"
HEAD_SHA = "a" * 40
MERGE_SHA = "b" * 40
GITHUB_TOKEN = "github-token"
RELEASE_TOKEN = "release-token"
FAKE_GH = r'''#!/usr/bin/env python3
"""A stand-in for gh: answers from scenario.json, applies --jq with jq, and logs every call."""
import json, os, subprocess, sys
from pathlib import Path

here = Path(__file__).resolve().parent
scenario = json.loads((here / "scenario.json").read_text())
args = sys.argv[1:]
with (here / "calls.jsonl").open("a") as log:
    log.write(json.dumps({"argv": args, "token": os.environ.get("GH_TOKEN", "")}) + "\n")
query = args[args.index("--jq") + 1] if "--jq" in args else None
text = " ".join(args)
counter = here / "failed.json"
failed = json.loads(counter.read_text()) if counter.is_file() else {}
for words, count in scenario.get("failures", {}).items():
    if args[: len(words.split())] == words.split() and failed.get(words, 0) < count:
        failed[words] = failed.get(words, 0) + 1
        counter.write_text(json.dumps(failed))
        print("GraphQL: Something went wrong while executing your query.", file=sys.stderr)
        sys.exit(1)

def answer(value):
    if query is None:
        print(value if isinstance(value, str) else json.dumps(value))
        return
    out = subprocess.run(["jq", "-r", query], input=json.dumps(value), capture_output=True, text=True, env=os.environ)
    sys.stdout.write(out.stdout)
    sys.exit(out.returncode)

if args[:2] == ["pr", "list"]:
    answer(scenario["open_after"] if "--json number" in text and "baseRefName" not in text else scenario["prs"])
elif "check-runs" in text:
    runs = scenario.get("check_runs") or [
        {"id": i, "name": n, "app": {"id": 15368}, "status": "completed", "conclusion": c}
        for i, (n, c) in enumerate(scenario["checks"].items(), start=1)
    ]
    answer({"check_runs": runs})
elif "/statuses" in text:
    answer(scenario.get("statuses", []))
elif "/files" in text:
    answer([{"filename": f} for f in scenario["files"]])
elif text.startswith("api repos/") and "/labels" in text and "-X" not in args:
    answer([{"name": n} for n in scenario.get("labels", [])])
elif "git/ref/heads/" in text and "-X" not in args:
    if scenario.get("branch_gone"):
        print("gh: Not Found (HTTP 404)", file=sys.stderr)
        sys.exit(1)
    answer({"object": {"sha": scenario["ref_sha"]}})
elif "/contents/" in text:
    answer("# Harness-Scaffold notes from the repository")
elif args[:2] == ["api", "graphql"]:
    if "pullRequest(" in text:
        linked = {"nodes": [{"number": n} for n in scenario.get("closing", [])]}
        node = {"merged": True, "body": "", "closingIssuesReferences": linked}
        answer({"data": {"repository": {"pullRequest": node}}})
    else:
        number = int(args[args.index("-F") + 1].split("=", 1)[1])
        issue = {"number": number, "state": "OPEN", "milestone": None, "parent": None}
        answer({"data": {"repository": {"issue": issue}}})
elif args[:2] == ["pr", "view"]:
    pull = {"mergeCommit": {"oid": scenario["merge_sha"]}, "title": scenario["title"]}
    answer({**pull, "state": scenario.get("state", "OPEN")})
'''


def scenario(
    head: str,
    base: str,
    files: List[str],
    checks: Dict[str, str],
    ref_sha: str = HEAD_SHA,
    title: str = "T0.10: Dev cell observability",
    is_draft: bool = False,
) -> Dict[str, JsonValue]:
    pull_request: Dict[str, JsonValue] = {
        "number": 12,
        "baseRefName": base,
        "headRefOid": HEAD_SHA,
        "labels": [{"name": "automerge"}],
    }
    if is_draft:
        pull_request["isDraft"] = True
    return {
        "head": head,
        "prs": [pull_request],
        "checks": cast(Dict[str, JsonValue], checks),
        "files": cast(List[JsonValue], files),
        "ref_sha": ref_sha,
        "merge_sha": MERGE_SHA,
        "title": title,
        "open_after": [],
    }


def check_run(
    run_id: int, name: str, conclusion: Optional[str], status: str = "completed", app_id: int = 15368
) -> Dict[str, JsonValue]:
    """Return one check run as the REST API lists it: ``conclusion`` is ``None`` until the run completes."""
    return {"id": run_id, "name": name, "app": {"id": app_id}, "status": status, "conclusion": conclusion}


def commit_status(status_id: int, context: str, state: str) -> Dict[str, JsonValue]:
    """Return one commit status as the REST API lists it."""
    return {"id": status_id, "context": context, "state": state}


def run_automerge(
    tmp_path: Path, case: Dict[str, JsonValue], release_token: str = RELEASE_TOKEN, returncode: int = 0
) -> List[Dict[str, JsonValue]]:
    """Run the merge step of automerge.yml with bash and the fake gh, and return the gh calls it made.

    Notes:
        - ``case["failures"]`` maps the first words of a gh call to how many times it fails first, as GitHub's API
          does for a moment; ``RETRY_WAIT_S`` is 0, so a retry does not wait.
    """
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    gh = bin_dir / "gh"
    gh.write_text(FAKE_GH, encoding="utf-8")
    gh.chmod(0o755)
    (bin_dir / "scenario.json").write_text(json.dumps(case), encoding="utf-8")
    env = {
        **os.environ,
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "GH_TOKEN": GITHUB_TOKEN,
        "RELEASE_TOKEN": release_token,
        "REPO": REPO,
        "HEAD_BRANCH": str(case["head"]),
        "HEAD_SHA": HEAD_SHA,
        "RUNNER_TEMP": str(tmp_path),
        "GITHUB_WORKSPACE": str(Path(__file__).resolve().parents[3]),
        "RETRY_WAIT_S": "0",
    }
    result = subprocess.run(
        ["bash", "-e", "-c", runs("automerge.yml", "merge")], env=env, capture_output=True, text=True, check=False
    )
    assert result.returncode == returncode, result.stdout + result.stderr
    log = bin_dir / "calls.jsonl"
    lines = log.read_text(encoding="utf-8").splitlines() if log.is_file() else []
    return [cast(Dict[str, JsonValue], json.loads(line)) for line in lines]


def calls_to(calls: List[Dict[str, JsonValue]], *words: str) -> List[Dict[str, JsonValue]]:
    """Return the gh calls whose arguments start with ``words``."""
    return [call for call in calls if cast(List[str], call["argv"])[: len(words)] == list(words)]


def argv(call: Dict[str, JsonValue]) -> str:
    return " ".join(cast(List[str], call["argv"]))
