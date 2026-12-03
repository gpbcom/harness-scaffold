from __future__ import annotations

import dataclasses
import json
import subprocess
from pathlib import Path
from typing import List

from bootstrap_harness.reports.lessons.models.enums import LessonStatus
from bootstrap_harness.reports.lessons.models.lesson import Lesson

REPOSITORY = Path(__file__).resolve().parents[3]
SCRIPT = REPOSITORY / ".claude" / "scripts" / "reports" / "lessons.py"
PAGE = "docs/tickets/LESSONS.md"
TEST = "tests/harness/lessons/test_proof.py"
OPEN = Lesson(
    number=1,
    title="A check ran twice",
    date="2026-12-03",
    status=LessonStatus.OPEN,
    seen="T1.01, its verification.",
    what="The checks ran twice for one ticket.",
    cause="Two runs held no lock.",
    fix="",
    tests=(),
    rules=(),
)
CLOSED = dataclasses.replace(
    OPEN, status=LessonStatus.CLOSED, fix="One lock per ticket.", tests=(TEST,), rules=("TKT-7",)
)
ADD = [
    "add",
    "--title",
    OPEN.title,
    "--seen",
    OPEN.seen,
    "--what",
    OPEN.what,
    "--cause",
    OPEN.cause,
    "--date",
    OPEN.date,
]


def a_tree(root: Path, enforced: bool = True) -> Path:
    root.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / "docs/harness/rules").mkdir(parents=True)
    (root / "docs/harness/rules/tkt-7.md").write_text("# TKT-7\n", encoding="utf-8")
    (root / TEST).parent.mkdir(parents=True)
    (root / TEST).write_text("def test_it() -> None:\n    pass\n", encoding="utf-8")
    entries = [{"kind": "test", "path": TEST, "what": "the lock"}] if enforced else []
    (root / ".claude/rules").mkdir(parents=True)
    (root / ".claude/rules/enforcement.json").write_text(json.dumps({"rules": {"TKT-7": entries}}), encoding="utf-8")
    return root


def track(root: Path, files: List[str]) -> None:
    subprocess.run(["git", "-C", str(root), "add", "--", *files], check=True)
