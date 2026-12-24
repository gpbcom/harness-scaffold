from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.engine.orchestrator.run.agent.exception import SEAgentUnavailable
from hscaffold.model.module.qa.persona.draw.draw import PersonaDraw
from hscaffold.module.qa.persona.agent.agent import PersonaAgent
from hscaffold.module.qa.persona.exception import SEPersonaOutputInvalid
from hscaffold.module.qa.persona.roster.roster import PersonaRoster
from tests.module.qa.persona.fake.adapter import StandInPersonaAdapter


class TestPersonaAgent:
    BROKEN = "personas: [unclosed\n"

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
        return yaml.safe_dump({"personas": records, "denied": list(denied)}, sort_keys=False)

    def _valid(self) -> str:
        return self._answer([self._record("anna"), self._record("omar", kind="indirect")])

    def _agent(
        self, tmp_path: Path, answers: List[str], headless: bool = True
    ) -> Tuple[PersonaAgent, StandInPersonaAdapter]:
        adapter = StandInPersonaAdapter(answers, tmp_path, headless=headless)
        return PersonaAgent(adapter, PersonaRoster(["U03"])), adapter

    def _text(self, error: BaseException) -> str:
        return f"{error} {error.__cause__}"

    def test_a_valid_answer_returns_the_draw_after_one_run(self, tmp_path: Path) -> None:
        agent, adapter = self._agent(tmp_path, [self._valid()])
        drawn = asyncio.run(agent.draw(tmp_path))
        assert isinstance(drawn, PersonaDraw)
        assert [persona.id for persona in drawn.personas] == ["anna", "omar"]
        assert drawn.refusals == []
        assert drawn.denied == []
        assert adapter.calls() == 1
        assert adapter.worktrees() == [str(tmp_path)]

    def test_the_run_asks_only_for_read_and_search_tools(self, tmp_path: Path) -> None:
        agent, adapter = self._agent(tmp_path, [self._valid()])
        asyncio.run(agent.draw(tmp_path))
        assert adapter.prompts()[0].startswith(PersonaAgent.PROMPT)
        assert "Never read code" in PersonaAgent.PROMPT
        assert adapter.calls() == 1

    def test_an_invalid_first_answer_is_retried_with_the_parse_error(self, tmp_path: Path) -> None:
        agent, adapter = self._agent(tmp_path, [self.BROKEN, self._valid()])
        drawn = asyncio.run(agent.draw(tmp_path))
        assert len(drawn.personas) == 2
        assert adapter.calls() == 2
        first, second = adapter.prompts()
        assert len(second) > len(first)
        assert second.startswith(PersonaAgent.PROMPT)

    def test_two_invalid_answers_raise_after_the_attempts_max(self, tmp_path: Path) -> None:
        agent, adapter = self._agent(tmp_path, [self.BROKEN] * PersonaAgent.ATTEMPTS_MAX)
        with pytest.raises(SEPersonaOutputInvalid) as caught:
            asyncio.run(agent.draw(tmp_path))
        assert PersonaAgent.INVALID_REPORT in self._text(caught.value)
        assert adapter.calls() == PersonaAgent.ATTEMPTS_MAX

    @pytest.mark.parametrize(
        "changes",
        [{"skill": "wizard"}, {"spec-refs": ["U99"]}, {"surfaces": []}, {"colour": "blue"}],
    )
    def test_a_record_the_roster_refuses_is_a_refusal_without_a_retry(
        self, tmp_path: Path, changes: Dict[str, JsonValue]
    ) -> None:
        answer = self._answer([self._record("anna"), self._record("omar", **changes)])
        agent, adapter = self._agent(tmp_path, [answer])
        drawn = asyncio.run(agent.draw(tmp_path))
        assert [persona.id for persona in drawn.personas] == ["anna"]
        assert len(drawn.refusals) == 1
        assert "omar" in drawn.refusals[0]
        assert adapter.calls() == 1

    def test_parsing_an_answer_gives_the_personas_and_the_refusals(self, tmp_path: Path) -> None:
        agent, _ = self._agent(tmp_path, [])
        drawn = agent.parse(self._answer([self._record("anna"), {"id": "omar"}], ("../src/app.py",)))
        assert [persona.id for persona in drawn.personas] == ["anna"]
        assert len(drawn.refusals) == 1
        assert drawn.denied == ["../src/app.py"]

    @pytest.mark.parametrize(
        "answer", ["denied: []\n", "personas: anna\ndenied: []\n", "personas:\n", "personas: [anna]\n"]
    )
    def test_an_answer_without_a_list_of_personas_is_invalid(self, tmp_path: Path, answer: str) -> None:
        agent, _ = self._agent(tmp_path, [answer])
        with pytest.raises(SEPersonaOutputInvalid):
            agent.parse(answer)

    def test_a_denied_read_is_kept_and_logged_as_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        answer = self._answer([self._record("anna")], ("../src/app.py",))
        agent, _ = self._agent(tmp_path, [answer])
        with caplog.at_level(logging.DEBUG):
            drawn = asyncio.run(agent.draw(tmp_path))
        assert drawn.denied == ["../src/app.py"]
        warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert any("../src/app.py" in r.getMessage() for r in warnings)

    def test_a_tool_without_headless_mode_is_unavailable(self, tmp_path: Path) -> None:
        agent, _ = self._agent(tmp_path, [self._valid()], headless=False)
        with pytest.raises(SEAgentUnavailable):
            asyncio.run(agent.draw(tmp_path))

    def test_a_text_that_is_not_yaml_is_refused_without_being_quoted(self, tmp_path: Path) -> None:
        agent, _ = self._agent(tmp_path, [])
        secret = "{ secret-marker: [unclosed"
        with pytest.raises(SEPersonaOutputInvalid) as caught:
            agent.parse(secret)
        assert "secret-marker" not in self._text(caught.value)
