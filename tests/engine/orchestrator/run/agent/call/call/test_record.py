from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Type

import pytest

from hscaffold.engine.orchestrator.run.agent.call.call import OneShotAgent
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentAnswerInvalid, SEAgentNotDone
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchFolderOutsideError
from hscaffold.model.engine.orchestrator.run.journal.call.enums import CallStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from tests.engine.orchestrator.run.agent.call.call.conftest import RecordingAiToolAdapter
from tests.engine.orchestrator.run.agent.call.verdict.stand_in_verdict import StandInVerdict


class TestRecord:
    DONE: ClassVar[str] = '{"status": "done", "verdict": "ANSWER-MARKER-3391"}'
    REFUSED: ClassVar[str] = '{"verdict": "ANSWER-MARKER-3391", "extra": 1}'
    BLOCKED: ClassVar[str] = '{"status": "blocked"}'
    SLEEP: ClassVar[str] = "import time\ntime.sleep(60)"

    def test_a_done_call_writes_one_line_that_equals_its_record(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        journal_of: Callable[[Path], CallJournal],
        project: Path,
    ) -> None:
        call = call_of(script_of(self.DONE))

        asyncio.run(call.execute())

        assert journal_of(project).read() == [call.record]
        record = call.record
        assert record is not None
        assert record.kind is AgentKind.PLANNER
        assert record.task == "T9.77"
        assert record.ticket is None
        assert record.command is None
        assert record.tool == "gemini"
        assert record.provider == "stand-in"
        assert record.model == "big-model"
        assert record.status is CallStatus.DONE
        assert record.attempts == 1
        assert record.waited_s == call.waited_s
        assert record.error is None
        assert record.started.utcoffset() == timedelta(0)
        assert record.ended >= record.started

    @pytest.mark.parametrize(
        ("reply", "raised", "status", "error"),
        [
            (BLOCKED, SEAgentNotDone, CallStatus.FAILED, "SEAgentNotDone"),
            (REFUSED, SEAgentAnswerInvalid, CallStatus.REFUSED, "SEAgentAnswerInvalid"),
        ],
    )
    def test_a_call_that_raises_has_written_its_line_with_the_type_of_the_error(
        self,
        reply: str,
        raised: Type[Exception],
        status: CallStatus,
        error: str,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        journal_of: Callable[[Path], CallJournal],
        project: Path,
    ) -> None:
        call = call_of(script_of(reply))

        with pytest.raises(raised):
            asyncio.run(call.execute())

        (line,) = journal_of(project).read()
        assert line == call.record
        assert line.status is status
        assert line.error == error
        assert line.attempts == 2

    def test_a_cancelled_call_writes_a_failed_line(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        journal_of: Callable[[Path], CallJournal],
        folders_of_runs: Callable[[], List[Path]],
        project: Path,
    ) -> None:
        call = call_of(script_of(self.DONE, before=self.SLEEP), kind=AgentKind.IMPLEMENTER)

        async def cancel_while_running() -> None:
            running = asyncio.ensure_future(call.execute())
            while not folders_of_runs() and not running.done():
                await asyncio.sleep(0.05)
            running.cancel()
            await running

        with pytest.raises(asyncio.CancelledError):
            asyncio.run(cancel_while_running())

        (line,) = journal_of(project).read()
        assert line == call.record
        assert line.status is CallStatus.FAILED
        assert line.error == "CancelledError"
        assert line.attempts == 1

    def test_a_failed_initialize_still_writes_a_line_with_no_attempt(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        journal_of: Callable[[Path], CallJournal],
        project: Path,
        tmp_path: Path,
    ) -> None:
        call = call_of(script_of(self.DONE), folder=tmp_path)

        with pytest.raises(SEScratchFolderOutsideError):
            asyncio.run(call.execute())

        (line,) = journal_of(project).read()
        assert line == call.record
        assert line.status is CallStatus.FAILED
        assert line.error == "SEScratchFolderOutsideError"
        assert line.attempts == 0

    @pytest.mark.parametrize(
        ("tokens", "cost_usd", "summed", "cost"),
        [
            ({"mid-model": 10}, 0.25, {"mid-model": 20}, 0.5),
            ({"mid-model": 10}, None, {"mid-model": 20}, None),
            (None, None, None, None),
        ],
    )
    def test_the_line_sums_the_tokens_and_cost_of_every_attempt(
        self,
        tokens: Optional[Dict[str, int]],
        cost_usd: Optional[float],
        summed: Optional[Dict[str, int]],
        cost: Optional[float],
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        adapter: RecordingAiToolAdapter,
        journal_of: Callable[[Path], CallJournal],
        project: Path,
    ) -> None:
        adapter.reported_tokens = AgentOutput.model_validate({"tokens": tokens}).tokens
        adapter.reported_cost_usd = cost_usd
        call = call_of(script_of(self.REFUSED, self.DONE))

        asyncio.run(call.execute())

        (line,) = journal_of(project).read()
        assert line.tokens == AgentOutput.model_validate({"tokens": summed}).tokens
        assert line.cost == cost
        assert ('"cost":"not-known"' in line.line()) is (cost is None)
        assert ('"tokens":"not-known"' in line.line()) is (summed is None)

    def test_a_second_call_writes_a_new_line(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        journal_of: Callable[[Path], CallJournal],
        folders_of_runs: Callable[[], List[Path]],
        project: Path,
    ) -> None:
        first = call_of(script_of(self.DONE))
        asyncio.run(first.execute())
        second = call_of(script_of(self.DONE))

        asyncio.run(second.execute())

        lines = journal_of(project).read()
        assert lines == [first.record, second.record]
        assert lines[0].call != lines[1].call
        assert len(folders_of_runs()) == 2

    def test_neither_the_log_nor_the_line_holds_the_brief_the_prompt_or_the_answer(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        journal_of: Callable[[Path], CallJournal],
        project: Path,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        call = call_of(script_of(self.REFUSED, self.DONE))

        with caplog.at_level(logging.DEBUG):
            asyncio.run(call.execute())

        written = journal_of(project).path.read_text(encoding="utf-8")
        for marker in ("BRIEF-MARKER-5512", "ANSWER-MARKER-3391"):
            assert marker not in caplog.text
            assert marker not in written
        logged = "\n".join(record.getMessage() for record in caplog.records if record.name == OneShotAgent.__module__)
        for named in ("planner", "T9.77", "gemini", "done", "2"):
            assert named in logged
