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
BACKEND = "backend engineer"
FRONTEND = "frontend engineer"
BACKEND_FILE = "backend/orders/src/orders.py"
FRONTEND_FILE = "frontend/backoffice/src/App.vue"
UNOWNED_FILE = "docs/guide/intro.md"
OWNERSHIP: Dict[str, List[str]] = {BACKEND: ["backend/"], FRONTEND: ["frontend/"]}
Result = Tuple[int, Dict[str, JsonValue]]


def run_script(script: str, repo: Path, *args: str) -> Result:
    """Run one harness script inside ``repo`` and return its exit code and last stdout line as JSON."""
    path = repo_root() / ".claude" / "scripts" / script
    done = subprocess.run(
        [sys.executable, str(path), *args], cwd=repo, capture_output=True, text=True, check=False, timeout=120
    )
    lines = [line for line in done.stdout.splitlines() if line.strip()]
    return done.returncode, json.loads(lines[-1]) if lines else {}


def verification(repo: Path, *args: str) -> Result:
    """Run ``verification.py``."""
    return run_script("verification/verification.py", repo, *args)


def repair(repo: Path, *args: str) -> Result:
    """Run ``repair.py``."""
    return run_script("repair/repair.py", repo, *args)


def git(repo: Path, *args: str) -> str:
    """Run git in ``repo`` and return its stripped output."""
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True, timeout=60)
    return done.stdout.strip()


def make_repo(tmp_path: Path) -> Path:
    """Build a real repository with one initial commit."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test")
    git(repo, "config", "commit.gpgsign", "false")
    (repo / "README.md").write_text("start\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "initial")
    return repo


def commit_change(repo: Path, relative: str, content: str) -> str:
    """Commit one file and return the new commit."""
    target = repo / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", f"change {relative}")
    return git(repo, "rev-parse", "HEAD")


def write_contract(
    repo: Path,
    version: int = 1,
    ownership: Optional[Dict[str, List[str]]] = None,
    check_command: str = "true",
    state: str = "Approved",
) -> Path:
    """Write a contract JSON next to the repository and return its path."""
    contract = {
        "version": version,
        "state": state,
        "starting_commit": git(repo, "rev-list", "--max-parents=0", "HEAD"),
        "required_checks": [{"name": "unit", "command": check_command}],
        "acceptance_criteria": [{"text": "It works.", "check": "unit"}],
        "file_ownership": ownership if ownership is not None else OWNERSHIP,
    }
    path = repo.parent / f"contract-v{version}-{state}.json"
    path.write_text(json.dumps(contract), encoding="utf-8")
    return path


def write_findings(repo: Path, files: List[str], name: str = "findings.json") -> Path:
    """Write a reviewer's findings file, one finding per file."""
    items = [
        {"file": file, "line": 3, "consequence": f"{file} is wrong.", "correction": f"Fix {file}."} for file in files
    ]
    path = repo.parent / name
    path.write_text(json.dumps(items), encoding="utf-8")
    return path


def reject(repo: Path, contract: Path, commit: str, cycle: int, files: List[str]) -> None:
    """Reach a Changes requested verification of ``commit`` through the commands."""
    base = ["--ticket", TICKET]
    verification(repo, "open", *base, "--commit", commit, "--contract", str(contract), "--cycle", str(cycle))
    verification(repo, "run", *base, "--contract", str(contract))
    findings = write_findings(repo, files, f"findings-{cycle}.json")
    verification(
        repo, "verdict", *base, "--commit", commit, "--verdict", "CHANGES_REQUESTED", "--findings", str(findings)
    )


def rejected_repo(
    tmp_path: Path, files: List[str], ownership: Optional[Dict[str, List[str]]] = None
) -> Tuple[Path, Path]:
    """Build a repository whose cycle 0 candidate is Changes requested, and return it with its contract."""
    repo = make_repo(tmp_path)
    contract = write_contract(repo, ownership=ownership)
    commit = commit_change(repo, "candidate.txt", "candidate\n")
    reject(repo, contract, commit, 0, files)
    return repo, contract


def store(repo: Path) -> Path:
    """Return the ticket's folder in the git common directory."""
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    return common / "erp" / TICKET


def read_record(repo: Path, number: int) -> Dict[str, JsonValue]:
    """Read one stored verification record."""
    path = store(repo) / "verifications" / f"{number}.json"
    return json.loads(path.read_text(encoding="utf-8"))
