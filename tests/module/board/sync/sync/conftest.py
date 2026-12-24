from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from tests.module.board.move.conftest import HARNESS_YAML
from tests.module.board.move.stand_in_tool import StandInTool

# Each row: roadmap id, kind, parent, prerequisites and the column the repository gives. Tool ids follow the order.
ROWS: List[Tuple[str, BoardItemKind, Optional[str], List[str], TicketState]] = [
    ("P1", BoardItemKind.PHASE, None, [], TicketState.RUNNING),
    ("E1.1", BoardItemKind.EPIC, "P1", [], TicketState.RUNNING),
    ("E1.2", BoardItemKind.EPIC, "P1", [], TicketState.READY),
    ("T1.01", BoardItemKind.TICKET, "E1.1", [], TicketState.DONE),
    ("T1.02", BoardItemKind.TICKET, "E1.1", [], TicketState.IN_REVIEW),
    ("T1.03", BoardItemKind.TICKET, "E1.1", [], TicketState.PLANNED),
    ("T1.04", BoardItemKind.TICKET, "E1.2", ["T1.01"], TicketState.READY),
    ("T1.05", BoardItemKind.TICKET, "E1.2", ["T1.02"], TicketState.BACKLOG),
]


def git(root: Path, *arguments: str) -> str:
    done = subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True)
    return done.stdout.strip()


def commit_on(root: Path, branch: str, ticket_id: str) -> None:
    """Add an empty commit of a ticket to a branch without checking it out."""
    tree = git(root, "rev-parse", f"{branch}^{{tree}}")
    commit = git(root, "commit-tree", tree, "-p", branch, "-m", f"{ticket_id}: Title of {ticket_id}")
    git(root, "update-ref", f"refs/heads/{branch}", commit)


@pytest.fixture
def adapter_id() -> str:
    return "github-projects"


@pytest.fixture
def make_root(tmp_path: Path) -> Callable[..., Path]:
    def build(tool: str, columns: Optional[Dict[str, str]] = None, board: bool = True, close_done: bool = True) -> Path:
        folder = tmp_path / "project"
        folder.mkdir()
        mapping = ""
        if columns:
            mapping = "  columns:\n" + "".join(f"    {key}: {value}\n" for key, value in columns.items())
        text = HARNESS_YAML.format(tool=tool, columns=mapping, board="true" if board else "false")
        if not close_done:
            text += "board:\n  close-done: false\n"
        (folder / "harness.yaml").write_text(text, encoding="utf-8")
        records = [
            BoardRecord(
                roadmap_id=roadmap_id,
                kind=kind,
                title=f"Title of {roadmap_id}",
                tool_id=f"#{number}",
                parent=parent,
                blocked_by=blocked_by,
                milestone="P1" if kind is BoardItemKind.PHASE else None,
            )
            for number, (roadmap_id, kind, parent, blocked_by, _) in enumerate(ROWS, start=1)
        ]
        BoardFile(folder).write(BoardRegister(items=records))
        plan = folder / "docs" / "tickets" / "T1.03" / "PLAN.md"
        plan.parent.mkdir(parents=True)
        plan.write_text("# Plan of T1.03\n", encoding="utf-8")
        for arguments in (
            ["init", "--quiet", "--initial-branch", "main"],
            ["config", "user.name", "Tester"],
            ["config", "user.email", "tester@example.com"],
            ["config", "commit.gpgsign", "false"],
            ["add", "--all"],
            ["commit", "--quiet", "--message", "Start"],
            ["branch", "develop"],
            ["branch", "feature/T1.02"],
        ):
            git(folder, *arguments)
        commit_on(folder, "develop", "T1.01")
        commit_on(folder, "feature/T1.02", "T1.02")
        return folder

    return build


@pytest.fixture
def merge() -> Callable[..., None]:
    def build(root: Path, *ticket_ids: str) -> None:
        for ticket_id in ticket_ids:
            commit_on(root, "develop", ticket_id)

    return build


@pytest.fixture
def make_tool() -> Callable[..., StandInTool]:
    def build(adapter_id: str) -> StandInTool:
        tool_class = type("StandInOfAdapter", (StandInTool,), {"ID": adapter_id, "DISPLAY_NAME": adapter_id})
        tool = tool_class()
        for number, (roadmap_id, kind, parent, blocked_by, column) in enumerate(ROWS, start=1):
            assignee = None
            if kind is BoardItemKind.TICKET:
                assignee = ToolAccount(id="u-1", display_name="Ada", handle="ada")
            tool.add_item(
                BoardItem(
                    roadmap_id=roadmap_id,
                    kind=kind,
                    title=f"Title of {roadmap_id}",
                    tool_id=f"#{number}",
                    parent=parent,
                    blocked_by=blocked_by,
                    column=column,
                    closed=roadmap_id == "T1.01",
                    assignee=assignee,
                    milestone="P1" if kind is BoardItemKind.PHASE else None,
                )
            )
        return tool

    return build


@pytest.fixture
def root(adapter_id: str, make_root: Callable[..., Path]) -> Path:
    return make_root(adapter_id)


@pytest.fixture
def tool(adapter_id: str, make_tool: Callable[..., StandInTool]) -> StandInTool:
    return make_tool(adapter_id)


@pytest.fixture
def console() -> TerminalConsole:
    return TerminalConsole()
