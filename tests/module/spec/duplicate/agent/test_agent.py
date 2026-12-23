from __future__ import annotations

# Standard library imports
import asyncio
import logging
from contextlib import suppress
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentRunError
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason, DuplicateStatus
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair
from hscaffold.module.spec.duplicate.agent.agent import DuplicateAgent
from hscaffold.module.spec.duplicate.exception import SEDuplicateAgentFailed
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestDuplicateAgent:
    FIRST_TEXT = "# E-F4-01 Customer\n\nFIRST-TEXT-1187 buys things.\n"
    SECOND_TEXT = "# E-F4-02 Customers\n\nSECOND-TEXT-2290 pays for things.\n"

    def _pair(self, kind: DuplicateKind = DuplicateKind.ENTITY) -> DuplicatePair:
        return DuplicatePair(
            kind=kind,
            first="02-functional/first-folder/e-f4-01-customer.md",
            second="02-functional/second-folder/e-f4-02-customers.md",
            first_id="E-F4-01",
            second_id="E-F4-02",
            reasons=[DuplicateReason.NAME],
        )

    def _agent(self, tmp_path: Path, script: str, executable: Optional[str] = None) -> DuplicateAgent:
        return DuplicateAgent(StandInAiToolAdapter(script=script, executable=executable), tmp_path)

    def _review(self, agent: DuplicateAgent, pair: Optional[DuplicatePair] = None) -> DuplicatePair:
        return asyncio.run(agent.review(pair or self._pair(), self.FIRST_TEXT, self.SECOND_TEXT, 3))

    def test_the_request_holds_no_tool_and_the_light_tier(self, tmp_path: Path) -> None:
        request = self._agent(tmp_path, "print('{}')").request(self._pair(), self.FIRST_TEXT, self.SECOND_TEXT, 3)
        assert request.tools == []
        assert request.tier == AgentTier.LIGHT
        assert DuplicateAgent.TIER == AgentTier.LIGHT

    def test_the_request_has_the_timeout_the_task_id_and_the_worktree(self, tmp_path: Path) -> None:
        request = self._agent(tmp_path, "print('{}')").request(self._pair(), self.FIRST_TEXT, self.SECOND_TEXT, 3)
        assert DuplicateAgent.TIMEOUT_S == 300
        assert request.timeout_s == DuplicateAgent.TIMEOUT_S
        assert request.task_id == "duplicate-3"
        assert request.worktree == str(tmp_path)

    @pytest.mark.parametrize("kind", [DuplicateKind.ENTITY, DuplicateKind.PERSONA])
    def test_the_prompt_holds_the_kind_and_the_two_page_texts_only(self, tmp_path: Path, kind: DuplicateKind) -> None:
        agent = self._agent(tmp_path, "print('{}')")
        prompt = agent.request(self._pair(kind), self.FIRST_TEXT, self.SECOND_TEXT, 1).prompt
        assert prompt == DuplicateAgent.PROMPT.format(kind=kind.value, first=self.FIRST_TEXT, second=self.SECOND_TEXT)
        assert kind.value in prompt
        assert self.FIRST_TEXT in prompt
        assert self.SECOND_TEXT in prompt
        assert "first-folder" not in prompt
        assert "second-folder" not in prompt

    def test_the_prompt_template_holds_the_three_placeholders(self) -> None:
        assert "{kind}" in DuplicateAgent.PROMPT
        assert "{first}" in DuplicateAgent.PROMPT
        assert "{second}" in DuplicateAgent.PROMPT

    def test_the_prompt_asks_for_one_json_object_and_never_to_decide(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, "print('{}')")
        prompt = agent.request(self._pair(), self.FIRST_TEXT, self.SECOND_TEXT, 1).prompt
        assert DuplicateAgent.ANSWER_KEY == "same"
        assert '{"same": bool, "reason": str}' in prompt
        assert "JSON" in prompt
        assert "never" in prompt.lower()

    @pytest.mark.parametrize(
        ("answer", "status"),
        [("true", DuplicateStatus.CONFIRMED), ("false", DuplicateStatus.CLEARED)],
    )
    def test_the_answer_gives_the_status_of_a_new_pair(
        self, tmp_path: Path, answer: str, status: DuplicateStatus
    ) -> None:
        pair = self._pair()
        agent = self._agent(tmp_path, f'print(\'{{"same": {answer}, "reason": "Because."}}\')')
        reviewed = self._review(agent, pair)
        assert reviewed == pair.with_status(status)
        assert pair.status == DuplicateStatus.POSSIBLE

    def test_an_agent_that_cannot_be_reached_fails_with_its_cause(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, "print('{}')", executable=str(tmp_path / "missing-tool"))
        with pytest.raises(SEDuplicateAgentFailed) as raised:
            self._review(agent)
        assert isinstance(raised.value.__cause__, SEAgentRunError)

    @pytest.mark.parametrize(
        "script",
        [
            "import sys\nsys.exit(3)",
            'import sys\nprint(\'{"same": true, "reason": "Late."}\')\nsys.exit(3)',
        ],
    )
    def test_a_run_that_is_not_done_fails(self, tmp_path: Path, script: str) -> None:
        with pytest.raises(SEDuplicateAgentFailed):
            self._review(self._agent(tmp_path, script))

    @pytest.mark.parametrize(
        "script",
        [
            'print(\'{"reason": "No key."}\')',
            'print(\'{"same": "yes"}\')',
            "print('{\"same\": 1}')",
            "print('{\"same\": null}')",
            "print('Not a JSON answer.')",
        ],
    )
    def test_an_answer_outside_the_brief_fails(self, tmp_path: Path, script: str) -> None:
        with pytest.raises(SEDuplicateAgentFailed):
            self._review(self._agent(tmp_path, script))

    @pytest.mark.parametrize(
        "script",
        ['print(\'{"same": true, "reason": "OUTPUT-TEXT-3391"}\')', 'print(\'{"same": "OUTPUT-TEXT-3391"}\')'],
    )
    def test_no_page_text_and_no_output_is_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, script: str
    ) -> None:
        caplog.set_level(logging.DEBUG)
        with suppress(SEDuplicateAgentFailed):
            self._review(self._agent(tmp_path, script))
        assert "FIRST-TEXT-1187" not in caplog.text
        assert "SECOND-TEXT-2290" not in caplog.text
        assert "OUTPUT-TEXT-3391" not in caplog.text
