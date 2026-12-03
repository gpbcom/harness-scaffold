from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.wiring.helpers import repo_root

TICKET = "T9.01"

GOOD_CHECKS: List[Dict[str, str]] = [
    {"name": "lint", "command": "true"},
    {"name": "types", "command": "true"},
]


def git(repo: Path, *args: str) -> str:
    """Run one git command in ``repo`` and return its output."""
    completed = subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def commit_file(repo: Path, name: str, content: str) -> str:
    """Write a file, commit it and return the new commit identifier."""
    (repo / name).write_text(content, encoding="utf-8")
    git(repo, "add", name)
    git(repo, "commit", "-m", f"Add {name}")
    return git(repo, "rev-parse", "HEAD")


def make_repo(tmp_path: Path) -> Tuple[Path, str, str]:
    """Build a real repository with an initial commit and a candidate commit."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    starting = commit_file(repo, "start.txt", "start\n")
    candidate = commit_file(repo, "candidate.txt", "candidate\n")
    return repo, starting, candidate


def write_contract(
    tmp_path: Path,
    starting: str,
    checks: Optional[List[Dict[str, str]]] = None,
    state: str = "Approved",
) -> Path:
    """Write a contract JSON file and return its path."""
    contract = {
        "version": 1,
        "state": state,
        "starting_commit": starting,
        "required_checks": GOOD_CHECKS if checks is None else checks,
        "acceptance_criteria": [{"text": "It works.", "check": "lint"}],
        "file_ownership": {"Backend Engineer": ["src/"]},
    }
    path = tmp_path / "contract.json"
    path.write_text(json.dumps(contract), encoding="utf-8")
    return path


def script_path() -> Path:
    """Return the path of the verification script."""
    return repo_root() / ".claude" / "scripts" / "verification" / "verification.py"


def run_cli(repo: Path, *args: str) -> Tuple[int, Dict[str, JsonValue]]:
    """Run the script in ``repo`` and return its exit code and its last stdout line parsed."""
    completed = subprocess.run(
        [sys.executable, str(script_path()), *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )
    lines = [line for line in completed.stdout.splitlines() if line.strip()]
    payload: Dict[str, JsonValue] = json.loads(lines[-1]) if lines else {}
    return completed.returncode, payload


def open_record(repo: Path, contract: Path, commit: str, *extra: str) -> Tuple[int, Dict[str, JsonValue]]:
    """Open a verification of ``commit``."""
    return run_cli(repo, "open", "--ticket", TICKET, "--commit", commit, "--contract", str(contract), *extra)


def run_checks(repo: Path, contract: Path) -> Tuple[int, Dict[str, JsonValue]]:
    """Run the required checks of the latest verification."""
    return run_cli(repo, "run", "--ticket", TICKET, "--contract", str(contract))


def store_dir(repo: Path) -> Path:
    """Return the folder holding the verification records of the ticket."""
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    return common / "erp" / TICKET / "verifications"


def stored_record(repo: Path, number: int = 1) -> Dict[str, JsonValue]:
    """Read one record from the store."""
    return json.loads((store_dir(repo) / f"{number}.json").read_text(encoding="utf-8"))


def evidence_exists(repo: Path, evidence: str) -> bool:
    """Tell whether an evidence reference names a file that exists."""
    path = Path(evidence)
    if path.is_absolute():
        return path.is_file()
    candidates = [store_dir(repo) / path, store_dir(repo).parent.parent.parent / path, repo / path]
    return any(candidate.is_file() for candidate in candidates)
