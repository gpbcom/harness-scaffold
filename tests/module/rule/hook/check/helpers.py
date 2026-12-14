from __future__ import annotations

# Standard library imports
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

GIT_REQUIRED = pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed.")

PASSING_SCRIPT = (
    "import sys\n"
    "from pathlib import Path\n"
    "Path(__file__).with_name('arguments.txt').write_text('\\n'.join(sys.argv[1:]), encoding='utf-8')\n"
)
FAILING_SCRIPT = "print('first line')\nprint('boom happened')\nsys.exit(1)\n"


def git(cwd: Path, *arguments: str) -> str:
    """Run Git in cwd, with a local identity so no global configuration is needed."""
    result = subprocess.run(
        ["git", "-c", "user.name=Tester", "-c", "user.email=tester@example.com", *arguments],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def a_repository(tmp_path: Path) -> Tuple[Path, Path]:
    """Build a main checkout with one commit and a linked worktree beside it."""
    main = tmp_path / "main"
    main.mkdir()
    git(main, "init", "-q")
    (main / "tracked.txt").write_text("one\n", encoding="utf-8")
    (main / "gone.txt").write_text("two\n", encoding="utf-8")
    git(main, "add", "-A")
    git(main, "commit", "-q", "-m", "first")
    worktree = tmp_path / "linked"
    git(main, "worktree", "add", "-q", "--detach", str(worktree))
    return main, worktree


def git_dir_of(path: Path) -> Path:
    """Return the resolved git dir of a checkout."""
    return Path(git(path, "rev-parse", "--absolute-git-dir")).resolve()


def write_file(root: Path, relative: str, text: str = "content\n") -> None:
    """Write a file under root, with its folders."""
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def check_scripts(tmp_path: Path) -> Tuple[List[str], List[str], Path]:
    """Write the passing and the failing script, outside the repository.

    Returns the passing command, the failing command and the file the passing script writes its arguments to.
    """
    folder = tmp_path / "scripts"
    folder.mkdir()
    passing = folder / "passing.py"
    passing.write_text(PASSING_SCRIPT, encoding="utf-8")
    failing = folder / "failing.py"
    failing.write_text("import sys\n" + FAILING_SCRIPT, encoding="utf-8")
    return [sys.executable, str(passing)], [sys.executable, str(failing)], folder / "arguments.txt"
