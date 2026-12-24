from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from tests.module.board.move.conftest import HARNESS_YAML
from tests.module.board.move.move.waiting.stand_in_paced import StandInPacedTool

Row = Tuple[str, BoardItemKind, Optional[str], List[str]]


@pytest.fixture
def rows() -> List[Row]:
    return [
        ("P1", BoardItemKind.PHASE, None, []),
        ("E1.1", BoardItemKind.EPIC, "P1", []),
        ("T1.01", BoardItemKind.TICKET, "E1.1", []),
        ("T1.02", BoardItemKind.TICKET, "E1.1", ["T1.01"]),
        ("T1.03", BoardItemKind.TICKET, "E1.1", ["T1.01"]),
        ("T1.04", BoardItemKind.TICKET, "E1.1", ["T1.01", "T1.05"]),
        ("T1.05", BoardItemKind.TICKET, "E1.1", []),
        ("T1.06", BoardItemKind.TICKET, "E1.1", []),
    ]


@pytest.fixture
def make_project() -> Callable[..., Path]:
    def build(folder: Path, rows: List[Row], tool: str) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        text = HARNESS_YAML.format(tool=tool, columns="", board="true")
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
            for number, (roadmap_id, kind, parent, blocked_by) in enumerate(rows, start=1)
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
def make_paced_tool() -> Callable[..., StandInPacedTool]:
    def build(adapter_id: str, rows: List[Row]) -> StandInPacedTool:
        tool_class = type("StandInPacedOfAdapter", (StandInPacedTool,), {"ID": adapter_id, "DISPLAY_NAME": adapter_id})
        tool = tool_class()
        for number, (roadmap_id, kind, parent, _) in enumerate(rows, start=1):
            tool.add_item(
                BoardItem(
                    roadmap_id=roadmap_id,
                    kind=kind,
                    title=f"Title of {roadmap_id}",
                    tool_id=f"#{number}",
                    parent=parent,
                    milestone="P1" if kind is BoardItemKind.PHASE else None,
                )
            )
        return tool

    return build


@pytest.fixture
def root(tmp_path: Path, adapter_id: str, rows: List[Row], make_project: Callable[..., Path]) -> Path:
    return make_project(tmp_path / "project", rows, adapter_id)


@pytest.fixture
def tool(adapter_id: str, rows: List[Row], make_paced_tool: Callable[..., StandInPacedTool]) -> StandInPacedTool:
    return make_paced_tool(adapter_id, rows)
