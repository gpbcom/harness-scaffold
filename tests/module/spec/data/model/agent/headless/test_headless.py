from __future__ import annotations

# Standard library imports
import asyncio
import json
import logging
from datetime import date
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.module.spec.data.model.agent.agent import DataModelAgent
from hscaffold.module.spec.data.model.agent.headless.headless import HeadlessDataModelAgent
from hscaffold.module.spec.data.model.exception import SEDataModelAgentFailed
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.qa.scenario.agent.stand_in_adapter import RecordingAdapter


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

    def _script(self, reply: str, before: str = "") -> str:
        return f"{before}\nprint({reply!a})"

    def _agent(
        self, project: Path, config: HarnessConfig, tool: Optional[StandInAiToolAdapter] = None
    ) -> HeadlessDataModelAgent:
        adapter = tool if tool is not None else RecordingAdapter()
        return HeadlessDataModelAgent(
            project,
            config,
            routing=AgentRouting(config, adapters={"gemini": adapter}),
            journal=CallJournal(project, home=project.parent / "home"),
        )

    def _draft(self, agent: HeadlessDataModelAgent) -> DataModelDraft:
        return asyncio.run(agent.draft(self._record()))

    def test_the_agent_is_a_data_model_agent_of_the_data_modeller_kind(
        self, project: Path, config: HarnessConfig
    ) -> None:
        assert isinstance(self._agent(project, config), DataModelAgent)
        assert HeadlessDataModelAgent.TASK_ID == "data-model"
        assert HeadlessDataModelAgent.KIND == AgentKind.DATA_MODELLER
        assert HeadlessDataModelAgent.ACTION == "Check the AI coding tool, then draft again."

    def test_the_agent_routes_from_its_configuration_by_default(self, project: Path, config: HarnessConfig) -> None:
        agent = HeadlessDataModelAgent(project, config)
        assert (agent.root, agent.config) == (project, config)
        assert isinstance(agent.routing, AgentRouting)

    @pytest.mark.parametrize("name", ["TIMEOUT_S", "TIER", "ENTITIES_KEY", "read", "_last_object"])
    def test_the_agent_no_longer_has_its_own_run_or_reader(self, name: str) -> None:
        assert not hasattr(HeadlessDataModelAgent, name)

    def test_the_brief_names_the_personas_the_entities_and_the_other_functional_topics(
        self, project: Path, config: HarnessConfig
    ) -> None:
        brief = self._agent(project, config).brief(self._record())
        assert all(word in brief for word in ("FT-06", "PERSONA-ALPHA-7731"))
        assert all(word in brief for word in ("FT-11", "ENTITY-BETA-4482"))
        assert "TOPIC-GAMMA-9915" in brief

    def test_an_unanswered_topic_is_left_out_of_the_brief(self, project: Path, config: HarnessConfig) -> None:
        record = self._record()
        pending = InterviewTopic.model_validate(
            {"id": "FT-04", "title": "Pending topic", "part": "functional", "state": "pending"}
        )
        record = record.model_copy(update={"topics": [*record.topics, pending]})
        assert "Pending topic" not in self._agent(project, config).brief(record)

    def test_the_brief_asks_for_a_draft_when_the_person_gave_no_model(
        self, project: Path, config: HarnessConfig
    ) -> None:
        brief = self._agent(project, config).brief(self._record())
        for part in ("INTRODUCTION", "DRAFT_ASK", "LIMITS", "SHAPE"):
            assert getattr(HeadlessDataModelAgent, part) in brief
        assert HeadlessDataModelAgent.CHECK_ASK not in brief

    def test_the_brief_asks_only_for_a_check_of_the_model_of_the_person(
        self, project: Path, config: HarnessConfig
    ) -> None:
        given = DataModelDraft.model_validate(self._payload())
        brief = self._agent(project, config).brief(self._record(), given)
        assert HeadlessDataModelAgent.CHECK_ASK in brief
        assert HeadlessDataModelAgent.DRAFT_ASK not in brief
        assert given.model_dump_json() in brief

    def test_draft_returns_the_entities_the_data_modeller_answered(self, project: Path, config: HarnessConfig) -> None:
        tool = RecordingAdapter(self._script(json.dumps(self._payload())))
        draft = self._draft(self._agent(project, config, tool))
        assert draft == DataModelDraft.model_validate(self._payload())

    def test_the_request_is_of_a_data_modeller_with_no_tools(self, project: Path, config: HarnessConfig) -> None:
        tool = RecordingAdapter(self._script(json.dumps(self._payload())))
        self._draft(self._agent(project, config, tool))
        assert [(request.agent_kind, request.tools) for request in tool.requests] == [(AgentKind.DATA_MODELLER, [])]
        assert tool.requests[0].task_id == "data-model"

    def test_the_data_modeller_works_in_an_empty_throwaway_folder(
        self, project: Path, config: HarnessConfig, tmp_path: Path
    ) -> None:
        (project / "README.md").write_text("# Sample\n", encoding="utf-8")
        seen = tmp_path / "seen.json"
        before = (
            "import json, os\n"
            "from pathlib import Path\n"
            f"Path({str(seen)!a}).write_text(json.dumps([os.getcwd(), os.listdir()]), encoding='utf-8')"
        )
        tool = RecordingAdapter(self._script(json.dumps(self._payload()), before))
        self._draft(self._agent(project, config, tool))
        folder, entries = json.loads(seen.read_text(encoding="utf-8"))
        assert Path(folder) != project
        assert entries == []
        assert not Path(folder).exists()

    def test_drafting_never_writes_an_answer_of_the_person(self, project: Path, config: HarnessConfig) -> None:
        record = self._record()
        before = record.model_dump_json()
        tool = RecordingAdapter(self._script(json.dumps(self._payload())))
        asyncio.run(self._agent(project, config, tool).draft(record))
        assert record.model_dump_json() == before
        assert list(project.iterdir()) == []

    @pytest.mark.parametrize(
        "reply",
        ['{"other": []}', '{"entities": "nope"}', '{"entities": [{"fields": []}]}'],
    )
    def test_an_invalid_draft_is_asked_again_then_fails(self, project: Path, config: HarnessConfig, reply: str) -> None:
        tool = RecordingAdapter(self._script(reply))
        with pytest.raises(SEDataModelAgentFailed) as caught:
            self._draft(self._agent(project, config, tool))
        assert len(tool.requests) == 2
        assert caught.value.__cause__ is not None
        assert caught.value.action == HeadlessDataModelAgent.ACTION

    def test_a_draft_given_only_in_the_text_is_a_failure(self, project: Path, config: HarnessConfig) -> None:
        tool = RecordingAdapter(self._script(f"Here it is: {json.dumps(self._payload())} Done."))
        with pytest.raises(SEDataModelAgentFailed):
            self._draft(self._agent(project, config, tool))
        assert len(tool.requests) == 2

    def test_a_missing_executable_fails_with_no_second_attempt(
        self, project: Path, config: HarnessConfig, tmp_path: Path
    ) -> None:
        tool = StandInAiToolAdapter(executable=str(tmp_path / "no-such-tool"))
        agent = self._agent(project, config, tool)
        with pytest.raises(SEDataModelAgentFailed):
            self._draft(agent)
        assert agent.journal is not None
        assert [record.attempts for record in agent.journal.read()] == [1]

    def test_a_write_in_the_folder_is_refused(self, project: Path, config: HarnessConfig) -> None:
        before = "from pathlib import Path\nPath('written.txt').write_text('x', encoding='utf-8')"
        tool = RecordingAdapter(self._script(json.dumps(self._payload()), before))
        with pytest.raises(SEDataModelAgentFailed) as caught:
            self._draft(self._agent(project, config, tool))
        assert isinstance(caught.value.__cause__, SEAgentWriteRefused)
        assert caught.value.action == HeadlessDataModelAgent.ACTION

    @pytest.mark.parametrize("reply", ['{"entities": []}', "plain words"])
    def test_neither_the_brief_nor_the_record_text_is_logged(
        self, project: Path, config: HarnessConfig, caplog: pytest.LogCaptureFixture, reply: str
    ) -> None:
        caplog.set_level(logging.DEBUG)
        agent = self._agent(project, config, RecordingAdapter(self._script(reply)))
        try:
            self._draft(agent)
        except SEDataModelAgentFailed:
            assert reply == "plain words"
        for secret in ("PERSONA-ALPHA-7731", "ENTITY-BETA-4482", "TOPIC-GAMMA-9915", agent.INTRODUCTION):
            assert secret not in caplog.text
