from __future__ import annotations

import asyncio
import re
from pathlib import Path
from typing import ClassVar, List, Tuple

import pytest

from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestAgentRunScratch:
    VARIABLES: ClassVar[Tuple[str, ...]] = ("TEMP", "TMP", "TMPDIR")
    WRITE_AND_REPORT: ClassVar[str] = """\
import os
import tempfile

handle, path = tempfile.mkstemp()
os.close(handle)
for name in ("TEMP", "TMP", "TMPDIR"):
    print(os.environ.get(name, ""))
print(path)
"""

    def _session(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        session = tmp_path / "session"
        session.mkdir()
        for name in self.VARIABLES:
            monkeypatch.setenv(name, str(session))
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.setenv("USERPROFILE", str(tmp_path / "home"))
        return session

    def _in_worktree(self, request: AgentRequest, tmp_path: Path) -> AgentRequest:
        worktree = tmp_path / "worktree"
        worktree.mkdir()
        return request.model_copy(update={"worktree": str(worktree)})

    def _run(self, request: AgentRequest, script: str = "print('done')") -> AgentRun:
        return AgentRunFactory(StandInAiToolAdapter(script=script), request).create()

    def _assert_is_a_folder_of_the_run(self, folder: Path, shared: Path, task_id: str) -> None:
        assert folder.parent == shared
        assert re.fullmatch(rf"{re.escape(task_id)}-[0-9a-f]{{32}}", folder.name)

    def test_the_agent_sees_the_scratch_folder_of_its_run_as_its_temporary_folder(
        self, request_in_tmp: AgentRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        session = self._session(tmp_path, monkeypatch)
        agent_request = self._in_worktree(request_in_tmp, tmp_path)
        run = self._run(agent_request, self.WRITE_AND_REPORT)

        asyncio.run(run.execute())

        assert run.result is not None
        lines = run.result.output.text.splitlines()
        folder = Path(lines[0])
        self._assert_is_a_folder_of_the_run(folder, tmp_path / "worktree.tmp", agent_request.task_id)
        assert [Path(line) for line in lines[1:3]] == [folder, folder]
        assert Path(lines[3]).parent == folder
        assert list(session.iterdir()) == []

    def test_a_file_written_in_the_scratch_folder_is_gone_after_close(
        self, request_in_tmp: AgentRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        session = self._session(tmp_path, monkeypatch)
        agent_request = self._in_worktree(request_in_tmp, tmp_path)
        run = self._run(agent_request, self.WRITE_AND_REPORT)
        shared = tmp_path / "worktree.tmp"

        async def scenario() -> Path:
            await run.initialize()
            await run.run()
            assert run.result is not None
            written = Path(run.result.output.text.splitlines()[3])
            assert written.is_file()
            await run.close()
            return written

        written = asyncio.run(scenario())

        self._assert_is_a_folder_of_the_run(written.parent, shared, agent_request.task_id)
        assert not written.exists()
        assert not shared.exists()
        assert list(session.iterdir()) == []

    def test_two_runs_of_one_worktree_keep_their_own_folders(
        self, request_in_tmp: AgentRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._session(tmp_path, monkeypatch)
        agent_request = self._in_worktree(request_in_tmp, tmp_path)
        first, second = self._run(agent_request), self._run(agent_request)
        shared = tmp_path / "worktree.tmp"

        async def scenario() -> None:
            await first.initialize()
            await second.initialize()
            first_folder, second_folder = first.scratch.path, second.scratch.path
            self._assert_is_a_folder_of_the_run(first_folder, shared, agent_request.task_id)
            self._assert_is_a_folder_of_the_run(second_folder, shared, agent_request.task_id)
            assert first_folder != second_folder
            kept = second_folder / "kept.txt"
            kept.write_text("of the second run", encoding="utf-8")

            await first.close()

            assert not first_folder.exists()
            assert kept.read_text(encoding="utf-8") == "of the second run"
            await second.close()
            assert not second_folder.exists()

        asyncio.run(scenario())

    def test_close_before_initialize_removes_nothing_that_already_existed(
        self, request_in_tmp: AgentRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._session(tmp_path, monkeypatch)
        agent_request = self._in_worktree(request_in_tmp, tmp_path)
        own = tmp_path / "worktree.tmp" / "notes" / "own.txt"
        own.parent.mkdir(parents=True)
        own.write_text("of the person", encoding="utf-8")

        asyncio.run(self._run(agent_request).close())

        assert own.read_text(encoding="utf-8") == "of the person"

    @pytest.mark.parametrize("content", [[], ["own.txt"]])
    def test_a_shared_folder_that_existed_before_the_run_is_left_in_place(
        self,
        request_in_tmp: AgentRequest,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        content: List[str],
    ) -> None:
        self._session(tmp_path, monkeypatch)
        agent_request = self._in_worktree(request_in_tmp, tmp_path)
        shared = tmp_path / "worktree.tmp"
        shared.mkdir()
        for name in content:
            (shared / name).write_text("of the person", encoding="utf-8")
        run = self._run(agent_request)

        asyncio.run(run.execute())

        self._assert_is_a_folder_of_the_run(run.scratch.path, shared, agent_request.task_id)
        assert shared.is_dir()
        assert [path.name for path in shared.iterdir()] == content
