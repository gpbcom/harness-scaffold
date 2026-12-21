from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import List

import pytest

from hscaffold.engine.orchestrator.run.agent.exception import SEAgentUnavailable
from hscaffold.module.qa.persona.agent.agent import PersonaAgent
from hscaffold.module.qa.persona.exception import SEPersonaOutputInvalid
from tests.module.qa.persona.fake.adapter import StandInPersonaAdapter


class TestPersonaAgent:
    VALID = "personas:\n  - id: anna\n    kind: direct\n  - id: omar\n    kind: indirect\ndenied: []\n"
    BROKEN = "personas: [unclosed\n"

    def _agent(self, tmp_path: Path, answers: List[str], headless: bool = True) -> tuple:
        adapter = StandInPersonaAdapter(answers, tmp_path, headless=headless)
        return PersonaAgent(adapter), adapter

    def _text(self, error: BaseException) -> str:
        return f"{error} {error.__cause__}"

    def test_a_valid_answer_returns_the_records_after_one_run(self, tmp_path: Path) -> None:
        agent, adapter = self._agent(tmp_path, [self.VALID])
        records = asyncio.run(agent.draw(tmp_path))
        assert [record["id"] for record in records] == ["anna", "omar"]
        assert adapter.calls() == 1
        assert adapter.worktrees() == [str(tmp_path)]
        assert agent.denied == []

    def test_the_run_asks_only_for_read_and_search_tools(self, tmp_path: Path) -> None:
        agent, adapter = self._agent(tmp_path, [self.VALID])
        asyncio.run(agent.draw(tmp_path))
        assert adapter.prompts()[0].startswith(PersonaAgent.PROMPT)
        assert "Never read code" in PersonaAgent.PROMPT
        assert adapter.calls() == 1

    def test_an_invalid_first_answer_is_retried_with_the_parse_error(self, tmp_path: Path) -> None:
        agent, adapter = self._agent(tmp_path, [self.BROKEN, self.VALID])
        records = asyncio.run(agent.draw(tmp_path))
        assert len(records) == 2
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

    @pytest.mark.parametrize("answer", ["denied: []\n", "personas: anna\ndenied: []\n", "personas:\n"])
    def test_an_answer_without_a_list_of_personas_is_invalid(self, tmp_path: Path, answer: str) -> None:
        agent, _ = self._agent(tmp_path, [answer])
        with pytest.raises(SEPersonaOutputInvalid):
            agent.parse(answer)

    def test_a_denied_read_is_kept_and_logged_as_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        answer = 'personas:\n  - id: anna\ndenied:\n  - "../src/app.py"\n'
        agent, _ = self._agent(tmp_path, [answer])
        with caplog.at_level(logging.DEBUG):
            asyncio.run(agent.draw(tmp_path))
        assert agent.denied == ["../src/app.py"]
        warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert any("../src/app.py" in r.getMessage() for r in warnings)

    def test_a_tool_without_headless_mode_is_unavailable(self, tmp_path: Path) -> None:
        agent, _ = self._agent(tmp_path, [self.VALID], headless=False)
        with pytest.raises(SEAgentUnavailable):
            asyncio.run(agent.draw(tmp_path))

    def test_a_text_that_is_not_yaml_is_refused_without_being_quoted(self, tmp_path: Path) -> None:
        agent, _ = self._agent(tmp_path, [])
        secret = "{ secret-marker: [unclosed"
        with pytest.raises(SEPersonaOutputInvalid) as caught:
            agent.parse(secret)
        assert "secret-marker" not in self._text(caught.value)
