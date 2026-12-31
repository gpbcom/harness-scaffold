from __future__ import annotations

import logging
from io import StringIO
from pathlib import Path
from typing import List, Optional, Tuple, Type, Union

import pytest

from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.module.board.schedule.guide.guide import ScheduleGuide
from hscaffold.module.board.schedule.catalog.catalog import BoardScheduleCatalogSection
from hscaffold.module.board.schedule.exception import SEScheduleNoSchedulerError
from hscaffold.module.board.schedule.schedule import BoardSchedule
from tests.module.board.schedule.schedule.helpers import a_catalog, a_console, the_adapters, the_tree


class TestScheduleGuides:
    FOLDER_SENTENCE = "Run it in the project's folder, not in an app worktree: the engine makes its own worktrees."

    def _schedule(
        self, root: Path, adapters: Optional[List[AiToolAdapter]] = None, out: Optional[StringIO] = None
    ) -> BoardSchedule:
        return BoardSchedule(
            root,
            adapters=the_adapters() if adapters is None else adapters,
            console=a_console(StringIO() if out is None else out),
        )

    def _text(self, schedule: BoardSchedule, guide: ScheduleGuide) -> str:
        return "\n".join(schedule.lines(guide))

    def test_one_guide_is_given_for_each_tool_with_a_scheduler_in_adapter_order(self, tmp_path: Path) -> None:
        guides = self._schedule(tmp_path).guides()

        assert [guide.tool for guide in guides] == ["claude-code", "codex"]

    def test_the_order_of_the_adapters_is_the_order_of_the_guides(self, tmp_path: Path) -> None:
        guides = self._schedule(tmp_path, [CodexAdapter(), ClaudeCodeAdapter()]).guides()

        assert [guide.tool for guide in guides] == ["codex", "claude-code"]

    @pytest.mark.parametrize("adapter_class", [ClaudeCodeAdapter, CodexAdapter])
    def test_a_guide_holds_the_scheduler_and_the_steps_of_its_adapter(
        self, tmp_path: Path, adapter_class: Type[Union[ClaudeCodeAdapter, CodexAdapter]]
    ) -> None:
        guide = self._schedule(tmp_path, [adapter_class()]).guides()[0]

        assert guide.tool == adapter_class.ID
        assert guide.display_name == adapter_class.DISPLAY_NAME
        assert guide.scheduler == adapter_class().desktop_profile().scheduler
        assert guide.steps == list(adapter_class.SCHEDULER_STEPS)
        assert guide.steps

    def test_the_folder_of_a_guide_is_the_resolved_project_root(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()

        guides = self._schedule(project / ".." / "project").guides()

        assert [guide.folder for guide in guides] == [str(project.resolve())] * 2

    def test_the_task_of_a_guide_comes_from_the_shipped_catalogue(self, tmp_path: Path) -> None:
        catalog = BoardScheduleCatalogSection().read()

        guides = self._schedule(tmp_path).guides()

        for guide in guides:
            assert guide.task_name == "hscaffold-babysit"
            assert "board-babysit" in guide.prompt
            assert "\n" not in guide.prompt
            assert guide.schedule == "hourly on weekdays"
            assert guide.prompt == catalog.prompt
            assert guide.permissions == catalog.permissions
            assert guide.always_allow == catalog.always_allow

    def test_a_given_catalogue_replaces_the_shipped_one(self, tmp_path: Path) -> None:
        catalog = a_catalog(["sample-tool status"])
        schedule = BoardSchedule(tmp_path, adapters=[ClaudeCodeAdapter()], catalog=catalog)

        guide = schedule.guides()[0]

        assert (guide.task_name, guide.prompt, guide.schedule) == (catalog.task_name, catalog.prompt, catalog.schedule)
        assert guide.permissions == catalog.permissions
        assert guide.always_allow == ["sample-tool status"]

    def test_a_chosen_tool_gives_only_its_guide(self, tmp_path: Path) -> None:
        guides = self._schedule(tmp_path).guides("codex")

        assert [guide.tool for guide in guides] == ["codex"]

    @pytest.mark.parametrize(
        ("adapter_classes", "tool"),
        [
            ((ClaudeCodeAdapter, CodexAdapter, GeminiAdapter), "gemini"),
            ((GeminiAdapter,), None),
        ],
    )
    def test_a_tool_without_a_scheduler_is_refused_and_the_replacement_is_named(
        self,
        tmp_path: Path,
        adapter_classes: Tuple[Type[AiToolAdapter], ...],
        tool: Optional[str],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        schedule = self._schedule(tmp_path, [adapter_class() for adapter_class in adapter_classes])

        with pytest.raises(SEScheduleNoSchedulerError) as raised:
            schedule.guides(tool)

        message = str(raised.value)
        assert "scheduled-run" in message
        assert "board-babysit" in message
        assert "by hand" in message
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_the_lines_of_a_guide_show_the_task_and_every_step(self, tmp_path: Path) -> None:
        schedule = self._schedule(tmp_path)

        for guide in schedule.guides():
            lines = schedule.lines(guide)
            text = "\n".join(lines)

            for value in (guide.task_name, guide.prompt, guide.folder, guide.schedule):
                assert value in text
            for number, step in enumerate(guide.steps, start=1):
                assert any(step in line and line.strip().startswith(str(number)) for line in lines)
            for permission in guide.permissions:
                assert permission in text

    def test_the_lines_say_to_run_the_task_in_the_folder_of_the_project(self, tmp_path: Path) -> None:
        schedule = self._schedule(tmp_path)

        for guide in schedule.guides():
            assert self.FOLDER_SENTENCE in self._text(schedule, guide)

    def test_only_the_read_only_commands_are_always_allowed(self, tmp_path: Path) -> None:
        schedule = self._schedule(tmp_path)

        for guide in schedule.guides():
            text = self._text(schedule, guide)

            assert guide.always_allow == ["hscaffold board watch", "hscaffold doctor"]
            assert "always allow" in text.lower()
            assert "hscaffold board watch" in text
            assert "hscaffold doctor" in text
            assert "hscaffold *" not in text

    def test_the_advice_names_only_the_entries_of_the_catalogue(self, tmp_path: Path) -> None:
        schedule = BoardSchedule(tmp_path, adapters=[CodexAdapter()], catalog=a_catalog(["sample-tool status"]))

        text = self._text(schedule, schedule.guides()[0])

        assert "sample-tool status" in text
        assert "hscaffold doctor" not in text
        assert "hscaffold board watch" not in text

    def test_show_prints_every_line_of_every_guide_and_returns_zero(self, tmp_path: Path) -> None:
        out = StringIO()
        schedule = self._schedule(tmp_path, out=out)

        code = schedule.show()

        assert code == 0
        printed = out.getvalue()
        for guide in schedule.guides():
            for line in schedule.lines(guide):
                assert line in printed

    def test_show_of_one_tool_prints_only_its_steps(self, tmp_path: Path) -> None:
        out = StringIO()

        code = self._schedule(tmp_path, out=out).show("codex")

        assert code == 0
        printed = out.getvalue()
        assert all(step in printed for step in CodexAdapter.SCHEDULER_STEPS)
        assert not any(step in printed for step in ClaudeCodeAdapter.SCHEDULER_STEPS)

    def test_no_file_is_written(self, tmp_path: Path) -> None:
        (tmp_path / "kept.txt").write_text("kept", encoding="utf-8")
        before = the_tree(tmp_path)
        schedule = self._schedule(tmp_path)

        schedule.show()

        assert the_tree(tmp_path) == before
        assert (tmp_path / "kept.txt").read_text(encoding="utf-8") == "kept"
