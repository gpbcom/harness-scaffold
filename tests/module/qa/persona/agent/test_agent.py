from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Dict, List, Sequence, Tuple, Type

import pytest
from pydantic import JsonValue

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolMissingError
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
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.module.qa.persona.draw.draw import PersonaDraw
from hscaffold.module.qa.persona.agent.agent import PersonaAgent
from hscaffold.module.qa.persona.exception import SEPersonaOutputInvalid
from hscaffold.module.qa.persona.roster.roster import PersonaRoster
from tests.module.qa.persona.fake.adapter import StandInPersonaAdapter


class TestPersonaAgent:
    NO_RESULT = "not a structured result"
    REFUSED = '{"denied": []}'

    def _record(self, slug: str, **changes: JsonValue) -> Dict[str, JsonValue]:
        record: Dict[str, JsonValue] = {
            "id": slug,
            "spec-name": slug.title(),
            "spec-refs": ["U03"],
            "kind": "direct",
            "surfaces": ["gui"],
            "skill": "intermediate",
            "status": "draft",
        }
        record.update(changes)
        return record

    def _answer(self, records: List[Dict[str, JsonValue]], denied: Tuple[str, ...] = ()) -> str:
        return json.dumps({"personas": records, "denied": list(denied)})

    def _valid(self) -> str:
        return self._answer([self._record("anna"), self._record("omar", kind="indirect")])

    def _export(self, tmp_path: Path) -> Path:
        folder = tmp_path / "export"
        folder.mkdir()
        (folder / "README.md").write_text("# Specifications\n", encoding="utf-8")
        return folder

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "modules": {"qa": True},
            }
        )

    def _agent(
        self, tmp_path: Path, adapters: Dict[str, StandInPersonaAdapter], config: HarnessConfig, folder: Path
    ) -> PersonaAgent:
        credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
        return PersonaAgent(
            PersonaRoster(["U03"]),
            routing=AgentRouting(config, adapters=adapters),
            throttle=MachineThrottle(None, str(folder.resolve()), credit=credit, folder=tmp_path / "throttle"),
            credit=credit,
            journal=CallJournal(folder, home=tmp_path / "home"),
        )

    def _draw(
        self, tmp_path: Path, answers: Sequence[str], headless: bool = True, writes: bool = False
    ) -> Tuple[PersonaAgent, StandInPersonaAdapter, Path]:
        adapter = StandInPersonaAdapter(answers, tmp_path / "stand-in", headless=headless, writes=writes)
        config = self._config()
        folder = self._export(tmp_path)
        return self._agent(tmp_path, {"claude-code": adapter}, config, folder), adapter, folder

    def _run(self, agent: PersonaAgent, folder: Path) -> PersonaDraw:
        return asyncio.run(agent.draw(self._config(), folder))

    def test_the_agent_is_the_persona_writer_and_has_made_no_attempt_yet(self, tmp_path: Path) -> None:
        agent, _, _ = self._draw(tmp_path, [self._valid()])
        assert PersonaAgent.KIND == AgentKind.PERSONA_WRITER
        assert PersonaAgent.TASK_ID == "qa-personas"
        assert PersonaAgent.INVALID_REPORT == "agent-output-invalid"
        assert agent.attempts == 0

    def test_the_brief_asks_for_one_structured_result_with_both_keys(self) -> None:
        assert "Answer with one structured result and nothing else." in PersonaAgent.PROMPT
        assert '"personas"' in PersonaAgent.PROMPT
        assert '"denied"' in PersonaAgent.PROMPT
        assert "Never read code" in PersonaAgent.PROMPT
        assert "YAML" not in PersonaAgent.PROMPT

    def test_a_valid_answer_returns_the_draw_after_one_attempt(self, tmp_path: Path) -> None:
        agent, adapter, folder = self._draw(tmp_path, [self._valid()])
        drawn = self._run(agent, folder)
        assert isinstance(drawn, PersonaDraw)
        assert [persona.id for persona in drawn.personas] == ["anna", "omar"]
        assert drawn.refusals == []
        assert drawn.denied == []
        assert agent.attempts == 1
        assert adapter.calls() == 1
        assert [Path(path).resolve() for path in adapter.worktrees()] == [folder.resolve()]

    def test_the_request_is_a_read_only_persona_writer_one(self, tmp_path: Path) -> None:
        agent, adapter, folder = self._draw(tmp_path, [self._valid()])
        self._run(agent, folder)
        (request,) = adapter.requests
        assert request.agent_kind == AgentKind.PERSONA_WRITER
        assert request.task_id == PersonaAgent.TASK_ID
        assert request.tier == AgentTier.MID
        assert request.tools == [AgentTool.READ, AgentTool.SEARCH]
        assert request.prompt.startswith(PersonaAgent.PROMPT.rstrip())

    @pytest.mark.parametrize("first", [NO_RESULT, REFUSED, '{"personas": "anna"}', '{"personas": ["anna"]}'])
    def test_a_first_answer_that_is_refused_is_asked_again(self, tmp_path: Path, first: str) -> None:
        agent, adapter, folder = self._draw(tmp_path, [first, self._valid()])
        drawn = self._run(agent, folder)
        assert len(drawn.personas) == 2
        assert agent.attempts == 2
        assert adapter.calls() == 2

    @pytest.mark.parametrize(("answer", "cause"), [(NO_RESULT, SEAgentNotDone), (REFUSED, SEAgentAnswerInvalid)])
    def test_two_unusable_answers_raise_the_persona_error(
        self, tmp_path: Path, answer: str, cause: Type[Exception]
    ) -> None:
        agent, adapter, folder = self._draw(tmp_path, [answer, answer])
        with pytest.raises(SEPersonaOutputInvalid) as caught:
            self._run(agent, folder)
        assert caught.value.cause.startswith("agent-output-invalid: no valid answer after 2 attempts.")
        assert caught.value.action == PersonaAgent.ACTION
        assert isinstance(caught.value.__cause__, cause)
        assert agent.attempts == 2
        assert adapter.calls() == 2

    @pytest.mark.parametrize(
        "changes",
        [{"skill": "wizard"}, {"spec-refs": ["U99"]}, {"surfaces": []}, {"colour": "blue"}],
    )
    def test_a_record_the_roster_refuses_is_a_refusal_without_a_second_attempt(
        self, tmp_path: Path, changes: Dict[str, JsonValue]
    ) -> None:
        answer = self._answer([self._record("anna"), self._record("omar", **changes)])
        agent, adapter, folder = self._draw(tmp_path, [answer])
        drawn = self._run(agent, folder)
        assert [persona.id for persona in drawn.personas] == ["anna"]
        assert len(drawn.refusals) == 1
        assert "omar" in drawn.refusals[0]
        assert adapter.calls() == 1

    def test_denied_reads_are_stripped_and_each_logged_as_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        answer = self._answer([self._record("anna")], ("  ../src/app.py  ", "../src/other.py"))
        agent, _, folder = self._draw(tmp_path, [answer])
        with caplog.at_level(logging.DEBUG):
            drawn = self._run(agent, folder)
        assert drawn.denied == ["../src/app.py", "../src/other.py"]
        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        for path in drawn.denied:
            assert any(path in message for message in warnings)

    def test_neither_the_prompt_nor_the_answer_is_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        answer = self._answer([self._record("anna", vocabulary=["ANSWER-MARKER-7731"])])
        agent, _, folder = self._draw(tmp_path, [answer])
        with caplog.at_level(logging.DEBUG):
            drawn = self._run(agent, folder)
        assert drawn.personas[0].vocabulary == ["ANSWER-MARKER-7731"]
        assert "ANSWER-MARKER-7731" not in caplog.text
        assert "Never read code" not in caplog.text

    def test_a_tool_without_headless_mode_is_unavailable(self, tmp_path: Path) -> None:
        agent, adapter, folder = self._draw(tmp_path, [self._valid()], headless=False)
        with pytest.raises(SEAgentUnavailable):
            self._run(agent, folder)
        assert agent.attempts == 1
        assert adapter.calls() == 0

    @pytest.mark.parametrize(
        ("answer", "writes", "error", "attempts"),
        [
            (StandInPersonaAdapter.UNREADABLE, False, SEAgentOutputUnreadable, 2),
            (REFUSED, True, SEAgentWriteRefused, 1),
        ],
    )
    def test_an_error_of_the_call_passes_unchanged_and_keeps_the_attempts(
        self, tmp_path: Path, answer: str, writes: bool, error: Type[Exception], attempts: int
    ) -> None:
        agent, _, folder = self._draw(tmp_path, [answer], writes=writes)
        with pytest.raises(error):
            self._run(agent, folder)
        assert agent.attempts == attempts

    def test_a_tool_with_no_adapter_is_a_routing_error(self, tmp_path: Path) -> None:
        folder = self._export(tmp_path)
        agent = self._agent(tmp_path, {}, self._config(), folder)
        with pytest.raises(SERoutingToolMissingError):
            self._run(agent, folder)
        assert agent.attempts == 0
