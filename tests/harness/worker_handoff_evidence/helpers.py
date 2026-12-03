from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

from bootstrap_harness.models.json_types import JsonTypes

SCRIPT_PATH = Path(__file__).resolve().parents[3] / ".claude" / "scripts" / "team" / "worker_handoff.py"
TICKET = "T9.01"
ROLE = "Backend Engineer"
SLUG = "backend-engineer"
BRANCH = "team/T9.01/backend-engineer"
REQUIRED_CHECKS: List[str] = ["pytest backend", "ruff check backend"]
DEFAULT_FILES: List[str] = ["backend/service.py", "backend/models.py", "backend/api.py"]
OWNERSHIP: Dict[str, List[str]] = {
    "Backend Engineer": ["backend/"],
    "Frontend Engineer": ["frontend/"],
    "Test Engineer": ["tests/"],
}
GIT_IDENTITY: Dict[str, str] = {
    "GIT_AUTHOR_NAME": "Team",
    "GIT_AUTHOR_EMAIL": "team@example.com",
    "GIT_COMMITTER_NAME": "Team",
    "GIT_COMMITTER_EMAIL": "team@example.com",
}


def git(cwd: Path, *args: str) -> str:
    environment = {**os.environ, **GIT_IDENTITY, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
    done = subprocess.run(
        ["git", "-c", "commit.gpgsign=false", *args], cwd=cwd, env=environment, capture_output=True, text=True
    )
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


def write_file(root: Path, relative: str, text: str) -> None:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def commit_file(worktree: Path, relative: str, text: str) -> str:
    write_file(worktree, relative, text)
    git(worktree, "add", relative)
    git(worktree, "commit", "-m", f"Change {relative}")
    return git(worktree, "rev-parse", "HEAD")


def a_team(tmp_path: Path, files: Optional[List[str]] = None) -> Dict[str, str]:
    """Build a repository, the Backend Engineer's worktree with one commit per file, and the team record."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-b", "develop")
    write_file(repo, "backend/base.py", "base\n")
    write_file(repo, "frontend/app.vue", "<template/>\n")
    write_file(repo, "docs/notes.md", "notes\n")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "Starting commit")
    start = git(repo, "rev-parse", "HEAD")
    worktree = tmp_path / "team-T9.01-backend-engineer"
    git(repo, "worktree", "add", "-b", BRANCH, str(worktree), start)
    for name in files if files is not None else DEFAULT_FILES:
        commit_file(worktree, name, f"changed {name}\n")
    tip = git(worktree, "rev-parse", "HEAD")
    team_dir = repo / ".git" / "erp" / TICKET / "team"
    (team_dir / SLUG).mkdir(parents=True)
    record = {
        "ticket": TICKET,
        "contract": {"path": "docs/tickets/T9.01/CONTRACT.md", "version": 1},
        "starting_commit": start,
        "ownership": OWNERSHIP,
        "roles": {
            "Backend Engineer": {
                "slug": SLUG,
                "worktree": str(worktree),
                "branch": BRANCH,
                "tasks": ["K01"],
                "required_checks": REQUIRED_CHECKS,
            }
        },
        "created_at": "2026-11-28T09:00:00+00:00",
    }
    (team_dir / "team.json").write_text(json.dumps(record), encoding="utf-8")
    team = {"repo": str(repo), "worktree": str(worktree), "team_dir": str(team_dir), "start": start, "tip": tip}
    write_runs(team, [a_run(command, 0, tip) for command in REQUIRED_CHECKS])
    return team


def a_run(command: str, exit_code: int, commit: str) -> JsonTypes.Object:
    return {"command": command, "exit_code": exit_code, "commit": commit, "at": "2026-11-28T10:00:00+00:00"}


def write_runs(team: Dict[str, str], runs: List[JsonTypes.Object]) -> None:
    (Path(team["team_dir"]) / SLUG / "checks.json").write_text(json.dumps(runs), encoding="utf-8")


def write_refused_writes(team: Dict[str, str], writes: List[Dict[str, str]]) -> None:
    (Path(team["team_dir"]) / SLUG / "blockers.json").write_text(json.dumps(writes), encoding="utf-8")


def a_refused_write(file: str, owner: str) -> Dict[str, str]:
    return {"file": file, "tool": "Edit", "owner": owner, "at": "2026-11-28T10:05:00+00:00"}


def a_handoff(team: Dict[str, str]) -> JsonTypes.Object:
    """Build the complete, correct handoff of the Backend Engineer."""
    worktree = Path(team["worktree"])
    commits = git(worktree, "rev-list", "--reverse", f"{team['start']}..{team['tip']}").split()
    changed = git(worktree, "diff", "--name-only", "--no-renames", team["start"], team["tip"]).split()
    return {
        "contract": {"path": "docs/tickets/T9.01/CONTRACT.md", "version": 1},
        "role": ROLE,
        "worktree": team["worktree"],
        "branch": BRANCH,
        "starting_commit": team["start"],
        "commits": commits,
        "changed_files": changed,
        "checks": [{"command": command, "exit_code": 0} for command in REQUIRED_CHECKS],
        "blockers": [],
    }


def run_script(team: Dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["python3", str(SCRIPT_PATH), *args], cwd=team["repo"], capture_output=True, text=True, timeout=60
    )


def submit_and_check(team: Dict[str, str], handoff: JsonTypes.Object) -> JsonTypes.Object:
    """Submit the handoff, check it, and return the checked result with the exit code under ``exit_code``."""
    path = Path(team["worktree"]).parent / "handoff.json"
    path.write_text(json.dumps(handoff), encoding="utf-8")
    submitted = run_script(team, "submit", "--ticket", TICKET, "--file", str(path))
    assert submitted.returncode == 0, submitted.stderr
    checked = run_script(team, "check", "--ticket", TICKET, "--role", ROLE)
    result: JsonTypes.Object = json.loads(checked.stdout)
    result["exit_code"] = checked.returncode
    return result


def stored_handoff(team: Dict[str, str], number: int = 1) -> JsonTypes.Object:
    path = Path(team["team_dir"]) / SLUG / "handoffs" / f"{number:02d}.json"
    stored: JsonTypes.Object = json.loads(path.read_text(encoding="utf-8"))
    return stored
