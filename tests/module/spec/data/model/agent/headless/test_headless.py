from __future__ import annotations

# Standard library imports
import asyncio
import json
from datetime import date
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.module.spec.data.model.agent.agent import DataModelAgent
from hscaffold.module.spec.data.model.agent.headless.headless import HeadlessDataModelAgent
from hscaffold.module.spec.data.model.exception import SEDataModelAgentFailed
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestHeadlessDataModelAgent:
    def _answer(self, topic: str, number: int, question: str, text: str) -> InterviewAnswer:
        return InterviewAnswer.model_validate(
            {
                "id": f"{topic}.{number}",
                "question": question,
                "answer": text,
                "state": "answered",
                "given-by": "ana",
                "on": date(2026, 1, 5),
            }
        )

    def _topic(self, topic: str, title: str, *texts: str) -> InterviewTopic:
        return InterviewTopic.model_validate(
            {
                "id": topic,
                "title": title,
                "part": "functional",
                "state": "answered",
                "answers": [self._answer(topic, n, f"Question {n}?", text) for n, text in enumerate(texts, start=1)],
            }
        )

    def _record(self) -> InterviewRecord:
        return InterviewRecord.model_validate(
            {
                "project-name": "demo",
                "catalogue-version": "1",
                "started": date(2026, 1, 5),
                "ai-tool": "claude-code",
                "topics": [
                    self._topic("FT-06", "Personas", "PERSONA-ALPHA-7731 the accountant"),
                    self._topic("FT-11", "Entities", "ENTITY-BETA-4482 Invoice"),
                    self._topic("FT-03", "Reporting", "TOPIC-GAMMA-9915 monthly totals"),
                ],
            }
        )

    def _payload(self) -> Dict[str, JsonValue]:
        return {
            "entities": [
                {
                    "name": "Invoice",
                    "fields": [{"name": "total", "type": "Decimal"}],
                    "relations": [{"target": "Customer"}],
                    "states": ["Draft", "Paid"],
                    "invariants": ["Total is never negative"],
                    "questions": [],
                }
            ]
        }

    def _script(self, payload: Dict[str, JsonValue]) -> str:
        return f"import json\nprint(json.dumps({payload!r}))"

    def _agent(self, tmp_path: Path, script: str = "print('{}')", with_headless: bool = True) -> HeadlessDataModelAgent:
        return HeadlessDataModelAgent(tmp_path, StandInAiToolAdapter(script=script, with_headless=with_headless))

    def _draft(self, agent: HeadlessDataModelAgent, record: InterviewRecord) -> DataModelDraft:
        return asyncio.run(agent.draft(record))

    def test_the_agent_is_a_data_model_agent_with_its_constants(self, tmp_path: Path) -> None:
        assert isinstance(self._agent(tmp_path), DataModelAgent)
        assert HeadlessDataModelAgent.TIMEOUT_S == 600
        assert HeadlessDataModelAgent.ENTITIES_KEY == "entities"

    def test_the_brief_names_the_personas_the_entities_and_the_other_functional_topics(self, tmp_path: Path) -> None:
        brief = self._agent(tmp_path).brief(self._record())
        assert all(word in brief for word in ("FT-06", "PERSONA-ALPHA-7731"))
        assert all(word in brief for word in ("FT-11", "ENTITY-BETA-4482"))
        assert "TOPIC-GAMMA-9915" in brief

    def test_the_brief_asks_for_one_json_object_with_the_entities_and_their_parts(self, tmp_path: Path) -> None:
        brief = self._agent(tmp_path).brief(self._record())
        assert '"entities"' in brief
        for part in ("fields", "types", "relations", "states", "invariants", "questions"):
            assert part in brief

    def test_the_brief_says_never_to_change_a_persona_or_an_entity(self, tmp_path: Path) -> None:
        brief = self._agent(tmp_path).brief(self._record()).lower()
        assert "never" in brief
        assert "persona" in brief
        assert "proposal" in brief

    def test_an_unanswered_topic_is_left_out_of_the_brief(self, tmp_path: Path) -> None:
        record = self._record()
        pending = InterviewTopic.model_validate(
            {"id": "FT-04", "title": "Pending topic", "part": "functional", "state": "pending"}
        )
        record = record.model_copy(update={"topics": [*record.topics, pending]})
        assert "Pending topic" not in self._agent(tmp_path).brief(record)

    def test_a_given_draft_makes_the_brief_ask_only_for_a_check_and_the_gaps(self, tmp_path: Path) -> None:
        given = DataModelDraft.model_validate(self._payload())
        agent = self._agent(tmp_path)
        brief = agent.brief(self._record(), given)
        assert brief != agent.brief(self._record())
        assert "Invoice" in brief
        assert "gaps" in brief.lower()

    def test_read_parses_the_json_object_that_holds_the_entities(self, tmp_path: Path) -> None:
        text = json.dumps(self._payload())
        draft = self._agent(tmp_path).read(f"Here it is:\n{text}\nDone.")
        assert [entity.name for entity in draft.entities] == ["Invoice"]
        assert draft.entities[0].fields[0].type == "Decimal"

    def test_read_takes_the_last_object_that_holds_the_entities(self, tmp_path: Path) -> None:
        first = '{"entities": [{"name": "First"}]}'
        second = '{"entities": [{"name": "Second"}]}'
        other = '{"other": 1}'
        draft = self._agent(tmp_path).read(f"{first}\n{other}\n{second}\n{other}")
        assert [entity.name for entity in draft.entities] == ["Second"]

    @pytest.mark.parametrize(
        "text",
        ["", "plain words, no JSON", '{"other": []}', '{"entities": "nope"}', '{"entities": [{"fields": []}]}'],
    )
    def test_read_raises_the_failure_for_missing_or_invalid_output(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(SEDataModelAgentFailed):
            self._agent(tmp_path).read(text)

    def test_the_failure_of_an_invalid_draft_keeps_the_cause(self, tmp_path: Path) -> None:
        with pytest.raises(SEDataModelAgentFailed) as caught:
            self._agent(tmp_path).read('{"entities": [{"fields": []}]}')
        assert caught.value.__cause__ is not None

    def test_draft_runs_the_tool_and_returns_the_entities_it_printed(self, tmp_path: Path) -> None:
        draft = self._draft(self._agent(tmp_path, self._script(self._payload())), self._record())
        assert [entity.name for entity in draft.entities] == ["Invoice"]
        assert [state for state in draft.entities[0].states] == ["Draft", "Paid"]

    def test_a_tool_with_no_headless_mode_is_a_failure(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, self._script(self._payload()), with_headless=False)
        with pytest.raises(SEDataModelAgentFailed):
            self._draft(agent, self._record())

    def test_an_output_that_is_not_json_is_a_failure(self, tmp_path: Path) -> None:
        with pytest.raises(SEDataModelAgentFailed):
            self._draft(self._agent(tmp_path, "print('plain words')"), self._record())

    def test_a_failing_script_is_a_failure(self, tmp_path: Path) -> None:
        script = self._script(self._payload()) + "\nimport sys\nsys.exit(1)"
        with pytest.raises(SEDataModelAgentFailed):
            self._draft(self._agent(tmp_path, script), self._record())
