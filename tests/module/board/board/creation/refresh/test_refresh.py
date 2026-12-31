from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import LinkKind
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.module.board.board.creation.creation import BoardCreation
from hscaffold.module.board.board.file.file import BoardFile
from tests.module.board.board.creation.stand_in_tool import StandInTool
from tests.module.board.board.sample_roadmap import SampleRoadmap


class TestBoardRefresh:
    def _rewrite(self, root: Path, page: str, old: str, new: str) -> None:
        path = root / SampleRoadmap.PHASES_FOLDER / page
        text = path.read_text(encoding="utf-8")
        assert old in text
        path.write_text(text.replace(old, new), encoding="utf-8")

    def _rename_first_ticket(self, root: Path) -> None:
        self._rewrite(root, SampleRoadmap.PAGE_ONE, "| T1.01 Repository |", "| T1.01 Workspace |")

    def _created(self, root: Path, tool: StandInTool, console: TerminalConsole) -> None:
        asyncio.run(BoardCreation(root, console=console, adapter=tool).create())
        tool.writes.clear()
        tool.calls.clear()
        tool.links.clear()

    def _refresh(self, root: Path, tool: StandInTool, console: TerminalConsole, dry_run: bool = False) -> BoardCreation:
        refresh = BoardCreation(root, dry_run=dry_run, console=console, adapter=tool)
        asyncio.run(refresh.create())
        return refresh

    def _output(self, capsys: pytest.CaptureFixture[str]) -> str:
        return " ".join(capsys.readouterr().out.split())

    def _item_writes(self, tool: StandInTool) -> List[str]:
        return [name for name in tool.writes if name != "ensure_project"]

    def test_a_changed_title_updates_its_item_once_and_keeps_its_tool_id(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._created(root, tool, console)
        tool_id = tool.items["T1.01"].tool_id
        self._rename_first_ticket(root)
        capsys.readouterr()

        refresh = self._refresh(root, tool, console)

        assert tool.writes.count("update_item") == 1
        assert tool.items["T1.01"].title == "T1.01 Workspace"
        record = BoardFile(root).read().find("T1.01")
        assert record is not None
        assert record.title == "Workspace"
        assert record.tool_id == tool_id
        assert refresh.updated == 1
        assert refresh.created == 0
        assert BoardCreation.UPDATED_LINE.format(updated=1) in self._output(capsys)

    def test_a_new_ticket_is_created_and_linked_to_its_epic_and_its_prerequisite(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        self._created(root, tool, console)
        self._rewrite(root, SampleRoadmap.PAGE_ONE, "| T1.03, T1.04 |", "| T1.03, T1.04, T1.05 |")
        self._rewrite(
            root,
            SampleRoadmap.PAGE_ONE,
            "| Checks pass |\n",
            "| Checks pass |\n| T1.05 Docs | Docs | `src/g/` | Docs written |\n",
        )
        self._rewrite(root, "gantt/ticket-graph.json", '"T1.01": {', '"T1.05": {"deps": ["T1.01"]},\n    "T1.01": {')

        refresh = self._refresh(root, tool, console)

        assert refresh.created == 1
        assert refresh.updated == 0
        assert tool.writes.count("create_item") == 1
        new_id = tool.items["T1.05"].tool_id
        assert (LinkKind.PARENT, new_id, tool.items["E1.2"].tool_id) in tool.links
        assert (LinkKind.BLOCKED_BY, new_id, tool.items["T1.01"].tool_id) in tool.links
        record = BoardFile(root).read().find("T1.05")
        assert record is not None
        assert record.tool_id == new_id

    def test_a_new_prerequisite_adds_only_its_blocked_by_link(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        self._created(root, tool, console)
        graph = root / SampleRoadmap.PHASES_FOLDER / "gantt" / "ticket-graph.json"
        changed = json.loads(graph.read_text(encoding="utf-8"))
        changed["tickets"]["T1.02"]["deps"].append("T1.04")
        graph.write_text(json.dumps(changed), encoding="utf-8")

        refresh = self._refresh(root, tool, console)

        link = (LinkKind.BLOCKED_BY, tool.items["T1.02"].tool_id, tool.items["T1.04"].tool_id)
        assert tool.links == [link]
        assert refresh.updated == 1
        record = BoardFile(root).read().find("T1.02")
        assert record is not None
        assert record.blocked_by == ["T1.01", "T1.04"]

    def test_the_labels_and_assignee_a_person_added_are_kept(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        self._created(root, tool, console)
        person = ToolAccount(id="u1", display_name="A person")
        tool.items["T1.01"] = tool.items["T1.01"].model_copy(update={"labels": ["mine"], "assignee": person})
        self._rename_first_ticket(root)

        refresh = self._refresh(root, tool, console)

        assert refresh.updated == 1
        assert tool.items["T1.01"].labels == ["mine"]
        assert tool.items["T1.01"].assignee == person
        assert not {"assign", "unassign", "remove_label"} & set(tool.calls)

    def test_a_second_refresh_creates_and_updates_nothing(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        self._created(root, tool, console)
        self._rename_first_ticket(root)
        self._refresh(root, tool, console)
        tool.writes.clear()
        before = BoardFile(root).path().read_bytes()

        second = self._refresh(root, tool, console)

        assert second.updated == 0
        assert second.created == 0
        assert self._item_writes(tool) == []
        assert BoardFile(root).path().read_bytes() == before

    def test_a_dry_run_writes_nothing_and_says_how_many_items_would_be_updated(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._created(root, tool, console)
        self._rename_first_ticket(root)
        before = BoardFile(root).path().read_bytes()
        capsys.readouterr()

        self._refresh(root, tool, console, dry_run=True)

        assert tool.writes == []
        assert tool.items["T1.01"].title == "T1.01 Repository"
        assert BoardFile(root).path().read_bytes() == before
        assert BoardCreation.DRY_RUN_UPDATE_LINE.format(updated=1) in self._output(capsys)

    def test_a_dry_run_with_nothing_changed_announces_no_update(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._created(root, tool, console)
        capsys.readouterr()

        refresh = self._refresh(root, tool, console, dry_run=True)

        assert refresh.updated == 0
        assert tool.writes == []
        assert "would be updated" not in self._output(capsys)

    def test_an_item_whose_page_left_the_roadmap_is_neither_updated_closed_nor_removed(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        self._created(root, tool, console)
        gone = ["P2", "E2.1", "T2.01", "T2.02"]
        register = BoardFile(root).read()
        records = [register.find(roadmap_id) for roadmap_id in gone]
        items = [tool.items[roadmap_id] for roadmap_id in gone]
        (root / SampleRoadmap.PHASES_FOLDER / SampleRoadmap.PAGE_TWO).unlink()
        self._rename_first_ticket(root)

        refresh = self._refresh(root, tool, console)

        assert refresh.updated == 1
        assert tool.writes.count("update_item") == 1
        assert "close_item" not in tool.calls
        assert [tool.items[roadmap_id] for roadmap_id in gone] == items
        assert [BoardFile(root).read().find(roadmap_id) for roadmap_id in gone] == records
