from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

from bootstrap_harness.tickets.icons.icon_check import IconCheck
from bootstrap_harness.tickets.icons.icon_list import IconList
from bootstrap_harness.tickets.icons.page_restyler import PageRestyler

ROOT = Path(__file__).resolve().parents[4]
SCRIPT = ROOT / ".claude" / "scripts" / "docs" / "icons.py"

APP_YAML = """\
document-icons:
  icons:
    - name: ticket
      group: kind
      icon: "🎫"
      words: [ticket]
    - name: technical-capability
      group: kind
      icon: "🧩"
      words: [technical capability]
    - name: use-case
      group: kind
      icon: "🎬"
      words: [use case]
    - name: overview
      group: section
      icon: "📖"
      words: [Overview]
    - name: events
      group: section
      icon: "📆"
      words: [Events]
    - name: notes
      group: section
      icon: "📝"
      words: [Notes]
    - name: done
      group: state
      icon: "✅"
      words: [done, specified]
    - name: awaiting
      group: state
      icon: "🟡"
      words: [Awaiting code review]
    - name: approved
      group: state
      icon: "🟢"
      words: [Approved]
"""

ALIASES: Dict[str, Dict[str, str]] = {
    "headings": {"what to deliver": "overview"},
    "states": {},
    "kinds": {
        "^T\\d+\\.\\d{2}$": "ticket",
        "^T\\d+$": "technical-capability",
        "^UC-F\\d+-\\d+$": "use-case",
    },
}


def make_root(root: Path) -> Path:
    """Write the fixture list of icons under ``root`` and return ``root``."""
    config = root / "src" / "hscaffold" / "conf"
    config.mkdir(parents=True)
    (config / "app.yaml").write_text(APP_YAML, encoding="utf-8")
    templates = root / ".claude" / "skills" / "ticket" / "templates"
    templates.mkdir(parents=True)
    (templates / "document-icons.json").write_text(json.dumps(ALIASES), encoding="utf-8")
    return root


def make_check(root: Path) -> IconCheck:
    """Return an icon check on the fixture list under ``root``."""
    return IconCheck(IconList(make_root(root)))


def make_pair(root: Path) -> Tuple[IconCheck, PageRestyler]:
    """Return an icon check and a restyler sharing the fixture list under ``root``."""
    icons = IconList(make_root(root))
    return IconCheck(icons), PageRestyler(icons)


def write_page(root: Path, name: str, text: str) -> Path:
    """Write the page ``name`` (relative to ``root``) and return its path."""
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def git(root: Path, *args: str) -> None:
    """Run ``git`` with ``args`` in the repository at ``root``."""
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def commit_all(root: Path) -> None:
    """Commit every file under ``root``, creating the repository on the first call."""
    if not (root / ".git").exists():
        git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-q", "-m", "first")


def run_icons(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run the command file on the fixture repository at ``root`` with ``args``."""
    command: List[str] = [sys.executable, str(SCRIPT), *args[:1], "--root", str(root), *args[1:]]
    return subprocess.run(command, capture_output=True, text=True, check=False)
