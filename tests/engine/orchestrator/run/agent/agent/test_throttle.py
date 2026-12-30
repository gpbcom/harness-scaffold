from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Optional, Type

import pytest

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentOutputUnreadable,
    SEAgentRunError,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestAgentRunThrottle:
    def _config(self) -> OrchestratorThrottleConfig:
        return OrchestratorThrottleConfig.model_validate(
            {"max-running": 1, "max-starts-per-minute": 0, "wait-limit-s": 1}
        )

    def _throttle(
        self, folder: Path, config: Optional[OrchestratorThrottleConfig], wait_limit_s: Optional[int] = None
    ) -> MachineThrottle:
        if config is not None and wait_limit_s is not None:
            config = config.model_copy(update={"wait_limit_s": wait_limit_s})
        return MachineThrottle(
            config,
            repository=str(folder),
            credit=CreditCheck(CreditPolicy(), folder=folder / "credits"),
            folder=folder / "throttle",
            poll_interval_s=0.05,
        )

    def _holding_script(self, started: Path, release: Path) -> str:
        return (
            "import time\nfrom pathlib import Path\n"
            f"Path({str(started)!r}).write_text('started', encoding='utf-8')\n"
            f"while not Path({str(release)!r}).exists():\n"
            "    time.sleep(0.05)\n"
            "print('done')"
        )

    def _assert_the_slot_is_free(self, folder: Path) -> None:
        observer = self._throttle(folder, self._config())
        assert observer.state().running == 0
        slot = observer.try_take("T9.99")
        assert isinstance(slot, ThrottleSlot)
        observer.give_back(slot)

    def test_a_run_holds_its_slot_while_the_agent_runs_and_gives_it_back(
        self, request_in_tmp: AgentRequest, tmp_path: Path
    ) -> None:
        started, release = tmp_path / "started.txt", tmp_path / "release.txt"
        adapter = StandInAiToolAdapter(script=self._holding_script(started, release))
        run = AgentRunFactory(adapter, request_in_tmp, self._throttle(tmp_path, self._config())).create()
        observer = self._throttle(tmp_path, self._config())

        async def scenario() -> int:
            task = asyncio.create_task(run.execute())
            while not started.exists() and not task.done():
                await asyncio.sleep(0.02)
            running = observer.state().running
            release.write_text("go", encoding="utf-8")
            await task
            return running

        running = asyncio.run(scenario())

        assert running == 1
        assert run.slot is not None
        assert run.slot.slot_id is not None
        assert not run.slot.forced
        self._assert_the_slot_is_free(tmp_path)

    def test_a_second_run_waits_until_the_first_ends(
        self, request_in_tmp: AgentRequest, tmp_path: Path, plain_text_script: str
    ) -> None:
        config = self._config()
        marker = tmp_path / "second.txt"
        script = f"from pathlib import Path\nPath({str(marker)!r}).write_text('x', encoding='utf-8')\nprint('done')"
        folders = [tmp_path / "first", tmp_path / "second"]
        for folder in folders:
            folder.mkdir()
        first_request = request_in_tmp.model_copy(update={"worktree": str(folders[0])})
        second_request = request_in_tmp.model_copy(update={"task_id": "T9.02", "worktree": str(folders[1])})
        second_throttle = self._throttle(tmp_path, config, wait_limit_s=30)
        first = AgentRunFactory(
            StandInAiToolAdapter(script=plain_text_script),
            first_request,
            self._throttle(tmp_path, config, wait_limit_s=30),
        ).create()
        second = AgentRunFactory(StandInAiToolAdapter(script=script), second_request, second_throttle).create()

        async def scenario() -> None:
            await first.initialize()
            task = asyncio.create_task(second.execute())
            await asyncio.sleep(0.5)
            assert second.slot is None
            assert not marker.exists()
            assert [wait.task for wait in second_throttle.waiting] == ["T9.02"]
            await first.close()
            await task

        asyncio.run(scenario())

        assert marker.exists()
        assert second.slot is not None
        assert not second.slot.forced
        self._assert_the_slot_is_free(tmp_path)

    @pytest.mark.parametrize(
        ("script_name", "timeout_s", "raised"),
        [("exit_one_script", 30, SEAgentOutputUnreadable), ("sleeping_script", 1, SEAgentTimeout)],
    )
    def test_the_slot_is_given_back_when_the_agent_ends_on_an_error(
        self,
        request_in_tmp: AgentRequest,
        tmp_path: Path,
        request: pytest.FixtureRequest,
        script_name: str,
        timeout_s: int,
        raised: Type[SEAgentRunError],
    ) -> None:
        adapter = StandInAiToolAdapter(script=request.getfixturevalue(script_name))
        run = AgentRunFactory(
            adapter,
            request_in_tmp.model_copy(update={"timeout_s": timeout_s}),
            self._throttle(tmp_path, self._config()),
        ).create()

        with pytest.raises(raised):
            asyncio.run(run.execute())

        assert run.slot is not None
        assert run.slot.slot_id is not None
        self._assert_the_slot_is_free(tmp_path)

    def test_the_slot_is_given_back_when_initialize_fails_after_taking_it(
        self, request_in_tmp: AgentRequest, tmp_path: Path
    ) -> None:
        worktree = tmp_path / "worktree"
        worktree.mkdir()
        (tmp_path / "worktree.tmp").write_text("a file where the scratch folder goes", encoding="utf-8")
        run = AgentRunFactory(
            StandInAiToolAdapter(),
            request_in_tmp.model_copy(update={"worktree": str(worktree)}),
            self._throttle(tmp_path, self._config()),
        ).create()

        with pytest.raises(SEAgentUnavailable):
            asyncio.run(run.execute())

        assert run.slot is not None
        assert run.slot.slot_id is not None
        assert run.process is None
        self._assert_the_slot_is_free(tmp_path)

    def test_a_tool_that_cannot_run_takes_no_slot(self, request_in_tmp: AgentRequest, tmp_path: Path) -> None:
        adapter = StandInAiToolAdapter(executable=str(tmp_path / "missing-tool"))
        run = AgentRunFactory(adapter, request_in_tmp, self._throttle(tmp_path, self._config())).create()

        with pytest.raises(SEAgentUnavailable):
            asyncio.run(run.execute())

        assert run.slot is None
        self._assert_the_slot_is_free(tmp_path)

    def test_past_the_wait_limit_the_agent_starts_with_a_forced_slot_and_a_warning(
        self,
        request_in_tmp: AgentRequest,
        tmp_path: Path,
        plain_text_script: str,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        holder = self._throttle(tmp_path, self._config())
        held = holder.try_take("T9.50")
        assert isinstance(held, ThrottleSlot)
        adapter = StandInAiToolAdapter(script=plain_text_script)
        run = AgentRunFactory(adapter, request_in_tmp, self._throttle(tmp_path, self._config())).create()

        with caplog.at_level(logging.WARNING):
            asyncio.run(run.execute())

        assert run.slot is not None
        assert run.slot.forced
        assert run.slot.slot_id is None
        assert run.result is not None
        assert run.result.status == AgentStatus.DONE
        assert any(
            record.levelno == logging.WARNING and record.name == "hscaffold.engine.orchestrator.run.agent.agent"
            for record in caplog.records
        )
        assert holder.state().running == 1
        holder.give_back(held)

    def test_with_no_throttle_settings_no_slot_is_written(
        self, request_in_tmp: AgentRequest, tmp_path: Path, plain_text_script: str
    ) -> None:
        adapter = StandInAiToolAdapter(script=plain_text_script)
        run = AgentRunFactory(adapter, request_in_tmp, self._throttle(tmp_path, None)).create()

        asyncio.run(run.execute())

        assert run.slot is not None
        assert run.slot.slot_id is None
        assert not run.slot.forced
        assert not (tmp_path / "throttle").exists()

    def test_close_before_initialize_and_twice_gives_nothing_back(
        self, request_in_tmp: AgentRequest, tmp_path: Path
    ) -> None:
        throttle = self._throttle(tmp_path, self._config())
        run = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp, throttle).create()

        async def scenario() -> None:
            await run.close()
            await run.close()

        asyncio.run(scenario())

        assert run.slot is None
