from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Dict, List

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.checks.signal_finder import SignalFinder

ROOT = Path(__file__).resolve().parents[3]

REAL_SPEC = (
    "import { test } from '@playwright/test';\ntest('opens', async ({ page }) => {\n  await page.goto('/');\n});\n"
)
MOCKED_SPEC = (
    "import { test } from '@playwright/test';\n"
    "test('opens', async ({ page }) => {\n"
    "  await page.route('**/api/**', (route) => route.fulfill({ status: 200 }));\n"
    "});\n"
)


def signals_module() -> SignalFinder:
    return SignalFinder()


def git(top: Path, *arguments: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(top), *arguments], check=True, capture_output=True, text=True, encoding="utf-8"
    )
    return done.stdout.strip()


def write(top: Path, relative: str, content: str) -> None:
    path = top / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def a_repository(top: Path, files: Dict[str, str]) -> str:
    top.mkdir(parents=True, exist_ok=True)
    git(top, "init", "-q", "-b", "develop")
    git(top, "config", "user.email", "test@example.com")
    git(top, "config", "user.name", "Test")
    write(top, "README.md", "base\n")
    for relative, content in files.items():
        write(top, relative, content)
    git(top, "add", "-A")
    git(top, "commit", "-q", "-m", "base")
    return git(top, "rev-parse", "HEAD")


def a_commit(top: Path, files: Dict[str, str]) -> str:
    for relative, content in files.items():
        write(top, relative, content)
    git(top, "add", "-A")
    git(top, "commit", "-q", "-m", "change")
    return git(top, "rev-parse", "HEAD")


def a_check(name: str, command: str, status: str = "passed") -> JsonTypes.Object:
    return {"name": name, "command": command, "status": status}


def a_criterion(identifier: str, check: str) -> Dict[str, str]:
    return {"id": identifier, "check": check}


def kinds(found: List[JsonTypes.Object]) -> List[str]:
    return sorted(str(signal["kind"]) for signal in found)
