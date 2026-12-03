from __future__ import annotations

# Standard library imports
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.contracts.contract_lifecycle import ContractLifecycle

TICKET = "T9.01"
GIT_ENV: Dict[str, str] = {
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}
WORKING_ROLES: List[str] = ["Test Engineer", "Backend Engineer", "Frontend Engineer"]
REVIEWER = "Code Reviewer"
FILES: Dict[str, str] = {
    "Test Engineer": "tests/a.py",
    "Backend Engineer": "backend/a.py",
    "Frontend Engineer": "frontend/a.ts",
}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def script_path() -> Path:
    return repo_root() / ".claude" / "scripts" / "team" / "worker_worktrees.py"


def environment() -> Dict[str, str]:
    return {**os.environ, **GIT_ENV}


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8", env=environment()
    )
    return result.stdout.strip()


def slug(role: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", role.lower()).strip("-")


def run(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script_path()), *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=environment(),
        timeout=120,
    )


def start(main: Path, contract: Path) -> subprocess.CompletedProcess[str]:
    return run(main, "start", "--ticket", TICKET, "--contract", str(contract))


def start_json(main: Path, contract: Path) -> Dict[str, JsonValue]:
    result = start(main, contract)
    assert result.returncode == 0, result.stderr
    loaded: Dict[str, JsonValue] = json.loads(result.stdout)
    return loaded


def make_main(base: Path) -> Path:
    """Create the main checkout on ``develop`` with one commit, the starting commit."""
    main = base / "main"
    main.mkdir()
    git(main, "init", "-b", "develop")
    (main / "a.txt").write_text("a\n", encoding="utf-8")
    git(main, "add", "-A")
    git(main, "commit", "-m", "initial")
    return main


def add_commit(main: Path) -> str:
    """Commit again on the main checkout and return the new head."""
    (main / "b.txt").write_text("b\n", encoding="utf-8")
    git(main, "add", "-A")
    git(main, "commit", "-m", "newer")
    return git(main, "rev-parse", "HEAD")


def lifecycle_digest(contract: Dict[str, JsonValue]) -> str:
    digest: str = ContractLifecycle().digest(contract)
    return digest


def a_contract(starting_commit: str, state: str = "Approved") -> Dict[str, JsonValue]:
    """Return a contract in the format of T1.07: three roles with tasks, and a Code Reviewer with none."""
    tasks: List[JsonValue] = []
    for index, role in enumerate(WORKING_ROLES, start=1):
        tasks.append(
            {
                "id": f"K0{index}",
                "title": f"Work of {role}",
                "role": role,
                "depends_on": [] if index == 1 else ["K01"],
                "files": [FILES[role]],
                "check": "pytest tests/a",
                "failing_test": index == 1,
            }
        )
    ownership: Dict[str, JsonValue] = {role: [FILES[role]] for role in WORKING_ROLES}
    ownership[REVIEWER] = []
    contract: Dict[str, JsonValue] = {
        "ticket": TICKET,
        "kind": "feature",
        "study_note": {"pages": ["docs/specs/f25.md"], "files": ["backend/a.py"]},
        "starting_commit": starting_commit,
        "base_branch": "develop",
        "acceptance_criteria": [{"id": "C1", "text": "A works.", "check": "pytest tests/a", "tasks": ["K01", "K02"]}],
        "shared_contracts": [],
        "file_ownership": ownership,
        "tasks": tasks,
        "required_checks": ["pytest tests/a"],
        "handoff_evidence": ["commits", "changed files", "checks with exit codes", "blockers"],
        "flags": [],
        "version": 1,
        "state": state,
        "proposed_on": None,
        "approval": None,
        "owner": "architect-1",
        "history": [],
        "audit": [],
    }
    if state == "Approved":
        contract["approval"] = {
            "by": "maintainer-1",
            "version": 1,
            "starting_commit": starting_commit,
            "digest": lifecycle_digest(contract),
            "on": "2026-11-28T10:00:00Z",
        }
    return contract


def write_contract(base: Path, contract: Dict[str, JsonValue]) -> Path:
    path = base / "contract.json"
    path.write_text(json.dumps(contract, indent=2) + "\n", encoding="utf-8")
    return path
