from __future__ import annotations

# Standard library imports
import subprocess
import sys
from pathlib import Path
from typing import Tuple

STAND_IN_DRAW = Path(__file__).with_name("stand_in_draw.py")


def git(root: Path, *arguments: str) -> str:
    """Run git in ``root`` and return its output, stripped."""
    result = subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8")
    return result.stdout.strip()


def a_project(tmp_path: Path) -> Path:
    """Create a Git repository on ``develop`` in ``tmp_path/project`` with README.md files and a source file."""
    root = tmp_path / "project"
    root.mkdir()
    git(root, "init", "-q", "-b", "develop")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "user.name", "Test")
    git(root, "config", "commit.gpgsign", "false")
    for folder in (".", "src/a", "src/b", ".hidden/c"):
        (root / folder).mkdir(parents=True, exist_ok=True)
        (root / folder / "README.md").write_text(f"# {folder}\n", encoding="utf-8")
    (root / "src" / "a" / "module.py").write_text("VALUE = 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Initial commit")
    return root


def a_draw_command() -> Tuple[str, ...]:
    """Give the stand-in draw command, run with the current interpreter."""
    return (sys.executable, str(STAND_IN_DRAW), "{folder}")
