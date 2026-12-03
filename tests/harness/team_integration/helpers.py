from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.contracts.contract_lifecycle import ContractLifecycle
from tests.harness.ticket_tree.helpers import GIT_ENV, environment, git, script_path

NOW = "2026-11-28T10:00:00Z"
LATER = "2026-11-29T10:00:00Z"
MAINTAINER = "maintainer-1"
CONTRACTS = Path(__file__).resolve().parents[3] / ".claude" / "scripts" / "contracts"
TICKET = "T9.01"
BASE = "develop"
INTEGRATION_BRANCH = "feature/team-T9.01-integration"
TEST_ENGINEER = "Test Engineer"
BACKEND_ENGINEER = "Backend Engineer"
FRONTEND_ENGINEER = "Frontend Engineer"
SHARED_FILE = "shared.txt"
SHARED_CONTENT = "a\nb\nc\n"
ROLE_BRANCHES: Dict[str, str] = {
    TEST_ENGINEER: "role/test",
    BACKEND_ENGINEER: "role/backend",
    FRONTEND_ENGINEER: "role/frontend",
}

__all__ = [
    "BACKEND_ENGINEER",
    "BASE",
    "FRONTEND_ENGINEER",
    "GIT_ENV",
    "INTEGRATION_BRANCH",
    "ROLE_BRANCHES",
    "SHARED_FILE",
    "TEST_ENGINEER",
    "TICKET",
    "conflict_record",
    "conflicting_roles",
    "environment",
    "git",
    "integrate",
    "integration_record",
    "make_repo",
    "read_json",
    "role_commits",
    "three_roles",
    "worktree_paths",
    "write_contract",
    "write_handoff",
]


def make_repo(base: Path) -> Path:
    """Create a repository on ``develop`` with one commit holding ``shared.txt``, and return its path."""
    main = base / "main"
    main.mkdir()
    git(main, "init", "-b", BASE)
    (main / SHARED_FILE).write_text(SHARED_CONTENT, encoding="utf-8")
    git(main, "add", "-A")
    git(main, "commit", "-m", "initial")
    return main


def role_commits(main: Path, branch: str, start: str, commits: List[Tuple[str, Dict[str, str]]]) -> List[str]:
    """Create ``branch`` from ``start`` in a temporary worktree and return the shas of its commits in order."""
    holder = main.parent / f"role-{branch.replace('/', '-')}"
    git(main, "worktree", "add", "-b", branch, str(holder), start)
    shas: List[str] = []
    try:
        for message, files in commits:
            for name, content in files.items():
                (holder / name).write_text(content, encoding="utf-8")
            git(holder, "add", "-A")
            git(holder, "commit", "-m", message)
            shas.append(git(holder, "rev-parse", "HEAD"))
    finally:
        git(main, "worktree", "remove", "--force", str(holder))
    return shas


def lifecycle() -> ContractLifecycle:
    """Return the contract lifecycle of T1.07, as ``tests/harness/worker_contract/helpers.py`` does."""
    return ContractLifecycle()


def a_draft(
    starting_commit: str, tasks: List[Dict[str, JsonValue]], required_checks: List[str], version: int
) -> Dict[str, JsonValue]:
    """Build a complete Draft work contract (E-F25-19) that the lifecycle accepts."""
    ids: List[JsonValue] = [task["id"] for task in tasks]
    roles = sorted({str(task["role"]) for task in tasks})
    return {
        "ticket": TICKET,
        "kind": "feature",
        "study_note": {"pages": ["docs/specs/f25.md"], "files": []},
        "starting_commit": starting_commit,
        "base_branch": BASE,
        "acceptance_criteria": [{"id": "C1", "text": "It works.", "check": "true", "tasks": ids}],
        "shared_contracts": [],
        "file_ownership": {role: [] for role in roles},
        "tasks": tasks,
        "required_checks": list(required_checks),
        "handoff_evidence": ["commits", "changed files", "checks with exit codes", "blockers"],
        "flags": [],
        "version": version,
        "state": "Draft",
        "proposed_on": None,
        "approval": None,
        "owner": "architect-1",
        "history": [],
        "audit": [],
    }


def write_contract(
    folder: Path,
    starting_commit: str,
    tasks: List[Dict[str, JsonValue]],
    required_checks: List[str],
    version: int = 1,
    state: str = "Approved",
    checked: bool = True,
) -> Path:
    """Write a work contract (E-F25-19) and return its path.

    An Approved or Proposed contract goes through ``ContractLifecycle`` (``propose`` then a maintainer's ``decide``),
    so that its approval record holds the version and the digest. With ``checked`` false, the approval is stamped with
    the lifecycle's digest without the contract check, for a contract that the check itself refuses (a cycle).
    """
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "contract.json"
    module = lifecycle()
    contract = a_draft(starting_commit, tasks, required_checks, version)
    if state in ("Approved", "Proposed") and checked:
        contract = module.propose(contract, NOW)
        if state == "Approved":
            decision = {
                "action": "approve",
                "actor": MAINTAINER,
                "actor_is_maintainer": True,
                "actor_is_agent": False,
                "version": version,
                "comment": "Looks right.",
                "subject": "",
                "ticket_labels": [],
                "ticket_status": "Ready",
            }
            result = module.decide(contract, decision, LATER)
            assert result["result"] == "applied", result["reasons"]
            contract = result["contract"]
    elif state == "Approved":
        contract["state"] = "Approved"
        contract["approval"] = {"by": MAINTAINER, "version": version, "digest": module.digest(contract), "on": LATER}
    else:
        contract["state"] = state
    path.write_text(json.dumps(contract, indent=2), encoding="utf-8")
    return path


def write_handoff(
    folder: Path,
    role: str,
    branch: str,
    starting_commit: str,
    commits: List[str],
    state: str = "Accepted",
    version: int = 1,
) -> Path:
    """Write a worker handoff (E-F25-21) and return its path."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"handoff-{role.replace(' ', '-').lower()}.json"
    handoff: Dict[str, JsonValue] = {
        "contract": {"ticket": TICKET, "version": version},
        "role": role,
        "worktree": str(folder / f"worktree-{branch.replace('/', '-')}"),
        "branch": branch,
        "starting_commit": starting_commit,
        "commits": list(commits),
        "changed_files": [],
        "checks": [{"command": "true", "exit_code": 0}],
        "blockers": [],
        "state": state,
    }
    path.write_text(json.dumps(handoff, indent=2), encoding="utf-8")
    return path


def integrate(main: Path, contract: Path, handoffs: List[Path]) -> subprocess.CompletedProcess[str]:
    """Run ``integrate-team`` from the main checkout."""
    arguments: List[str] = [
        sys.executable,
        str(script_path()),
        "integrate-team",
        "--ticket",
        TICKET,
        "--contract",
        str(contract),
    ]
    for handoff in handoffs:
        arguments += ["--handoff", str(handoff)]
    return subprocess.run(
        arguments,
        cwd=main,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=environment(),
        timeout=120,
    )


def read_json(path: Path) -> Dict[str, JsonValue]:
    """Read a JSON object from ``path``."""
    loaded: Dict[str, JsonValue] = json.loads(path.read_text(encoding="utf-8"))
    return loaded


def integration_record(main: Path) -> Dict[str, JsonValue]:
    """Read the integration record the command writes in the shared git directory."""
    return read_json(main / ".git" / "erp" / TICKET / "team" / "integration.json")


def conflict_record(main: Path) -> Dict[str, JsonValue]:
    """Read the conflict record the command writes in the shared git directory."""
    return read_json(main / ".git" / "erp" / TICKET / "team" / "conflict.json")


def worktree_paths(main: Path) -> List[str]:
    """Return the path of every worktree of the repository."""
    listing = git(main, "worktree", "list", "--porcelain")
    return [line.removeprefix("worktree ") for line in listing.splitlines() if line.startswith("worktree ")]


def team(
    main: Path,
    folder: Path,
    required_checks: List[str],
    work: Dict[str, List[Tuple[str, Dict[str, str]]]],
) -> Tuple[Path, List[Path], Dict[str, List[str]]]:
    """Build the three roles from their commits, a Test T0, a Backend T1 and a Frontend T3 chain."""
    start = git(main, "rev-parse", "HEAD")
    shas: Dict[str, List[str]] = {
        role: role_commits(main, ROLE_BRANCHES[role], start, work[role])
        for role in (TEST_ENGINEER, BACKEND_ENGINEER, FRONTEND_ENGINEER)
    }
    tasks: List[Dict[str, JsonValue]] = [
        {"id": "T0", "role": TEST_ENGINEER, "depends_on": []},
        {"id": "T1", "role": BACKEND_ENGINEER, "depends_on": ["T0"]},
        {"id": "T3", "role": FRONTEND_ENGINEER, "depends_on": ["T1"]},
    ]
    contract = write_contract(folder, start, tasks, required_checks)
    handoffs = [
        write_handoff(folder, role, ROLE_BRANCHES[role], start, shas[role])
        for role in (FRONTEND_ENGINEER, TEST_ENGINEER, BACKEND_ENGINEER)
    ]
    return contract, handoffs, shas


def three_roles(main: Path, folder: Path, required_checks: List[str]) -> Tuple[Path, List[Path], Dict[str, List[str]]]:
    """Build the Test, Backend (two commits) and Frontend roles, which all apply cleanly."""
    work: Dict[str, List[Tuple[str, Dict[str, str]]]] = {
        TEST_ENGINEER: [("test: add tests", {"tests.txt": "t\n"})],
        BACKEND_ENGINEER: [
            ("backend: add service", {"backend.txt": "one\n"}),
            ("backend: extend service", {"backend.txt": "one\ntwo\n"}),
        ],
        FRONTEND_ENGINEER: [("frontend: add page", {"frontend.txt": "f\n"})],
    }
    return team(main, folder, required_checks, work)


def conflicting_roles(
    main: Path, folder: Path, required_checks: List[str]
) -> Tuple[Path, List[Path], Dict[str, List[str]]]:
    """Build roles whose Frontend second commit conflicts with the Backend one on ``shared.txt``."""
    work: Dict[str, List[Tuple[str, Dict[str, str]]]] = {
        TEST_ENGINEER: [("test: add tests", {"tests.txt": "t\n"})],
        BACKEND_ENGINEER: [("backend: edit shared", {SHARED_FILE: "a\nbackend\nc\n"})],
        FRONTEND_ENGINEER: [
            ("frontend: add page", {"frontend.txt": "f\n"}),
            ("frontend: edit shared", {SHARED_FILE: "a\nfrontend\nc\n"}),
        ],
    }
    return team(main, folder, required_checks, work)
