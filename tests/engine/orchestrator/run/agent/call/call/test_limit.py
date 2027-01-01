from __future__ import annotations

import asyncio
import json
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Type

import pytest
from pydantic import JsonValue

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.call import OneShotAgent
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentOutputUnreadable
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from tests.engine.orchestrator.run.agent.call.verdict.stand_in_verdict import StandInVerdict
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestLimit:
    PROVIDER: ClassVar[str] = "stand-in"
    TASK: ClassVar[str] = "T9.19-review"
    CHILD: ClassVar[Path] = Path(__file__).resolve().parents[1] / "stand_in_child.py"
    THROTTLE: ClassVar[Dict[str, int]] = {"max-running": 1, "max-starts-per-minute": 5, "wait-limit-s": 60}
    ENDINGS: ClassVar[List[str]] = ["done", "failed", "cancelled"]

    def _config(self, budget: Optional[int] = None) -> HarnessConfig:
        orchestrator: Dict[str, JsonValue] = {"throttle": dict(self.THROTTLE)}
        if budget is not None:
            orchestrator["credit"] = {"budgets": {self.PROVIDER: {"requests-per-minute": budget}}}
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "gemini", "scope": "project"}],
                "modules": {"tickets": True},
                "orchestrator": orchestrator,
            }
        )

    def _credit(
        self, tmp_path: Path, config: HarnessConfig, clock: Optional[Callable[[], datetime]] = None
    ) -> CreditCheck:
        assert config.orchestrator is not None
        policy = config.orchestrator.credit or CreditPolicy()
        return CreditCheck(policy, folder=tmp_path / "credits", clock=clock, poll_interval_s=0.05)

    def _throttle(self, tmp_path: Path, config: HarnessConfig, credit: CreditCheck) -> MachineThrottle:
        assert config.orchestrator is not None
        return MachineThrottle(
            config.orchestrator.throttle,
            str((tmp_path / "project").resolve()),
            credit=credit,
            folder=tmp_path / "throttle",
            poll_interval_s=0.05,
        )

    def _call(
        self, tmp_path: Path, config: HarnessConfig, credit: CreditCheck, adapter: StandInAiToolAdapter
    ) -> OneShotAgent[StandInVerdict]:
        project = tmp_path / "project"
        project.mkdir(exist_ok=True)
        return OneShotAgent(
            AgentKind.IMPLEMENTER,
            self.TASK,
            "Judge the work.",
            StandInVerdict,
            config,
            project,
            routing=AgentRouting(config, adapters={"gemini": adapter}),
            throttle=self._throttle(tmp_path, config, credit),
            credit=credit,
            journal=CallJournal(project, home=tmp_path / "home"),
        )

    def _held_script(self, tmp_path: Path, ending: str) -> str:
        last = "sys.exit(1)" if ending == "failed" else "print(json.dumps({'verdict': 'good'}))"
        return (
            "import json, sys, time\nfrom pathlib import Path\n"
            f"Path({str(tmp_path / 'started.txt')!r}).write_text('x', encoding='utf-8')\n"
            f"while not Path({str(tmp_path / 'release.txt')!r}).exists():\n"
            "    time.sleep(0.02)\n"
            f"{last}"
        )

    @pytest.mark.parametrize(("ending", "starts"), [("done", 1), ("failed", 2), ("cancelled", 1)])
    def test_a_call_takes_a_throttle_slot_and_a_start_and_frees_the_slot(
        self, tmp_path: Path, ending: str, starts: int
    ) -> None:
        config = self._config()
        credit = self._credit(tmp_path, config)
        call = self._call(tmp_path, config, credit, StandInAiToolAdapter(script=self._held_script(tmp_path, ending)))
        observer = self._throttle(tmp_path, config, credit)

        async def scenario() -> None:
            task = asyncio.create_task(call.execute())
            await self._until((tmp_path / "started.txt").exists, task)
            state = observer.state()
            assert (state.running, state.starts) == (1, 1)
            await self._end(tmp_path, task, ending)

        asyncio.run(scenario())

        state = observer.state()
        assert (state.running, state.starts) == (0, starts)

    @pytest.mark.parametrize("ending", ENDINGS)
    def test_with_a_credit_budget_a_call_holds_a_share_of_one_request_and_gives_it_back(
        self, tmp_path: Path, ending: str
    ) -> None:
        config = self._config(budget=5)
        credit = self._credit(tmp_path, config)
        call = self._call(tmp_path, config, credit, StandInAiToolAdapter(script=self._held_script(tmp_path, ending)))

        async def scenario() -> None:
            task = asyncio.create_task(call.execute())
            await self._until((tmp_path / "started.txt").exists, task)
            grants = credit.shares(self.PROVIDER)
            assert [(grant.task, grant.share) for grant in grants] == [
                (self.TASK, CreditShare(requests_per_minute=1, tokens_per_minute=0))
            ]
            await self._end(tmp_path, task, ending)

        asyncio.run(scenario())

        assert credit.shares(self.PROVIDER) == []

    def test_a_call_waits_for_its_share_and_counts_the_wait(self, tmp_path: Path) -> None:
        config = self._config(budget=1)
        credit = self._credit(tmp_path, config)
        holder = credit.try_take(self.PROVIDER, "T9.19-holder", CreditShare(requests_per_minute=1, tokens_per_minute=0))
        assert isinstance(holder, CreditGrant)
        (tmp_path / "release.txt").write_text("go", encoding="utf-8")
        call = self._call(tmp_path, config, credit, StandInAiToolAdapter(script=self._held_script(tmp_path, "done")))

        async def scenario() -> None:
            task = asyncio.create_task(call.execute())
            await self._until(lambda: [wait.task for wait in credit.waiting] == [self.TASK], task)
            await asyncio.sleep(0.5)
            assert not (tmp_path / "started.txt").exists()
            credit.give_back(holder)
            await task

        asyncio.run(scenario())

        assert call.waited_s >= 0.4
        assert call.answer == StandInVerdict(verdict="good")

    def test_with_no_credit_settings_a_call_takes_no_budget(self, tmp_path: Path) -> None:
        config = self._config()
        credit = self._credit(tmp_path, config)
        call = self._call(tmp_path, config, credit, StandInAiToolAdapter(script=self._held_script(tmp_path, "done")))

        async def scenario() -> None:
            task = asyncio.create_task(call.execute())
            await self._until((tmp_path / "started.txt").exists, task)
            assert credit.shares(self.PROVIDER) == []
            await self._end(tmp_path, task, "done")

        asyncio.run(scenario())

        assert call.answer == StandInVerdict(verdict="good")

    def test_with_no_credit_settings_a_call_waits_while_its_provider_is_held(self, tmp_path: Path) -> None:
        config = self._config()
        credit = self._credit(tmp_path, config)
        started = tmp_path / "started-at.txt"
        script = (
            "import json, time\nfrom pathlib import Path\n"
            f"Path({str(started)!r}).write_text(str(time.time()), encoding='utf-8')\n"
            "print(json.dumps({'verdict': 'good'}))"
        )
        call = self._call(tmp_path, config, credit, StandInAiToolAdapter(script=script))
        hold = credit.report_rate_limit(self.PROVIDER, delay_s=1.5)

        asyncio.run(call.execute())

        assert float(started.read_text(encoding="utf-8")) >= hold.until.timestamp() - 0.05
        assert call.waited_s >= 0.5

    def test_a_rate_limited_run_holds_the_provider_and_the_retry_waits_for_the_hold(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        config = self._config()
        ahead = [timedelta()]
        credit = self._credit(tmp_path, config, clock=lambda: datetime.now(UTC) + ahead[0])
        runs = tmp_path / "runs.txt"
        script = (
            "import json\nfrom pathlib import Path\n"
            f"runs = Path({str(runs)!r})\n"
            "with runs.open('a', encoding='utf-8') as handle:\n"
            "    handle.write('run\\n')\n"
            "first = len(runs.read_text(encoding='utf-8').splitlines()) == 1\n"
            "print(json.dumps({'verdict': 'good', 'limited': True} if first else {'verdict': 'good'}))"
        )
        adapter = StandInAiToolAdapter(script=script)
        read = adapter.read_output

        def read_marking_the_limit(stdout: str, stderr: str, exit_code: int) -> AgentOutput:
            output = read(stdout, stderr, exit_code)
            limited = any(entry.key == "limited" and entry.value for entry in output.result or [])
            return output.model_copy(update={"rate_limited": limited})

        monkeypatch.setattr(adapter, "read_output", read_marking_the_limit)
        call = self._call(tmp_path, config, credit, adapter)

        async def scenario() -> None:
            task = asyncio.create_task(call.execute())
            await self._until(lambda: credit.active_hold(self.PROVIDER) is not None, task)
            hold = credit.active_hold(self.PROVIDER)
            assert hold is not None
            assert hold.met_by == self.TASK
            await self._until(lambda: len(credit.waiting) == 1, task)
            await asyncio.sleep(0.5)
            assert [wait.reason for wait in credit.waiting] == [CreditWaitReason.RATE_LIMITED]
            assert runs.read_text(encoding="utf-8").splitlines() == ["run"]
            ahead[0] = timedelta(seconds=CreditPolicy.BACKOFF_START_S + 1)
            await task

        asyncio.run(scenario())

        assert runs.read_text(encoding="utf-8").splitlines() == ["run", "run"]
        assert call.attempts == 2
        assert call.waited_s >= 0.4
        assert call.answer == StandInVerdict(verdict="good")

    def test_two_processes_on_a_provider_of_one_request_a_minute_start_one_after_the_other(
        self, tmp_path: Path
    ) -> None:
        project = tmp_path / "project"
        project.mkdir()
        go = tmp_path / "go.txt"
        ready = [tmp_path / f"ready-{number}.txt" for number in range(2)]
        times = [tmp_path / f"times-{number}.json" for number in range(2)]
        children: List[subprocess.Popen[str]] = []
        try:
            for number in range(2):
                arguments = [project, tmp_path / "credits", tmp_path / "home", f"T9.19-{number}"]
                arguments += [ready[number], go, times[number]]
                command = [sys.executable, str(self.CHILD), *map(str, arguments)]
                children.append(subprocess.Popen(command, stdout=subprocess.PIPE, text=True))
            deadline = time.monotonic() + 60
            while not all(marker.exists() for marker in ready):
                assert all(child.poll() is None for child in children), "A child ended before it was ready."
                assert time.monotonic() < deadline, "The children were never ready."
                time.sleep(0.02)
            go.write_text("go", encoding="utf-8")
            outputs = [child.communicate(timeout=120)[0] for child in children]
        finally:
            for child in children:
                child.kill()
                child.wait()

        assert [child.returncode for child in children] == [0, 0]
        results = [json.loads(output.strip().splitlines()[-1]) for output in outputs]
        assert [result["verdict"] for result in results] == ["good", "good"]
        first, second = sorted(json.loads(path.read_text(encoding="utf-8")) for path in times)
        assert second[0] >= first[1]
        assert max(result["waited-s"] for result in results) > 0

    async def _until(self, condition: Callable[[], bool], task: asyncio.Task[None]) -> None:
        deadline = time.monotonic() + 30
        while not condition():
            if task.done():
                task.result()
                raise AssertionError("The call ended before the awaited state.")
            assert time.monotonic() < deadline, "The awaited state never came."
            await asyncio.sleep(0.02)

    async def _end(self, tmp_path: Path, task: asyncio.Task[None], ending: str) -> None:
        if ending == "cancelled":
            task.cancel()
        else:
            (tmp_path / "release.txt").write_text("go", encoding="utf-8")
        raised: Dict[str, Type[BaseException]] = {
            "failed": SEAgentOutputUnreadable,
            "cancelled": asyncio.CancelledError,
        }
        if ending in raised:
            with pytest.raises(raised[ending]):
                await task
        else:
            await task
