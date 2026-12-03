from __future__ import annotations

# Standard library imports
import subprocess
import sys
from pathlib import Path
from typing import List

REPOSITORY = Path(__file__).resolve().parents[4]
SCRIPT = REPOSITORY / ".claude" / "scripts" / "reports" / "progress.py"
TICKET = "T9.08"
PROGRESS = """# T9.08: Progress

## 📝 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-11-27 18:14 | Plan written: 3 tasks, 2 waves | ticket-plan | ⏳ Awaiting approval |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `a.py` | Rename it. |
"""


def progress(path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    command: List[str] = [sys.executable, str(SCRIPT), *args[:1], "--ticket", TICKET, "--file", str(path), *args[1:]]
    return subprocess.run(command, capture_output=True, text=True, check=False, timeout=60)


def events(path: Path) -> List[str]:
    text = path.read_text(encoding="utf-8")
    body = text.split("## 📝 Events", 1)[1].split("\n## ", 1)[0]
    return [line for line in body.splitlines() if line.startswith("| 20")]
