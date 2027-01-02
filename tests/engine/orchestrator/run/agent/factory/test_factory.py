from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestAgentRunFactory:
    def test_it_is_a_runnable_factory(self, request_in_tmp: AgentRequest) -> None:
        assert isinstance(AgentRunFactory(StandInAiToolAdapter(), request_in_tmp), RunnableFactory)

    def test_create_returns_a_run_holding_the_adapter_and_the_request(self, request_in_tmp: AgentRequest) -> None:
        adapter = StandInAiToolAdapter()
        run = AgentRunFactory(adapter, request_in_tmp).create()
        assert isinstance(run, AgentRun)
        assert (run.adapter, run.request, run.result, run.process) == (adapter, request_in_tmp, None, None)

    def test_create_returns_a_new_instance_each_call(self, request_in_tmp: AgentRequest) -> None:
        factory = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp)
        assert factory.create() is not factory.create()

    def test_the_throttle_given_is_the_throttle_of_the_run(self, request_in_tmp: AgentRequest, tmp_path: Path) -> None:
        throttle = MachineThrottle(None, repository=str(tmp_path), folder=tmp_path / "throttle")
        run = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp, throttle).create()
        assert run.throttle is throttle

    def test_without_a_throttle_the_run_reads_the_settings_of_its_worktree(
        self, request_in_tmp: AgentRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        factory = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        settings = {
            "project": {"name": "demo-project", "description": "A project of the agent run tests"},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {name: True for name in ("tickets", "specs", "board", "rules", "qa")},
            "orchestrator": {"throttle": {"max-running": 3}},
        }
        (tmp_path / "harness.yaml").write_text(yaml.safe_dump(settings), encoding="utf-8")

        throttle = factory.create().throttle

        assert isinstance(throttle, MachineThrottle)
        assert throttle.config == OrchestratorThrottleConfig.model_validate({"max-running": 3})
        assert throttle.repository == str(tmp_path.resolve())
        assert throttle.folder == home / ".hscaffold" / "throttle"
        assert throttle.credit.root == home / ".hscaffold" / "credits"

    def test_without_a_harness_file_the_throttle_of_the_run_has_no_settings(self, request_in_tmp: AgentRequest) -> None:
        throttle = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp).create().throttle
        assert isinstance(throttle, MachineThrottle)
        assert throttle.config is None

    def test_the_recorder_given_is_the_recorder_of_the_throttle_the_factory_builds(
        self, request_in_tmp: AgentRequest, tmp_path: Path
    ) -> None:
        recorder = JournalRecorder(tmp_path / ".git", "T9.99")
        throttle = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp, recorder=recorder).create().throttle
        assert isinstance(throttle, MachineThrottle)
        assert throttle.recorder is recorder

    def test_a_throttle_given_keeps_its_own_recorder(self, request_in_tmp: AgentRequest, tmp_path: Path) -> None:
        throttle = MachineThrottle(None, repository=str(tmp_path), folder=tmp_path / "throttle")
        recorder = JournalRecorder(tmp_path / ".git", "T9.99")
        run = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp, throttle, recorder=recorder).create()
        assert run.throttle is throttle
        assert throttle.recorder is None

    def test_without_a_recorder_the_throttle_the_factory_builds_has_none(self, request_in_tmp: AgentRequest) -> None:
        throttle = AgentRunFactory(StandInAiToolAdapter(), request_in_tmp).create().throttle
        assert isinstance(throttle, MachineThrottle)
        assert throttle.recorder is None
