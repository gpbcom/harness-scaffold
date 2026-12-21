from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.module.spec.contradiction.candidate.candidate import ContradictionCandidate
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus
from hscaffold.model.module.spec.contradiction.statement.statement import ContradictionStatement
from hscaffold.module.spec.contradiction.agent.agent import ContradictionAgent
from hscaffold.module.spec.contradiction.exception import SEContradictionAgentFailed
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestContradictionAgent:
    def _candidate(self) -> ContradictionCandidate:
        return ContradictionCandidate(
            first=ContradictionStatement(
                page="docs/specs/first-page.md",
                line=4,
                text="FIRST-TEXT-1187 the limit is 5.",
                ids=["BR-F4-01", "BR-F4-02"],
            ),
            second=ContradictionStatement(
                page="docs/specs/second-page.md",
                line=9,
                text="SECOND-TEXT-2290 the limit is 7.",
                ids=["BR-F4-01", "BR-F4-02"],
            ),
            shared_ids=["BR-F4-01", "BR-F4-02"],
        )

    def _agent(self, tmp_path: Path, script: str, executable: Optional[str] = None) -> ContradictionAgent:
        return ContradictionAgent(StandInAiToolAdapter(script=script, executable=executable), tmp_path)

    def _review(self, agent: ContradictionAgent) -> ContradictionCandidate:
        return asyncio.run(agent.review(self._candidate(), 3))

    def test_the_request_holds_no_tool_and_the_light_tier(self, tmp_path: Path) -> None:
        request = self._agent(tmp_path, "print('{}')").request(self._candidate(), 3)
        assert request.tools == []
        assert request.tier == AgentTier.LIGHT
        assert request.tier.value == "light"

    def test_the_request_has_the_timeout_the_task_id_and_the_worktree(self, tmp_path: Path) -> None:
        request = self._agent(tmp_path, "print('{}')").request(self._candidate(), 3)
        assert request.timeout_s == ContradictionAgent.TIMEOUT_S
        assert request.task_id == "contradiction-3"
        assert request.worktree == str(tmp_path)

    def test_the_prompt_holds_both_statements_and_nothing_else_of_the_candidate(self, tmp_path: Path) -> None:
        prompt = self._agent(tmp_path, "print('{}')").request(self._candidate(), 3).prompt
        assert "FIRST-TEXT-1187 the limit is 5." in prompt
        assert "SECOND-TEXT-2290 the limit is 7." in prompt
        assert "first-page.md" not in prompt
        assert "second-page.md" not in prompt
        assert "docs/specs" not in prompt

    def test_the_prompt_asks_for_one_json_object_and_never_to_decide(self, tmp_path: Path) -> None:
        prompt = self._agent(tmp_path, "print('{}')").request(self._candidate(), 3).prompt
        assert ContradictionAgent.ANSWER_KEY in prompt
        assert "JSON" in prompt
        assert "{first}" not in prompt
        assert "{second}" not in prompt

    @pytest.mark.parametrize(
        ("answer", "status"),
        [("true", ContradictionStatus.CONFIRMED), ("false", ContradictionStatus.CLEARED)],
    )
    def test_the_answer_gives_the_status_of_a_new_candidate(
        self, tmp_path: Path, answer: str, status: ContradictionStatus
    ) -> None:
        candidate = self._candidate()
        agent = self._agent(tmp_path, f'print(\'{{"contradiction": {answer}, "reason": "Because."}}\')')
        reviewed = asyncio.run(agent.review(candidate, 1))
        assert reviewed.status == status
        assert reviewed.first == candidate.first
        assert reviewed.second == candidate.second
        assert candidate.status == ContradictionStatus.POSSIBLE

    def test_an_agent_that_cannot_be_reached_fails(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, "print('{}')", executable=str(tmp_path / "missing-tool"))
        with pytest.raises(SEContradictionAgentFailed):
            self._review(agent)

    def test_a_script_that_exits_with_an_error_fails(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, "import sys\nsys.exit(3)")
        with pytest.raises(SEContradictionAgentFailed):
            self._review(agent)

    @pytest.mark.parametrize(
        "script",
        [
            'print(\'{"reason": "No key."}\')',
            'print(\'{"contradiction": "yes"}\')',
            "print('{\"contradiction\": 1}')",
            "print('Not a JSON answer.')",
        ],
    )
    def test_an_answer_outside_the_brief_fails(self, tmp_path: Path, script: str) -> None:
        with pytest.raises(SEContradictionAgentFailed):
            self._review(self._agent(tmp_path, script))
