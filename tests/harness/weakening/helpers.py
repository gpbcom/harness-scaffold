"""Helpers of the weakening tests: real git repositories and the finder."""

from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Dict

# First-party imports
from bootstrap_harness.verification.checks.weakening_finder import WeakeningFinder


def load_weakening() -> WeakeningFinder:
    """Return the finder of weakened tests."""
    return WeakeningFinder()


def git(top: Path, *args: str) -> str:
    """Run one git command in ``top`` and return its output."""
    done = subprocess.run(
        ["git", "-c", "user.email=t@example.com", "-c", "user.name=T", *args],
        cwd=top,
        check=True,
        capture_output=True,
        text=True,
    )
    return done.stdout.strip()


def write(top: Path, files: Dict[str, str]) -> None:
    """Write ``files`` under ``top``."""
    for name, text in files.items():
        target = top / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def a_repository(tmp_path: Path, files: Dict[str, str]) -> str:
    """Create a repository in ``tmp_path`` with one commit of ``files`` and return that commit."""
    git(tmp_path, "init", "-b", "main")
    write(tmp_path, files)
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-m", "base")
    return git(tmp_path, "rev-parse", "HEAD")


def commit_changes(tmp_path: Path, files: Dict[str, str]) -> str:
    """Write ``files``, commit them and return the new commit."""
    write(tmp_path, files)
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-m", "change")
    return git(tmp_path, "rev-parse", "HEAD")
