from __future__ import annotations

# Standard library imports
import asyncio
import contextlib
import logging
from pathlib import Path
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentNotDone,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.module.qa.judge.answer.answer import TriageAnswer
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


def a_candidate(**changes: JsonValue) -> TriageCandidate:
    data: Dict[str, JsonValue] = {
        "id": "finding-one",
        "source": "agent",
        "persona": "field-technician",
        "spec-refs": ["BR-F8-03"],
        "evidence": ["evidence/screenshot-one.png"],
    }
    data.update(changes)
    return TriageCandidate.model_validate(data)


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


def an_agent(
    tmp_path: Path, config: HarnessConfig, adapter: AiToolAdapter, project: Optional[Path] = None
) -> TriageAgent:
    """Give an agent on the stand-in tool, its run folder apart from the files the call writes."""
    folder = (project if project else tmp_path) / "run"
    folder.mkdir(parents=True, exist_ok=True)
    credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
    return TriageAgent(
        folder,
        routing=AgentRouting(config, adapters={"claude-code": adapter}),
        project=project,
        throttle=MachineThrottle(None, str(folder), credit=credit, folder=tmp_path / "throttle"),
        credit=credit,
        journal=CallJournal(folder, home=tmp_path / "home"),
    )


class TestTriageAgent:
    @pytest.fixture
    def config(self) -> HarnessConfig:
        return config_of([{"id": "claude-code", "scope": "project"}])

    def test_the_prompt_names_the_candidate_and_its_evidence(self, tmp_path: Path) -> None:
        text = TriageAgent(tmp_path).prompt(a_candidate())
        assert text == TriageAgent.PROMPT.format(
            candidate="finding-one",
            source="agent",
            persona="field-technician",
            scenario="none",
            spec_refs="BR-F8-03",
            evidence="evidence/screenshot-one.png",
        )

    def test_a_valid_answer_is_returned_after_one_attempt(self, tmp_path: Path, config: HarnessConfig) -> None:
        agent = an_agent(tmp_path, config, TriageStandInAdapter([a_bug()]))
        answer = asyncio.run(agent.ask(config, a_candidate()))
        assert isinstance(answer, TriageAnswer)
        assert (answer.candidate, answer.spec_refs, agent.attempts) == ("finding-one", ["BR-F8-03"], 1)

    def test_the_call_is_made_by_a_read_only_triager_on_the_run_folder(
        self, tmp_path: Path, config: HarnessConfig
    ) -> None:
        adapter = TriageStandInAdapter([a_bug()])
        agent = an_agent(tmp_path, config, adapter)
        asyncio.run(agent.ask(config, a_candidate()))
        (request,) = adapter.requests
        assert (request.agent_kind, request.task_id, request.tier) == (
            AgentKind.QA_TRIAGER,
            "qa-triage-finding-one",
            AgentTier.MID,
        )
        assert request.tools == [AgentTool.READ, AgentTool.SEARCH]
        assert Path(request.worktree) == agent.folder.resolve()
        assert request.prompt.startswith(agent.prompt(a_candidate()))

    def test_the_agent_works_in_the_run_folder_of_the_project_given(
        self, tmp_path: Path, config: HarnessConfig
    ) -> None:
        adapter = TriageStandInAdapter([a_bug()])
        agent = an_agent(tmp_path, config, adapter, project=tmp_path / "project")
        asyncio.run(agent.ask(config, a_candidate()))
        assert Path(adapter.requests[0].worktree) == agent.folder.resolve()

    def test_a_refused_answer_is_asked_again_and_the_second_one_is_returned(
        self, tmp_path: Path, config: HarnessConfig
    ) -> None:
        adapter = TriageStandInAdapter([a_bug(quote=None), a_bug()])
        agent = an_agent(tmp_path, config, adapter)
        answer = asyncio.run(agent.ask(config, a_candidate()))
        assert (answer.quote, agent.attempts, len(adapter.requests)) == (
            "Every bug cites the specification it contradicts.",
            2,
            2,
        )

    @pytest.mark.parametrize(
        ("result", "cause"),
        [
            ({"status": "failed"}, SEAgentNotDone),
            ({"status": "blocked"}, SEAgentNotDone),
            (a_bug(quote=None), SEAgentAnswerInvalid),
            (a_bug(**{"spec-refs": []}), SEAgentAnswerInvalid),
        ],
    )
    def test_two_runs_with_no_valid_answer_are_refused(
        self, tmp_path: Path, config: HarnessConfig, result: Dict[str, JsonValue], cause: Type[Exception]
    ) -> None:
        adapter = TriageStandInAdapter([result])
        agent = an_agent(tmp_path, config, adapter)
        with pytest.raises(SEVerdictTriageInvalid) as caught:
            asyncio.run(agent.ask(config, a_candidate()))
        assert caught.value.cause == "The triage agent of finding-one gave no valid answer."
        assert caught.value.action == TriageAgent.ACTION
        assert isinstance(caught.value.__cause__, cause)
        assert (agent.attempts, len(adapter.requests)) == (2, 2)

    def test_an_answer_for_another_candidate_is_refused(self, tmp_path: Path, config: HarnessConfig) -> None:
        agent = an_agent(tmp_path, config, TriageStandInAdapter([a_bug(candidate="finding-two")]))
        with pytest.raises(SEVerdictTriageInvalid) as caught:
            asyncio.run(agent.ask(config, a_candidate()))
        assert caught.value.cause == "The triage agent of finding-one answered for another candidate."
        assert agent.attempts == 1

    def test_an_answer_citing_an_unknown_specification_is_refused(self, tmp_path: Path, config: HarnessConfig) -> None:
        unknown: Dict[str, JsonValue] = {"spec-refs": ["BR-F8-99"]}
        agent = an_agent(tmp_path, config, TriageStandInAdapter([a_bug(**unknown)]))
        with pytest.raises(SEVerdictTriageInvalid) as caught:
            asyncio.run(agent.ask(config, a_candidate(), ["BR-F8-03"]))
        assert caught.value.cause == "The triage agent of finding-one gave an invalid answer."
        assert agent.attempts == 1

    def test_an_answer_citing_known_specifications_is_returned(self, tmp_path: Path, config: HarnessConfig) -> None:
        agent = an_agent(tmp_path, config, TriageStandInAdapter([a_bug()]))
        answer = asyncio.run(agent.ask(config, a_candidate(), ["BR-F8-03"]))
        assert answer.spec_refs == ["BR-F8-03"]

    def test_a_tool_that_cannot_run_is_reported_as_unavailable(self, tmp_path: Path, config: HarnessConfig) -> None:
        agent = an_agent(tmp_path, config, StandInAiToolAdapter(executable=str(tmp_path / "no-such-tool")))
        with pytest.raises(SEAgentUnavailable):
            asyncio.run(agent.ask(config, a_candidate()))
        assert agent.attempts == 1

    def test_an_agent_that_writes_in_its_folder_is_refused(self, tmp_path: Path, config: HarnessConfig) -> None:
        script = (
            "from pathlib import Path\n"
            "Path('written.txt').write_text('x', encoding='utf-8')\n"
            'print(\'{"status": "done"}\')'
        )
        agent = an_agent(tmp_path, config, StandInAiToolAdapter(script=script))
        with pytest.raises(SEAgentWriteRefused):
            asyncio.run(agent.ask(config, a_candidate()))
        assert agent.attempts == 1

    def test_a_configuration_with_no_tool_is_refused(self, tmp_path: Path) -> None:
        config = config_of([])
        agent = an_agent(tmp_path, config, StandInAiToolAdapter())
        with pytest.raises(SEVerdictToolMissing) as caught:
            asyncio.run(agent.ask(config, a_candidate()))
        assert caught.value.cause == "The configuration lists no AI tool."
        assert caught.value.action == "Add an AI tool to ai-tools in harness.yaml."
        assert agent.attempts == 0

    @pytest.mark.parametrize("answers", [[a_bug(quote="ANSWER-MARKER")], [a_bug(severity="ANSWER-MARKER")]])
    def test_neither_the_prompt_nor_the_answer_is_logged(
        self,
        tmp_path: Path,
        config: HarnessConfig,
        answers: List[Dict[str, JsonValue]],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        adapter = TriageStandInAdapter(answers)
        agent = an_agent(tmp_path, config, adapter)
        candidate = a_candidate(evidence=["evidence/PROMPT-MARKER.png"])
        with contextlib.suppress(SEVerdictTriageInvalid):
            asyncio.run(agent.ask(config, candidate))
        assert "PROMPT-MARKER" in adapter.requests[0].prompt
        assert "PROMPT-MARKER" not in caplog.text
        assert "ANSWER-MARKER" not in caplog.text
