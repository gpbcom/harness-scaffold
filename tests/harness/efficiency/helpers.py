from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes

GIT_ENV: Dict[str, str] = {
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}
FIRST = "T8.01"
SECOND = "T8.02"
LATER = "T9.01"
GRAPH_PATH = "docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json"
GRAPH: JsonTypes.Object = {
    "hours": {"agent": {"S": 0.4, "M": 0.8, "L": 1.6}},
    "tickets": {
        FIRST: {"deps": [], "external": [], "area": "backend/sales", "size": "S"},
        SECOND: {"deps": [FIRST], "external": [], "area": "backend/stock", "size": "M"},
        LATER: {"deps": [SECOND], "external": [], "area": "backend/billing", "size": "M"},
    },
}
REPORT = "docs/tickets/HARNESS-EFFICIENCY-P8.md"
SECTIONS = (
    "## 📑 Table of contents",
    "## 📊 Phase at a glance",
    "## ⏱️ Where the time went",
    "## 🪙 Where the tokens went",
    "## 🔁 Rework",
    "## 🧱 Harness gaps met during the phase",
    "## 👤 The person's load",
    "## 🎛️ Levers to improve the harness",
    "## 📎 Data sources",
)
PROGRESS = """# {ticket}: Progress

## 📝 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2020-01-01 10:00 | Plan written: 3 tasks, 2 waves | scribe | ⏳ Awaiting approval |
| 2020-01-01 10:10 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2020-01-01 10:20 | Wave 1: 2 blocking file(s) sent to their owners: a.py, b.py | workers | 🔁 |
| 2020-01-01 10:30 | Verify 1 (1 not applicable) | verifier | ❌ 1 failures |
| 2020-01-01 10:31 | Stopped: checks failing | verifier | ❌ pytest |
| 2020-01-01 10:40 | Waits for the harness fix #12: the checks missed a path | coordinator | ⏸️ |
| 2020-01-01 11:00 | Verify 1 (1 not applicable) | verifier | ✅ passed |
| 2020-01-01 11:05 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 3 follow-ups |
| 2020-01-01 11:10 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 0 follow-ups |
| 2020-01-01 11:15 | Waiting for the person's code review: nothing is pushed (TKT-18) | scribe | 👀 |
| 2020-01-01 11:45 | Push approved after the code review | 👤 person | 🟢 |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/a.py` | Rename it. |
| `.claude/scripts/tickets/checks.py` | Check the lock. |

<!-- timings -->
## ⏱️ Timings

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2020-01-01 10:00:00 |
| 🕒 Last activity | 2020-01-01 11:46:00 |
| ⏱️ **Overall ticket time** (first start to last activity) | **1h46m00s** |
| 🤖 Time with agents working (sum of runs) | 30m00s |
| ⏸️ Time between runs (approvals, fixes) | 1h16m00s |
| 🔁 Workflow runs | 2 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **3.50M** |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 100k | 400k | 500k | **1.00M** |
| 🔵 sonnet | 0k | 200k | 300k | 2.00M | **2.50M** |
| **All models** | 0k | 300k | 700k | 2.50M | **3.50M** |

### 1. ticket-plan · 2020-01-01 10:00:00 to 10:10:00 · ⏱️ 10m00s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Plan | 10:00:00 | 10:10:00 | 10m00s | 1 |

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ check PLAN.md {ticket} | 🟢 haiku | 10:00:00 | 10:10:00 | 10m00s | 0k | 100k | 400k | 500k | **1.00M** |

### 2. ticket-run · 2020-01-01 10:20:00 to 10:40:00 · ⏱️ 20m00s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Waves | 10:20:00 | 10:40:00 | 20m00s | 3 |

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ K01 test-writer | 🔵 sonnet | 10:20:00 | 10:25:00 | 5m00s | 0k | 100k | 100k | 800k | **1.00M** |
| ❌ K02 implementer | 🔵 sonnet | 10:25:00 | 10:30:00 | 5m00s | 0k | 50k | 100k | 600k | **750k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 10:30:00 | 10:35:00 | 5m00s | 0k | 25k | 50k | 300k | **375k** |
| ✅ K02 implementer | 🔵 sonnet | 10:35:00 | 10:40:00 | 5m00s | 0k | 25k | 50k | 300k | **375k** |
<!-- /timings -->
"""
REVIEW = """# {ticket}: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## Assumptions accepted

- One.
- Two.

## Follow-ups

- Later.
"""
PLAN = """# {ticket}: Plan

**Plan:** 🟢 Approved

```json
[
  {{"id": "K01", "agent": "test-writer", "wave": 1}},
  {{"id": "K02", "agent": "implementer", "wave": 2}},
  {{"id": "K03", "agent": "doc-writer", "wave": 2}}
]
```
"""


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, env={**os.environ, **GIT_ENV}
    )
    return result.stdout.strip()


def ticket_files(main: Path, ticket: str) -> None:
    folder = main / "docs" / "tickets" / ticket
    (folder / "tests-evidences").mkdir(parents=True)
    (folder / "tests-evidences" / "pytest.txt").write_text("passed\n", encoding="utf-8")
    (folder / "TICKET.md").write_text(f"# {ticket}: Ticket {ticket}\n", encoding="utf-8")
    (folder / "PROGRESS.md").write_text(PROGRESS.format(ticket=ticket), encoding="utf-8")
    (folder / "REVIEW.md").write_text(REVIEW.format(ticket=ticket), encoding="utf-8")
    (folder / "PLAN.md").write_text(PLAN.format(ticket=ticket), encoding="utf-8")
    (folder / "EXPLAIN.md").write_text("# Explain\n", encoding="utf-8")


def merge_branch(main: Path, branch: str, subject: str, commit: str, paths: List[str]) -> None:
    """Commit ``paths`` on ``branch`` from ``develop``, then merge it into ``develop`` with ``subject``."""
    git(main, "checkout", "-q", "-b", branch, "develop")
    git(main, "add", *paths)
    git(main, "commit", "-q", "-m", commit)
    git(main, "checkout", "-q", "develop")
    git(main, "merge", "-q", "--no-ff", "-m", subject, branch)
    git(main, "branch", "-q", "-D", branch)


def make_repo(base: Path, merged: Optional[List[str]] = None) -> Path:
    """Create a repository on ``develop`` with the graph, where the tickets of ``merged`` (both by default) are merged
    through their own pull request, and a harness fix is merged between them."""
    main = base / "main"
    (main / GRAPH_PATH).parent.mkdir(parents=True)
    git(main, "init", "-q", "-b", "develop")
    (main / GRAPH_PATH).write_text(json.dumps(GRAPH), encoding="utf-8")
    git(main, "add", "-A")
    git(main, "commit", "-q", "-m", "Bootstrap")
    wanted = [FIRST, SECOND] if merged is None else merged
    for number, ticket in enumerate(wanted):
        ticket_files(main, ticket)
        merge_branch(
            main,
            "feature/tickets",
            f"{ticket}: merge feature/tickets into develop (#{11 + 2 * number})",
            f"{ticket}: Ticket {ticket}",
            [f"docs/tickets/{ticket}"],
        )
        if number == 0:
            (main / ".claude").mkdir(exist_ok=True)
            (main / ".claude" / "fix.txt").write_text("fixed\n", encoding="utf-8")
            merge_branch(
                main,
                "feature/harness-fix",
                "Harness: merge feature/harness-fix into develop (#12)",
                "Harness: the checks see the path",
                [".claude/fix.txt"],
            )
    return main


def report_text(
    number: int = 8, lever: str = "| LV-P8-01 | Shrink the runner | 404 steps | 🪙 50M | S | runner.md | 🔴 |"
) -> str:
    """Return a valid report of phase ``number``: title, callout, every section in order and one lever."""
    parts = [f"# 🎛️ Harness efficiency: P{number} Test", "", "> [!NOTE]", "> 🟢 All good.", ""]
    for heading in SECTIONS:
        parts += [heading, "", "Text.", ""]
        if heading.startswith("## 🎛️"):
            parts += [
                "| ID | Lever | Evidence | Gain | Cost | Change | Priority |",
                "| --- | --- | --- | --- | --- | --- | --- |",
            ]
            parts += [lever, ""]
    return "\n".join(parts)


def environment(main: Path) -> Dict[str, str]:
    return {**os.environ, **GIT_ENV, "HS_TICKET_GRAPH": str(main / GRAPH_PATH), "HS_CLOSED_ISSUES": ""}


def efficiency(main: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo_root() / ".claude" / "scripts" / "reports" / "efficiency.py"), *args],
        cwd=main,
        check=False,
        capture_output=True,
        text=True,
        env=environment(main),
        timeout=120,
    )


def tickets(main: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo_root() / ".claude" / "scripts" / "tickets" / "tickets.py"), *args],
        cwd=main,
        check=False,
        capture_output=True,
        text=True,
        env={**environment(main), "HS_CHECK_PLAN": "true"},
        timeout=120,
    )
