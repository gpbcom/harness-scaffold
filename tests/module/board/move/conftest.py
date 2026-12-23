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
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from tests.module.board.move.stand_in_tool import StandInTool

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: plain
project-management:
  tool: {tool}
{columns}ai-tools:
  - {{id: claude-code, scope: project}}
modules:
  tickets: true
  specs: true
  board: {board}
"""
ADAPTER_IDS = ["github-projects", "jira", "gitlab", "linear", "notion", "shortcut", "trello"]
ROWS: List[Tuple[str, BoardItemKind, Optional[str]]] = [
    ("P1", BoardItemKind.PHASE, None),
    ("E1.1", BoardItemKind.EPIC, "P1"),
    ("E1.2", BoardItemKind.EPIC, "P1"),
    ("T1.01", BoardItemKind.TICKET, "E1.1"),
    ("T1.02", BoardItemKind.TICKET, "E1.1"),
    ("T1.03", BoardItemKind.TICKET, "E1.2"),
]


@pytest.fixture(params=ADAPTER_IDS)
def adapter_id(request: pytest.FixtureRequest) -> str:
    return str(request.param)


@pytest.fixture
def make_tool() -> Callable[..., StandInTool]:
    def build(adapter_id: str) -> StandInTool:
        tool_class = type("StandInOfAdapter", (StandInTool,), {"ID": adapter_id, "DISPLAY_NAME": adapter_id})
        tool = tool_class()
        for number, (roadmap_id, kind, parent) in enumerate(ROWS, start=1):
            assignee = ToolAccount(id="u-1", display_name="Ada", handle="ada") if roadmap_id == "T1.01" else None
            tool.add_item(
                BoardItem(
                    roadmap_id=roadmap_id,
                    kind=kind,
                    title=f"Title of {roadmap_id}",
                    tool_id=f"#{number}",
                    parent=parent,
                    assignee=assignee,
                    milestone="P1" if kind is BoardItemKind.PHASE else None,
                )
            )
        return tool

    return build


@pytest.fixture
def make_root() -> Callable[..., Path]:
    def build(folder: Path, tool: str, columns: Optional[Dict[str, str]] = None, board: bool = True) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        mapping = ""
        if columns:
            mapping = "  columns:\n" + "".join(f"    {key}: {value}\n" for key, value in columns.items())
        text = HARNESS_YAML.format(tool=tool, columns=mapping, board="true" if board else "false")
        (folder / "harness.yaml").write_text(text, encoding="utf-8")
        records = [
            BoardRecord(
                roadmap_id=roadmap_id,
                kind=kind,
                title=f"Title of {roadmap_id}",
                tool_id=f"#{number}",
                parent=parent,
                milestone="P1" if kind is BoardItemKind.PHASE else None,
            )
            for number, (roadmap_id, kind, parent) in enumerate(ROWS, start=1)
        ]
        BoardFile(folder).write(BoardRegister(items=records))
        for arguments in (
            ["init", "--quiet"],
            ["config", "user.name", "Tester"],
            ["config", "user.email", "tester@example.com"],
            ["config", "commit.gpgsign", "false"],
            ["add", "--all"],
            ["commit", "--quiet", "--message", "Start"],
        ):
            subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True)
        return folder

    return build


@pytest.fixture
def root(tmp_path: Path, adapter_id: str, make_root: Callable[..., Path]) -> Path:
    return make_root(tmp_path / "project", adapter_id)


@pytest.fixture
def tool(adapter_id: str, make_tool: Callable[..., StandInTool]) -> StandInTool:
    return make_tool(adapter_id)


@pytest.fixture
def console() -> TerminalConsole:
    return TerminalConsole()
