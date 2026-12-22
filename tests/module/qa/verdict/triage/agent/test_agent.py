from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.module.qa.verdict.exception import SEVerdictToolMissing, SEVerdictTriageInvalid
from hscaffold.module.qa.verdict.triage.agent.agent import TriageAgent
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.qa.verdict.triage.agent.stand_in_adapter import TriageStandInAdapter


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


def a_candidate() -> TriageCandidate:
    return TriageCandidate.model_validate(
        {
            "id": "finding-one",
            "source": "agent",
            "persona": "field-technician",
            "spec-refs": ["BR-F8-03"],
            "evidence": ["evidence/screenshot-one.png"],
        }
    )


def a_bug(**changes: JsonValue) -> Dict[str, JsonValue]:
    answer: Dict[str, JsonValue] = {
        "candidate": "finding-one",
        "kind": "bug",
        "impact": "high",
        "severity": "S2",
        "spec-refs": ["BR-F8-03"],
        "quote": "Every bug cites the specification it contradicts.",
    }
    answer.update(changes)
    return answer


class TestTriageAgent:
    @pytest.fixture
    def config(self) -> HarnessConfig:
        return config_of([{"id": "claude-code", "scope": "project"}])

    def test_the_request_gives_read_and_search_tools_only_on_the_run_folder(self, tmp_path: Path) -> None:
        agent = TriageAgent(tmp_path)
        request = agent.request(a_candidate(), "PROMPT")
        assert (request.tools, request.worktree, request.task_id) == (
            [AgentTool.READ, AgentTool.SEARCH],
            str(tmp_path),
            "qa-triage-finding-one",
        )

    def test_the_request_runs_on_the_mid_tier(self, tmp_path: Path) -> None:
        assert TriageAgent(tmp_path).request(a_candidate(), "PROMPT").tier == AgentTier.MID

    def test_the_prompt_names_the_candidate_and_its_evidence(self, tmp_path: Path) -> None:
        text = TriageAgent(tmp_path).prompt(a_candidate())
        assert ("finding-one" in text, "evidence/screenshot-one.png" in text) == (True, True)

    def test_the_retry_prompt_names_the_refusal(self, tmp_path: Path) -> None:
        text = TriageAgent(tmp_path).prompt(a_candidate(), "SETriageAnswerNoQuote")
        assert ("SETriageAnswerNoQuote" in text, "finding-one" in text) == (True, True)

    def test_the_adapter_given_is_the_one_used(self, tmp_path: Path, config: HarnessConfig) -> None:
        adapter = StandInAiToolAdapter()
        assert TriageAgent(tmp_path, adapter).adapter_for(config) is adapter

    def test_a_configuration_with_no_tool_and_no_adapter_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEVerdictToolMissing):
            TriageAgent(tmp_path).adapter_for(config_of([]))

    def test_a_valid_bug_answer_is_accepted(self, tmp_path: Path) -> None:
        answer = TriageAgent(tmp_path).answer(a_bug(status="done"), a_candidate())
        assert (answer.candidate, answer.spec_refs) == ("finding-one", ["BR-F8-03"])

    @pytest.mark.parametrize(
        "changes",
        [
            {"spec-refs": []},
            {"quote": None},
            {"spec-refs": ["src/hscaffold/module/qa/verdict/triage/triage.py"]},
            {"candidate": "finding-two"},
        ],
    )
    def test_an_answer_that_is_refused_raises_a_triage_error(
        self, tmp_path: Path, changes: Dict[str, JsonValue]
    ) -> None:
        with pytest.raises(SEVerdictTriageInvalid):
            TriageAgent(tmp_path).answer(a_bug(**changes), a_candidate())

    def test_ask_returns_the_answer_the_agent_prints(self, tmp_path: Path, config: HarnessConfig) -> None:
        adapter = TriageStandInAdapter([a_bug()])
        agent = TriageAgent(tmp_path, adapter)
        answer = asyncio.run(agent.ask(config, a_candidate()))
        assert (answer.candidate, agent.attempts) == ("finding-one", 1)

    def test_ask_retries_once_with_the_refusal_and_returns_the_second_answer(
        self, tmp_path: Path, config: HarnessConfig
    ) -> None:
        adapter = TriageStandInAdapter([a_bug(quote=None), a_bug()])
        agent = TriageAgent(tmp_path, adapter)
        answer = asyncio.run(agent.ask(config, a_candidate()))
        assert (answer.quote, agent.attempts, "SETriageAnswerNoQuote" in adapter.requests[1].prompt) == (
            "Every bug cites the specification it contradicts.",
            2,
            True,
        )

    def test_ask_refuses_after_two_refusals(self, tmp_path: Path, config: HarnessConfig) -> None:
        adapter = TriageStandInAdapter([a_bug(quote=None)])
        agent = TriageAgent(tmp_path, adapter)
        with pytest.raises(SEVerdictTriageInvalid):
            asyncio.run(agent.ask(config, a_candidate()))
        assert (agent.attempts, len(adapter.requests)) == (2, 2)
