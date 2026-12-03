from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
from pydantic import JsonValue

TICKET_ID = "T9.01"
ROLE = "Backend Engineer"
ROLE_SLUG = "backend-engineer"
BRANCH = "team/T9.01/backend-engineer"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def script_path() -> Path:
    return repo_root() / ".claude" / "scripts" / "team" / "worker_checks.py"


def git(folder: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false", *args],
        cwd=folder,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def commit(folder: Path, name: str) -> str:
    (folder / name).write_text(name, encoding="utf-8")
    git(folder, "add", name)
    git(folder, "commit", "-m", name)
    return git(folder, "rev-parse", "HEAD")


def make_team_worktree(base: Path) -> Path:
    main = base / "main"
    main.mkdir()
    git(main, "init", "-b", "develop")
    commit(main, "first.txt")
    worktree = base / "worktree"
    git(main, "worktree", "add", "-b", BRANCH, str(worktree))
    own_git_dir = Path(git(worktree, "rev-parse", "--absolute-git-dir"))
    marker = {"ticket": TICKET_ID, "role": ROLE}
    (own_git_dir / "erp-team-role.json").write_text(json.dumps(marker), encoding="utf-8")
    return worktree


def make_plain_folder(base: Path) -> Path:
    folder = base / "plain"
    folder.mkdir()
    git(folder, "init", "-b", "develop")
    commit(folder, "first.txt")
    return folder


def checks_file(worktree: Path, ticket: str = TICKET_ID) -> Path:
    common = Path(git(worktree, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    return common / "erp" / ticket / "team" / ROLE_SLUG / "checks.json"


def run_script(folder: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script_path()), *args],
        cwd=folder,
        capture_output=True,
        text=True,
        check=False,
    )


def run_check(folder: Path, command: str, ticket: str = TICKET_ID) -> subprocess.CompletedProcess[str]:
    return run_script(folder, "run", "--ticket", ticket, "--command", command)


def recorded(worktree: Path) -> List[Dict[str, JsonValue]]:
    path = checks_file(worktree)
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["checks"] if isinstance(data, dict) else data


def listed(worktree: Path) -> Tuple[str, List[Dict[str, JsonValue]]]:
    result = run_script(worktree, "list", "--ticket", TICKET_ID)
    payload = json.loads(result.stdout)
    return payload["role"], payload["checks"]
