from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from tests.module.ticket.run.helpers import git

ROWS: List[Tuple[str, BoardItemKind, Optional[str], List[str]]] = [
    ("P1", BoardItemKind.PHASE, None, []),
    ("E1.1", BoardItemKind.EPIC, "P1", []),
    ("E1.2", BoardItemKind.EPIC, "P1", []),
    ("T1.01", BoardItemKind.TICKET, "E1.1", []),
    ("T1.02", BoardItemKind.TICKET, "E1.1", []),
    ("T1.03", BoardItemKind.TICKET, "E1.1", []),
    ("T1.04", BoardItemKind.TICKET, "E1.1", []),
    ("T1.05", BoardItemKind.TICKET, "E1.2", ["T1.01"]),
    ("T1.06", BoardItemKind.TICKET, "E1.2", ["T1.01", "T1.02"]),
    ("T1.07", BoardItemKind.TICKET, "E1.2", []),
    ("T1.08", BoardItemKind.TICKET, "E1.2", ["T1.02"]),
]


def a_commit(root: Path, ticket_id: str) -> None:
    git(root, "commit", "--quiet", "--allow-empty", "--message", f"{ticket_id}: Title of {ticket_id}")


@pytest.fixture
def root(tmp_path: Path) -> Path:
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    git(checkout, "init", "-q", "-b", "main")
    git(checkout, "config", "user.name", "Tester")
    git(checkout, "config", "user.email", "tester@example.com")
    git(checkout, "config", "commit.gpgsign", "false")
    git(checkout, "commit", "--quiet", "--allow-empty", "--message", "Start")
    git(checkout, "checkout", "--quiet", "-b", "develop")
    a_commit(checkout, "T1.01")
    git(checkout, "checkout", "--quiet", "-b", "feature/T1.02")
    a_commit(checkout, "T1.02")
    git(checkout, "checkout", "--quiet", "main")

    pending = asyncio.run(HandoffFile(checkout, "T1.03").folder())
    recorder = JournalRecorder(pending.parent.parent.parent, "T1.03")
    recorder.begin(["docs/tickets/T1.03/"], [{"id": "K01", "title": "One", "brief": "Build K01."}])

    folder = checkout / "docs" / "tickets" / "T1.04"
    folder.mkdir(parents=True)
    (folder / "PLAN.md").write_text("Any text.\n", encoding="utf-8")
    return checkout


@pytest.fixture
def register() -> BoardRegister:
    return BoardRegister(
        items=[
            BoardRecord(
                roadmap_id=roadmap_id,
                kind=kind,
                title=f"Title of {roadmap_id}",
                tool_id=f"#{number}",
                parent=parent,
                blocked_by=blocked_by,
            )
            for number, (roadmap_id, kind, parent, blocked_by) in enumerate(ROWS, start=1)
        ]
    )
