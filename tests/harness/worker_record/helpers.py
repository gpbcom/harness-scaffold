from __future__ import annotations

# Standard library imports
import os
import subprocess
from pathlib import Path
from typing import Dict

# First-party imports
from bootstrap_harness.team.team_record import TeamRecord

TICKET = "T9.01"
GIT_ENV: Dict[str, str] = {
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def load_module() -> TeamRecord:
    return TeamRecord()


def environment() -> Dict[str, str]:
    return {**os.environ, **GIT_ENV}


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8", env=environment()
    )
    return result.stdout.strip()


def make_repo(tmp_path: Path) -> Path:
    main = tmp_path / "main"
    main.mkdir()
    git(main, "init", "-b", "develop")
    (main / "README.md").write_text("hello\n", encoding="utf-8")
    git(main, "add", "-A")
    git(main, "commit", "-m", "first")
    return main


def add_worktree(main: Path, name: str) -> Path:
    path = main.parent / name
    git(main, "worktree", "add", "-b", f"team/{name}", str(path))
    return path
