from __future__ import annotations

# Standard library imports
import asyncio
import logging
import time
from datetime import UTC, timedelta
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentOutputUnreadable,
    SEAgentRunError,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus, AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestAgentRun:
    def _run(self, adapter: AiToolAdapter, request: AgentRequest) -> AgentResult:
        run = AgentRunFactory(adapter, request).create()
        asyncio.run(run.execute())
        assert run.result is not None
        return run.result

    def test_a_run_gives_the_task_id_the_text_and_the_done_status(
        self, request_in_tmp: AgentRequest, plain_text_script: str
    ) -> None:
        result = self._run(StandInAiToolAdapter(script=plain_text_script), request_in_tmp)
        assert (result.task_id, result.output.text, result.status) == ("T9.01", "All done.", AgentStatus.DONE)

    def test_a_run_starts_before_it_ends_and_both_times_are_utc(
        self, request_in_tmp: AgentRequest, plain_text_script: str
    ) -> None:
        result = self._run(StandInAiToolAdapter(script=plain_text_script), request_in_tmp)
        assert result.started <= result.ended
        assert result.started.utcoffset() == timedelta(0)
        assert result.ended.tzinfo == UTC

    def test_the_status_of_a_structured_answer_is_the_status_of_the_result(
        self, request_in_tmp: AgentRequest, blocked_script: str
    ) -> None:
        result = self._run(StandInAiToolAdapter(script=blocked_script), request_in_tmp)
        assert result.status == AgentStatus.BLOCKED

    def test_an_answer_without_a_status_is_done(self, request_in_tmp: AgentRequest, no_status_script: str) -> None:
        result = self._run(StandInAiToolAdapter(script=no_status_script), request_in_tmp)
        assert result.status == AgentStatus.DONE

    def test_the_prompt_reaches_the_tool_on_its_standard_input(self, request_in_tmp: AgentRequest) -> None:
        script = "import sys\nprint(sys.stdin.read().strip())"
        result = self._run(StandInAiToolAdapter(script=script), request_in_tmp)
        assert result.output.text == request_in_tmp.prompt

    def test_the_tool_runs_in_the_worktree_of_the_request(self, request_in_tmp: AgentRequest) -> None:
        script = "import os\nprint(os.getcwd())"
        result = self._run(StandInAiToolAdapter(script=script), request_in_tmp)
        assert result.output.text == str(Path(request_in_tmp.worktree).resolve())

    def test_only_the_lacks_of_the_run_capabilities_are_reported(
        self, request_in_tmp: AgentRequest, plain_text_script: str
    ) -> None:
        adapter = StandInAiToolAdapter(
            script=plain_text_script,
            lack_capabilities=[
                AdapterCapability.TIERS,
                AdapterCapability.TOOL_LIMITS,
                AdapterCapability.STRUCTURED_OUTPUT,
                AdapterCapability.HOOKS,
            ],
        )
        result = self._run(adapter, request_in_tmp)
        assert {lack.capability for lack in result.lacks} == {
            AdapterCapability.TIERS,
            AdapterCapability.TOOL_LIMITS,
            AdapterCapability.STRUCTURED_OUTPUT,
        }

    def test_a_run_without_lacks_reports_none(self, request_in_tmp: AgentRequest, plain_text_script: str) -> None:
        result = self._run(StandInAiToolAdapter(script=plain_text_script), request_in_tmp)
        assert result.lacks == []

    def test_each_lack_is_logged_at_warning_with_its_capability_and_the_adapter(
        self, request_in_tmp: AgentRequest, plain_text_script: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = StandInAiToolAdapter(
            script=plain_text_script, lack_capabilities=[AdapterCapability.TIERS, AdapterCapability.HOOKS]
        )
        with caplog.at_level(logging.DEBUG):
            self._run(adapter, request_in_tmp)
        warnings = [
            record.getMessage()
            for record in caplog.records
            if record.levelno == logging.WARNING and "tiers" in record.getMessage()
        ]
        assert len(warnings) == 1
        assert "stand-in" in warnings[0]
        assert not any("hooks" in record.getMessage() for record in caplog.records)

    def test_a_missing_executable_is_unavailable_and_says_to_sign_in(
        self, request_in_tmp: AgentRequest, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = StandInAiToolAdapter(executable="no-such-stand-in-tool-executable")
        with caplog.at_level(logging.DEBUG), pytest.raises(SEAgentUnavailable) as raised:
            self._run(adapter, request_in_tmp)
        assert "Stand-in Tool" in str(raised.value)
        assert "sign in" in str(raised.value)
        assert raised.value.tool == "Stand-in Tool"
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_a_missing_executable_starts_no_process(
        self, request_in_tmp: AgentRequest, tmp_path_factory: pytest.TempPathFactory
    ) -> None:
        marker = tmp_path_factory.mktemp("marker") / "started.txt"
        script = f"open({str(marker)!r}, 'w').close()"
        adapter = StandInAiToolAdapter(script=script, executable="no-such-stand-in-tool-executable")
        with pytest.raises(SEAgentUnavailable):
            self._run(adapter, request_in_tmp)
        assert not marker.exists()

    def test_an_adapter_without_a_headless_mode_is_unavailable(
        self, request_in_tmp: AgentRequest, plain_text_script: str
    ) -> None:
        adapter = StandInAiToolAdapter(script=plain_text_script, with_headless=False)
        with pytest.raises(SEAgentUnavailable) as raised:
            self._run(adapter, request_in_tmp)
        assert "Stand-in Tool" in str(raised.value)

    def test_an_unknown_tier_is_unavailable(self, request_in_tmp: AgentRequest, plain_text_script: str) -> None:
        adapter = StandInAiToolAdapter(
            script=plain_text_script, tier_models={AgentTier.STRONG: "big-model", AgentTier.LIGHT: "small-model"}
        )
        with pytest.raises(SEAgentUnavailable) as raised:
            self._run(adapter, request_in_tmp)
        assert "mid" in str(raised.value)

    @pytest.mark.parametrize("script_name", ["exit_one_script", "silent_script"])
    def test_a_failed_exit_or_an_empty_output_is_unreadable(
        self, request_in_tmp: AgentRequest, request: pytest.FixtureRequest, script_name: str
    ) -> None:
        adapter = StandInAiToolAdapter(script=request.getfixturevalue(script_name))
        with pytest.raises(SEAgentOutputUnreadable) as raised:
            self._run(adapter, request_in_tmp)
        assert raised.value.task_id == "T9.01"

    def test_every_refusal_is_an_agent_run_error_logged_at_error(
        self, request_in_tmp: AgentRequest, silent_script: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG), pytest.raises(SEAgentRunError):
            self._run(StandInAiToolAdapter(script=silent_script), request_in_tmp)
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_a_run_past_the_timeout_is_stopped_well_before_the_script_ends(
        self, request_in_tmp: AgentRequest, sleeping_script: str
    ) -> None:
        short = request_in_tmp.model_copy(update={"timeout_s": 1})
        started = time.monotonic()
        with pytest.raises(SEAgentTimeout) as raised:
            self._run(StandInAiToolAdapter(script=sleeping_script), short)
        assert time.monotonic() - started < 20
        assert "Stand-in Tool" in str(raised.value)
        assert "1" in str(raised.value)

    def test_a_grandchild_holding_the_pipes_does_not_keep_a_timed_out_run_waiting(
        self, request_in_tmp: AgentRequest, grandchild_script: str
    ) -> None:
        short = request_in_tmp.model_copy(update={"timeout_s": 1})
        started = time.monotonic()
        with pytest.raises(SEAgentTimeout):
            self._run(StandInAiToolAdapter(script=grandchild_script), short)
        assert time.monotonic() - started < 20

    def test_the_prompt_and_the_standard_output_are_never_logged(
        self, request_in_tmp: AgentRequest, done_script: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = StandInAiToolAdapter(script=done_script, lack_capabilities=[AdapterCapability.TIERS])
        with caplog.at_level(logging.DEBUG):
            result = self._run(adapter, request_in_tmp)
        logged: List[str] = [record.getMessage() for record in caplog.records]
        assert logged
        assert "STDOUT-MARKER-7763" in result.output.text
        assert not any("STDOUT-MARKER-7763" in line or "PROMPT-MARKER-4821" in line for line in logged)

    def test_a_run_is_logged_at_info(
        self, request_in_tmp: AgentRequest, plain_text_script: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            self._run(StandInAiToolAdapter(script=plain_text_script), request_in_tmp)
        assert any(
            record.levelno == logging.INFO and record.name == "hscaffold.engine.orchestrator.run.agent.agent"
            for record in caplog.records
        )

    def test_it_is_an_async_runnable(self, request_in_tmp: AgentRequest) -> None:
        assert isinstance(AgentRunFactory(StandInAiToolAdapter(), request_in_tmp).create(), AsyncRunnable)

    def test_close_before_initialize_raises_nothing(self, request_in_tmp: AgentRequest) -> None:
        run = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp).create()
        asyncio.run(run.close())
        assert run.process is None

    def test_close_stops_a_run_still_going(self, request_in_tmp: AgentRequest, sleeping_script: str) -> None:
        run = AgentRunFactory(StandInAiToolAdapter(script=sleeping_script), request_in_tmp).create()

        async def start_then_close() -> Optional[int]:
            await run.initialize()
            task = asyncio.create_task(run.run())
            while run.process is None:
                await asyncio.sleep(0.01)
            started = time.monotonic()
            await run.close()
            with pytest.raises(SEAgentOutputUnreadable):
                await task
            assert time.monotonic() - started < 20
            return run.process.returncode

        assert asyncio.run(start_then_close()) is not None
