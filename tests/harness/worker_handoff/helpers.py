from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / ".claude" / "scripts" / "team" / "worker_handoff.py"
TICKET = "T9.01"
ROLE = "Backend Engineer"
SLUG = "backend-engineer"
BRANCH = f"team/{TICKET}/{SLUG}"
NOW = "2027-02-16T09:00:00Z"
REQUIRED_CHECKS = ["uv run pytest backend/orders/tests", "uv run ruff check backend/orders"]
OWNED_FILES = [
    "backend/orders/src/orders/a.py",
    "backend/orders/src/orders/b.py",
    "backend/orders/src/orders/c.py",
]
OWNERSHIP = {
    ROLE: ["backend/orders/"],
    "Frontend Engineer": ["frontend/backoffice/"],
    "Test Engineer": ["tests/"],
}


def git(cwd: Path, *args: str) -> str:
    """Run a git command in ``cwd`` and return its output, stripped."""
    done = subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    return done.stdout.strip()


def commit_file(worktree: Path, relative: str, text: str) -> str:
    """Write a file in ``worktree``, commit it and return the new commit."""
    target = worktree / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    git(worktree, "add", relative)
    git(worktree, "commit", "-m", f"Change {relative}")
    return git(worktree, "rev-parse", "HEAD")


def write_json(path: Path, value: JsonTypes.Value) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    return path


def read_json(path: Path) -> JsonTypes.Object:
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def a_repository(tmp_path: Path) -> Path:
    """Create a repository with its starting commit and return its folder."""
    repository = tmp_path / "repo"
    repository.mkdir()
    git(repository, "init", "-b", "develop")
    (repository / "README.md").write_text("start\n", encoding="utf-8")
    git(repository, "add", "README.md")
    git(repository, "commit", "-m", "Starting commit")
    return repository


def starting_commit(repository: Path) -> str:
    return git(repository, "rev-parse", "develop")


def team_folder(repository: Path) -> Path:
    return repository / ".git" / "erp" / TICKET / "team"


def a_worktree(tmp_path: Path, repository: Path) -> Path:
    """Create the role's worktree on its branch, with 3 commits that change only owned files."""
    worktree = tmp_path / "worktrees" / SLUG
    git(repository, "worktree", "add", "-b", BRANCH, str(worktree), starting_commit(repository))
    for relative in OWNED_FILES:
        commit_file(worktree, relative, f"value of {relative}\n")
    return worktree


def branch_commits(repository: Path) -> List[str]:
    """Return the commits of the role's branch after the starting commit, oldest first."""
    listed = git(repository, "rev-list", "--reverse", f"{starting_commit(repository)}..{BRANCH}")
    return listed.splitlines()


def a_team_record(repository: Path, worktree: Path) -> JsonTypes.Object:
    roles: Dict[str, JsonTypes.Object] = {}
    for index, role in enumerate(OWNERSHIP, start=1):
        slug = role.lower().replace(" ", "-")
        roles[role] = {
            "slug": slug,
            "worktree": str(worktree.parent / slug),
            "branch": f"team/{TICKET}/{slug}",
            "tasks": ["K01"] if role == ROLE else [f"K0{index}"],
            "required_checks": list(REQUIRED_CHECKS) if role == ROLE else [],
        }
    return {
        "ticket": TICKET,
        "contract": {"path": f"docs/tickets/{TICKET}/CONTRACT.md", "version": 2},
        "starting_commit": starting_commit(repository),
        "ownership": OWNERSHIP,
        "roles": roles,
        "created_at": NOW,
    }


def write_team_record(repository: Path, record: JsonTypes.Object) -> Path:
    return write_json(team_folder(repository) / "team.json", record)


def write_recorded_runs(repository: Path, tip: str) -> Path:
    runs = [{"command": command, "exit_code": 0, "commit": tip, "at": NOW} for command in REQUIRED_CHECKS]
    return write_json(team_folder(repository) / SLUG / "checks.json", runs)


def a_team(tmp_path: Path) -> Dict[str, Path]:
    """Build the repository, the worktree, the team record and the recorded runs."""
    repository = a_repository(tmp_path)
    worktree = a_worktree(tmp_path, repository)
    write_team_record(repository, a_team_record(repository, worktree))
    write_recorded_runs(repository, git(worktree, "rev-parse", "HEAD"))
    return {"repository": repository, "worktree": worktree}


def a_handoff(repository: Path, worktree: Path, role: str = ROLE) -> JsonTypes.Object:
    """Build a complete, correct handoff for the Backend Engineer."""
    return {
        "contract": {"path": f"docs/tickets/{TICKET}/CONTRACT.md", "version": 2},
        "role": role,
        "worktree": str(worktree),
        "branch": BRANCH,
        "starting_commit": starting_commit(repository),
        "commits": branch_commits(repository),
        "changed_files": list(OWNED_FILES),
        "checks": [{"command": command, "exit_code": 0} for command in REQUIRED_CHECKS],
        "blockers": [],
    }


def run(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run ``worker_handoff.py <args>`` in ``cwd``."""
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True, check=False, timeout=60
    )


def submit(repository: Path, handoff: JsonTypes.Object, name: str = "handoff.json") -> subprocess.CompletedProcess[str]:
    file = write_json(repository.parent / name, handoff)
    return run(repository, "submit", "--ticket", TICKET, "--file", str(file))


def check(repository: Path, role: str = ROLE) -> subprocess.CompletedProcess[str]:
    return run(repository, "check", "--ticket", TICKET, "--role", role)


def accepted(repository: Path) -> List[JsonTypes.Object]:
    done = run(repository, "accepted", "--ticket", TICKET)
    assert done.returncode == 0, done.stderr
    listed = json.loads(done.stdout)["accepted"]
    assert isinstance(listed, list)
    return listed


def submit_and_check(repository: Path, handoff: JsonTypes.Object, role: Optional[str] = None) -> JsonTypes.Object:
    """Submit a handoff, check it and return the printed result with its ``exit_code``."""
    submitted = submit(repository, handoff)
    assert submitted.returncode == 0, submitted.stderr
    done = check(repository, role or ROLE)
    loaded = json.loads(done.stdout)
    assert isinstance(loaded, dict)
    loaded["exit_code"] = done.returncode
    return loaded
