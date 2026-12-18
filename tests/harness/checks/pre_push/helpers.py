from __future__ import annotations

# Standard library imports
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = ROOT / ".claude" / "scripts"
CHECKS = SCRIPTS / "tickets" / "checks.py"
PACKAGE_PARTS = ("__init__.py", "commands", "checks", "layout", "docs", "models", "tickets")
GIT_ENV = {
    "GIT_AUTHOR_NAME": "T",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "T",
    "GIT_COMMITTER_EMAIL": "t@example.com",
}
LOGGED_ENV = ("HS_IMAGE_PREFIX", "HS_IMAGE_TAG", "HS_E2E_BASE_URL", "HS_PLATFORM_PORT", "HS_BACKOFFICE_PORT")


def stand_in(folder: Path, name: str, log: Path, fail_on: str = "", output: str = "") -> None:
    """Write an executable ``name`` in ``folder`` that logs its arguments and some variables to ``log``.

    It prints ``output``, with ``{prefix}`` replaced by ``HS_IMAGE_PREFIX``, and exits 1 when one of its arguments is
    ``fail_on``, else 0.
    """
    script = folder / name
    script.write_text(
        f"#!{sys.executable}\nimport json, os, sys\n"
        f"env = {{key: os.environ[key] for key in {LOGGED_ENV!r} if key in os.environ}}\n"
        f"with open({str(log)!r}, 'a', encoding='utf-8') as log:\n"
        f"    log.write(json.dumps({{'argv': [{name!r}, *sys.argv[1:]], 'env': env}}) + '\\n')\n"
        f"print({output!r}.replace('{{prefix}}', os.environ.get('HS_IMAGE_PREFIX', '')))\n"
        f"sys.exit(1 if {fail_on!r} and {fail_on!r} in sys.argv[1:] else 0)\n",
        encoding="utf-8",
    )
    script.chmod(0o755)


def read_log(log: Path) -> List[JsonTypes.Object]:
    lines = log.read_text(encoding="utf-8").splitlines() if log.is_file() else []
    return [json.loads(line) for line in lines]


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, env={**os.environ, **GIT_ENV}
    )
    return result.stdout.strip()


def copy_checks(repo: Path, extra: Optional[Dict[str, str]] = None) -> None:
    """Put ``checks.py``, the parts of ``bootstrap_harness`` it runs, and a stand-in ``ticket_refs.py`` that logs its
    runs in ``repo``, with ``extra`` files."""
    folder = repo / ".claude" / "scripts" / "tickets"
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(CHECKS, folder / "checks.py")
    package = repo / ".claude" / "scripts" / "bootstrap_harness"
    package.mkdir(parents=True)
    for part in PACKAGE_PARTS:
        source = SCRIPTS / "bootstrap_harness" / part
        if source.is_dir():
            shutil.copytree(source, package / part, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy(source, package / part)
    for name, text in (extra or {}).items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")
