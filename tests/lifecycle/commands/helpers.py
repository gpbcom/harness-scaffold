from __future__ import annotations

import os
import shutil
import subprocess
import sysconfig
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from hscaffold.managed.generations.generation import Generation
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.models.managed.managed_files.managed_file import ManagedFile

ENGINE_VERSION = "1.2.3"
HARNESS_YAML = (
    "project:\n"
    "  name: acme-api\n"
    "  description: Billing API for Acme\n"
    "languages:\n"
    "- python\n"
    "git:\n"
    "  host: github\n"
    "  main-branch: main\n"
    "  development-branch: develop\n"
    "project-management:\n"
    "  tool: none\n"
    "ai-tools:\n"
    "- id: claude-code\n"
    "  scope: project\n"
)
MANAGED_PATHS = [".claude/rules/one.md", ".claude/rules/two.md"]


def snapshot(folder: Path) -> Dict[str, Tuple[bytes, int]]:
    """Return every file of a folder with its bytes and its modification time."""
    return {
        str(path.relative_to(folder)): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in sorted(folder.rglob("*"))
        if path.is_file() and not path.is_symlink()
    }


def script() -> str:
    """Find the installed console script hscaffold."""
    found = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
    assert found is not None, "The console script hscaffold is not installed."
    return found


def run_script(arguments: Sequence[str], project: Path, home: Path) -> Tuple[int, str, str]:
    """Run the console script in a project with a home folder, and return the exit code, stdout and stderr."""
    environment = {**os.environ, "NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb", "HOME": str(home)}
    result = subprocess.run(
        [script(), *arguments],
        cwd=project,
        capture_output=True,
        timeout=60,
        env=environment,
        check=False,
    )
    return (
        result.returncode,
        result.stdout.decode("utf-8", errors="replace"),
        result.stderr.decode("utf-8", errors="replace"),
    )


def install(root: Path, scope: AiToolScope, contents: Dict[str, bytes]) -> None:
    """Install managed files in a scope root with Generation, which writes the manifest."""
    files: List[Tuple[ManagedFile, bytes]] = [
        (
            ManagedFile.model_validate(
                {"path": path, "tool": "claude-code", "kind": ManagedFileKind.RULE, "template": "rule/one.md"}
            ),
            content,
        )
        for path, content in contents.items()
    ]
    Generation(root, scope, ENGINE_VERSION).generate(files)
