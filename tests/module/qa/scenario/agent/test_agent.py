from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.exception import SETemplateVariableMissing
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.scenario.answer.answer import ScenarioAnswer
from hscaffold.module.qa.scenario.agent.agent import ScenarioCompilerAgent
from hscaffold.module.qa.scenario.exception import SEScenarioAnswerInvalid, SEScenarioToolMissing
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.qa.scenario.agent.stand_in_adapter import RecordingAdapter

DONE_SCRIPT = (
    "import json\n"
    "print(json.dumps({'status': 'done', 'rules': [{'rule': 'BR-F1-01', 'forbids': False,"
    " 'positive': {'title': 'A scenario'}}], 'ambiguity': None}))"
)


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


def a_result() -> Dict[str, JsonValue]:
    return {
        "status": "done",
        "rules": [{"rule": "BR-F1-01", "forbids": False, "positive": {"title": "A scenario"}}],
        "ambiguity": None,
    }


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

    def test_the_request_has_no_tool_and_the_mid_tier(self, tmp_path: Path) -> None:
        request = ScenarioCompilerAgent(tmp_path).request("BR-F1-01", "A prompt.")
        assert (request.tools, request.tier, request.task_id) == ([], AgentTier.MID, "BR-F1-01")

    def test_the_worktree_is_the_specifications_folder_and_the_timeout_is_set(self, tmp_path: Path) -> None:
        specs = tmp_path / "docs" / "specs"
        request = ScenarioCompilerAgent(specs).request("BR-F1-01", "A prompt.")
        assert (request.worktree, request.timeout_s) == (str(specs), ScenarioCompilerAgent.TIMEOUT_S)

    def test_the_answer_drops_the_status_and_is_validated(self, tmp_path: Path) -> None:
        answer = ScenarioCompilerAgent(tmp_path).answer(a_result(), "BR-F1-01")
        assert isinstance(answer, ScenarioAnswer)
        assert [rule.rule for rule in answer.rules] == ["BR-F1-01"]

    def test_the_answer_leaves_the_result_it_is_given_untouched(self, tmp_path: Path) -> None:
        result = a_result()
        ScenarioCompilerAgent(tmp_path).answer(result, "BR-F1-01")
        assert result["status"] == "done"

    def test_an_answer_with_no_rule_and_no_ambiguity_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEScenarioAnswerInvalid):
            ScenarioCompilerAgent(tmp_path).answer({"status": "done", "rules": []}, "BR-F1-01")

    def test_the_adapter_given_is_the_one_used(self, tmp_path: Path, config: HarnessConfig) -> None:
        adapter = StandInAiToolAdapter()
        assert ScenarioCompilerAgent(tmp_path, adapter).adapter_for(config) is adapter

    def test_a_configuration_with_no_tool_and_no_adapter_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEScenarioToolMissing):
            ScenarioCompilerAgent(tmp_path).adapter_for(config_of([]))

    def test_ask_returns_the_answer_the_agent_prints(self, tmp_path: Path, config: HarnessConfig) -> None:
        adapter = RecordingAdapter(DONE_SCRIPT)
        agent = ScenarioCompilerAgent(tmp_path, adapter)
        answer = asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "SPEC-TEXT-MARKER", self.PERSONAS))
        assert [rule.rule for rule in answer.rules] == ["BR-F1-01"]

    def test_ask_runs_the_agent_with_no_tool_on_the_specifications_folder(
        self, tmp_path: Path, config: HarnessConfig
    ) -> None:
        adapter = RecordingAdapter(DONE_SCRIPT)
        agent = ScenarioCompilerAgent(tmp_path, adapter)
        asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "SPEC-TEXT-MARKER", self.PERSONAS))
        request = adapter.requests[0]
        assert (request.tools, request.worktree, "SPEC-TEXT-MARKER" in request.prompt) == ([], str(tmp_path), True)

    @pytest.mark.parametrize("status", ["blocked", "failed"])
    def test_ask_refuses_a_run_that_is_not_done(self, tmp_path: Path, config: HarnessConfig, status: str) -> None:
        adapter = RecordingAdapter(f'print(\'{{"status": "{status}"}}\')')
        agent = ScenarioCompilerAgent(tmp_path, adapter)
        with pytest.raises(SEScenarioAnswerInvalid):
            asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "x", self.PERSONAS))

    def test_ask_refuses_an_answer_in_plain_text(self, tmp_path: Path, config: HarnessConfig) -> None:
        agent = ScenarioCompilerAgent(tmp_path, RecordingAdapter("print('All done.')"))
        with pytest.raises(SEScenarioAnswerInvalid):
            asyncio.run(agent.ask(config, "2026.1", "BR-F1-01", "x", self.PERSONAS))
