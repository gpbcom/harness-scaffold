from __future__ import annotations

# Standard library imports
import asyncio
import contextlib
import logging
from pathlib import Path
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.engine.managed.exception import SETemplateVariableMissing
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentNotDone,
    SEAgentOutputUnreadable,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.scenario.answer.answer import ScenarioAnswer
from hscaffold.module.qa.scenario.agent.agent import ScenarioCompilerAgent
from hscaffold.module.qa.scenario.exception import SEScenarioAnswerInvalid, SEScenarioToolMissing
from tests.module.qa.scenario.agent.stand_in_adapter import RecordingAdapter

DONE_SCRIPT = (
    "import json\n"
    "print(json.dumps({'status': 'done', 'rules': [{'rule': 'ANSWER-MARKER', 'forbids': False,"
    " 'positive': {'title': 'A scenario'}}], 'ambiguity': None}))"
)
REFUSED_SCRIPT = 'print(\'{"status": "done", "rules": [], "note": "ANSWER-MARKER"}\')'
WRITING_SCRIPT = "open('written.txt', 'w', encoding='utf-8').write('x')\n" + DONE_SCRIPT


def config_of(tools: List[Dict[str, JsonValue]]) -> HarnessConfig:
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": tools,
        }
    )


def a_persona(persona_id: str, name: str) -> QaPersona:
    return QaPersona.model_validate(
        {
            "id": persona_id,
            "spec-name": name,
            "spec-refs": ["U03"],
            "kind": "direct",
            "surfaces": ["gui"],
            "skill": "intermediate",
            "status": "approved",
        }
    )


def an_agent(
    root: Path,
    config: HarnessConfig,
    adapter: Optional[RecordingAdapter] = None,
    template: Optional[Path] = None,
) -> ScenarioCompilerAgent:
    """Give an agent on the stand-in tool, with every shared folder under ``root``."""
    specs = root / "specs"
    specs.mkdir(exist_ok=True)
    credit = CreditCheck(CreditPolicy(), folder=root / "credits")
    adapters = {"claude-code": adapter} if adapter else {}
    return ScenarioCompilerAgent(
        specs,
        routing=AgentRouting(config, adapters=adapters),
        template=template,
        throttle=MachineThrottle(None, str(specs), credit=credit, folder=root / "throttle"),
        credit=credit,
        journal=CallJournal(specs, home=root / "home"),
    )


class TestScenarioCompilerAgent:
    PERSONAS = [a_persona("zed-user", "Zed user"), a_persona("alpha-user", "Alpha user")]

    @pytest.fixture
    def config(self) -> HarnessConfig:
        return config_of([{"id": "claude-code", "scope": "project"}])

    @pytest.fixture
    def template(self, tmp_path: Path) -> Path:
        path = tmp_path / "template.md"
        path.write_text("R={{release}} S={{spec-id}} T={{spec-text}} P={{personas}}", encoding="utf-8")
        return path

    def test_the_prompt_holds_the_release_the_specification_and_the_personas(
        self, tmp_path: Path, template: Path
    ) -> None:
        agent = ScenarioCompilerAgent(tmp_path, template=template)
        text = agent.prompt("2026.1", "BR-F1-01", "SPEC-TEXT-MARKER", self.PERSONAS)
        assert text.startswith("R=2026.1 S=BR-F1-01 T=SPEC-TEXT-MARKER P=")

    def test_the_personas_are_written_as_yaml_sorted_by_id(self, tmp_path: Path, template: Path) -> None:
        agent = ScenarioCompilerAgent(tmp_path, template=template)
        text = agent.prompt("2026.1", "BR-F1-01", "x", self.PERSONAS)
        personas = yaml.safe_load(text.split("P=", 1)[1])
        assert [persona["id"] for persona in personas] == ["alpha-user", "zed-user"]

    def test_a_template_with_an_unknown_placeholder_is_refused(self, tmp_path: Path) -> None:
        path = tmp_path / "bad.md"
        path.write_text("{{release}} {{unknown}}", encoding="utf-8")
        agent = ScenarioCompilerAgent(tmp_path, template=path)
        with pytest.raises(SETemplateVariableMissing):
            agent.prompt("2026.1", "BR-F1-01", "x", self.PERSONAS)

    def test_the_shipped_template_is_filled_with_no_missing_placeholder(self, tmp_path: Path) -> None:
        text = ScenarioCompilerAgent(tmp_path).prompt("2026.1", "BR-F1-01", "SPEC-TEXT-MARKER", self.PERSONAS)
        assert "SPEC-TEXT-MARKER" in text
        assert "{{" not in text

    def test_the_project_of_the_call_is_the_specifications_folder_unless_given(self, tmp_path: Path) -> None:
        assert ScenarioCompilerAgent(tmp_path).project == tmp_path
        assert ScenarioCompilerAgent(tmp_path / "specs", project=tmp_path).project == tmp_path

    def test_a_done_run_with_a_structured_answer_returns_the_scenario_answer(
        self, tmp_path: Path, config: HarnessConfig
    ) -> None:
        agent = an_agent(tmp_path, config, RecordingAdapter(DONE_SCRIPT))
        answer = asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "x", self.PERSONAS))
        assert isinstance(answer, ScenarioAnswer)
        assert [rule.rule for rule in answer.rules] == ["ANSWER-MARKER"]

    def test_the_request_is_that_of_a_scenario_writer_with_no_tool_and_holds_the_prompt(
        self, tmp_path: Path, config: HarnessConfig
    ) -> None:
        adapter = RecordingAdapter(DONE_SCRIPT)
        agent = an_agent(tmp_path, config, adapter)
        asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "SPEC-TEXT-MARKER", self.PERSONAS))
        (request,) = adapter.requests
        assert (request.agent_kind, request.tools, request.task_id) == (AgentKind.SCENARIO_WRITER, [], "BR-F1-01")
        assert request.prompt.startswith(agent.prompt("2026.1", "BR-F1-01", "SPEC-TEXT-MARKER", self.PERSONAS))

    def test_the_agent_works_in_a_throwaway_folder_that_is_removed(self, tmp_path: Path, config: HarnessConfig) -> None:
        adapter = RecordingAdapter(DONE_SCRIPT)
        asyncio.run(an_agent(tmp_path, config, adapter).ask(config, "2026.1", "BR-F1-01", "x", self.PERSONAS))
        worktree = Path(adapter.requests[0].worktree)
        assert worktree != tmp_path / "specs"
        assert not worktree.exists()

    @pytest.mark.parametrize(
        "script",
        ['print(\'{"status": "blocked"}\')', 'print(\'{"status": "failed"}\')', "print('All done.')"],
        ids=["blocked", "failed", "plain-text"],
    )
    def test_a_run_that_is_not_done_is_refused_as_no_usable_answer(
        self, tmp_path: Path, config: HarnessConfig, script: str
    ) -> None:
        agent = an_agent(tmp_path, config, RecordingAdapter(script))
        with pytest.raises(SEScenarioAnswerInvalid) as caught:
            asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "x", self.PERSONAS))
        assert caught.value.cause == "The compiler agent of BR-F1-01 gave no usable answer."
        assert caught.value.action == ScenarioCompilerAgent.ACTION
        assert isinstance(caught.value.__cause__, SEAgentNotDone)

    def test_an_answer_the_model_refuses_is_reported_as_an_invalid_answer(
        self, tmp_path: Path, config: HarnessConfig
    ) -> None:
        agent = an_agent(tmp_path, config, RecordingAdapter(REFUSED_SCRIPT))
        with pytest.raises(SEScenarioAnswerInvalid) as caught:
            asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "x", self.PERSONAS))
        assert caught.value.cause == "The compiler agent of BR-F1-01 gave an invalid answer."
        assert caught.value.action == ScenarioCompilerAgent.ACTION
        assert isinstance(caught.value.__cause__, SEAgentAnswerInvalid)
        assert "ANSWER-MARKER" not in str(caught.value)

    def test_a_configuration_that_lists_no_tool_is_refused(self, tmp_path: Path) -> None:
        config = config_of([])
        with pytest.raises(SEScenarioToolMissing) as caught:
            asyncio.run(an_agent(tmp_path, config).ask(config, "2026.1", "BR-F1-01", "x", self.PERSONAS))
        assert caught.value.cause == "The configuration lists no AI tool."
        assert caught.value.action == "Add an AI tool to ai-tools in harness.yaml."

    @pytest.mark.parametrize(
        ("script", "executable", "error"),
        [
            (DONE_SCRIPT, "no-such-tool", SEAgentUnavailable),
            ("pass", None, SEAgentOutputUnreadable),
            (WRITING_SCRIPT, None, SEAgentWriteRefused),
        ],
        ids=["unavailable", "unreadable", "write-refused"],
    )
    def test_the_other_errors_of_the_call_pass_unchanged(
        self,
        tmp_path: Path,
        config: HarnessConfig,
        script: str,
        executable: Optional[str],
        error: Type[SEError],
    ) -> None:
        missing = str(tmp_path / executable) if executable else None
        agent = an_agent(tmp_path, config, RecordingAdapter(script, executable=missing))
        with pytest.raises(error):
            asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "x", self.PERSONAS))

    @pytest.mark.parametrize("script", [DONE_SCRIPT, REFUSED_SCRIPT], ids=["done", "refused"])
    def test_the_prompt_and_the_answer_are_never_logged(
        self, tmp_path: Path, config: HarnessConfig, caplog: pytest.LogCaptureFixture, script: str
    ) -> None:
        caplog.set_level(logging.DEBUG)
        adapter = RecordingAdapter(script)
        agent = an_agent(tmp_path, config, adapter)
        with contextlib.suppress(SEScenarioAnswerInvalid):
            asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "SPEC-TEXT-MARKER", self.PERSONAS))
        assert adapter.requests
        assert "BR-F1-01" in caplog.text
        assert "SPEC-TEXT-MARKER" not in caplog.text
        assert "ANSWER-MARKER" not in caplog.text
