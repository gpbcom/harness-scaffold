from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.module.spec.data.model.exception import SEDataModelAgentFailed, SEDataModelNotConfirmed
from hscaffold.module.spec.data.model.gate.gate import StorageGate
from hscaffold.module.spec.data.model.model import DataModelFlow
from hscaffold.module.spec.data.model.record.record import DataModelRecord
from tests.module.spec.data.model.helpers import DataModelProject
from tests.module.spec.data.model.stand_in_agent import StandInAgent


class TestDataModelFlow:
    def _topic(self, record: InterviewRecord, topic_id: str) -> InterviewTopic:
        (topic,) = [topic for topic in record.topics if topic.id == topic_id]
        return topic

    def _pages_of(self, project: DataModelProject) -> List[str]:
        return [page.rsplit("/", 1)[-1] for page in project.pages()]

    def test_the_flow_pins_its_keys_and_texts(self) -> None:
        assert DataModelFlow.CONFIRM_KEYS == ("c", "n", "w")
        assert DataModelFlow.NOW_TEXT == "Storage is asked now: answer TT-34 and TT-35 by hand."
        assert DataModelFlow.NOTHING_TEXT == "No entity was approved, so nothing was written."
        assert DataModelFlow.WROTE_TEXT == "Wrote {path}."
        assert DataModelFlow.ANSWER_FROM == "a terminal"

    @pytest.mark.parametrize(
        ("personas", "entities", "named"),
        [(True, False, ["FT-11"]), (False, True, ["FT-06"]), (False, False, ["FT-06", "FT-11"])],
    )
    def test_personas_and_entities_not_confirmed_complete_are_refused_naming_the_missing_part(
        self, workspace: Path, personas: bool, entities: bool, named: List[str]
    ) -> None:
        project = DataModelProject(workspace, personas=personas, entities=entities, confirmed=False)
        agent = StandInAgent([project.draft()])
        before = project.snapshot()

        with pytest.raises(SEDataModelNotConfirmed) as raised:
            project.run(agent)

        assert all(name in raised.value.cause for name in named)
        assert agent.calls == 0
        assert project.snapshot() == before

    def test_the_storage_question_is_asked_once_both_topics_are_answered_and_not_confirmed(
        self, workspace: Path
    ) -> None:
        project = DataModelProject(workspace, keys="w\n", confirmed=False)
        agent = StandInAgent([project.draft()])

        project.run(agent)

        assert StorageGate.QUESTION in project.output()

    def test_c_confirms_writes_the_gate_answer_and_goes_on_to_the_draft(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="c\na\na\n", confirmed=False)
        agent = StandInAgent([project.draft()])

        code = project.run(agent)

        record = project.record()
        assert code == ExitCode.SUCCESS
        assert agent.calls == 1
        assert StorageGate().state(record) == "open"
        assert DataModelRecord().entities(record) == ["Invoice", "Customer"]
        assert len(project.pages()) == 2

    def test_enter_takes_the_first_key_which_confirms(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="\na\na\n", confirmed=False)
        agent = StandInAgent([project.draft()])

        project.run(agent)

        assert agent.calls == 1
        assert StorageGate().state(project.record()) == "open"

    def test_n_lifts_the_gate_prints_what_is_next_and_drafts_nothing(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="n\n", confirmed=False)
        agent = StandInAgent([project.draft()])
        before = project.record()

        code = project.run(agent)

        record = project.record()
        assert code == ExitCode.SUCCESS
        assert agent.calls == 0
        assert DataModelFlow.NOW_TEXT in project.output()
        assert StorageGate().state(record) == "lifted"
        assert self._topic(record, "FT-06") == self._topic(before, "FT-06")
        assert self._topic(record, "FT-11") == self._topic(before, "FT-11")
        assert project.pages() == []

    def test_w_waits_and_writes_nothing(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="w\n", confirmed=False)
        agent = StandInAgent([project.draft()])
        before = project.snapshot()

        code = project.run(agent)

        assert code == ExitCode.SUCCESS
        assert agent.calls == 0
        assert project.snapshot() == before

    def test_no_entity_page_exists_before_the_person_approves(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="a\na\n")
        agent = StandInAgent([project.draft()], observe=project.pages)

        project.run(agent)

        assert agent.seen == [[]]
        assert len(project.pages()) == 2

    def test_each_approved_entity_has_its_page_with_its_fields_relations_states_and_invariants(
        self, workspace: Path
    ) -> None:
        project = DataModelProject(workspace, keys="a\na\n")
        agent = StandInAgent([project.draft()])

        code = project.run(agent)

        invoice = project.page_text("Invoice")
        customer = project.page_text("Customer")
        assert code == ExitCode.SUCCESS
        assert agent.calls == 1
        assert agent.givens == [None]
        for text in ("number", "string", "total", "decimal", "Customer", "is billed to", "draft", "paid"):
            assert text in invoice
        assert "The total is never negative." in invoice
        for text in ("email", "active", "closed", "The email is unique."):
            assert text in customer

    def test_each_page_written_is_printed(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="a\na\n")

        project.run(StandInAgent([project.draft()]))

        output = project.output()
        assert len(project.pages()) == 2
        for page in project.pages():
            assert DataModelFlow.WROTE_TEXT.format(path=page) in output

    def test_each_approved_entity_is_an_answer_of_the_record_given_by_the_person(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="a\na\n")

        project.run(StandInAgent([project.draft()]))

        record = project.record()
        topic = self._topic(record, "TT-35")
        for name in ("Invoice", "Customer"):
            question = DataModelRecord.QUESTION.format(name=name)
            assert [answer.given_by for answer in topic.answers if answer.question == question] == [project.PERSON]
        assert DataModelRecord().entities(record) == ["Invoice", "Customer"]
        assert StorageGate().state(record) == "open"

    def test_the_personas_and_the_entities_of_the_record_are_never_changed(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="a\nr\n")
        before = project.record()

        project.run(StandInAgent([project.draft()]))

        record = project.record()
        assert self._topic(record, "FT-06") == self._topic(before, "FT-06")
        assert self._topic(record, "FT-11") == self._topic(before, "FT-11")

    def test_a_rejected_entity_is_neither_in_the_record_nor_a_page(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="a\nr\n")

        code = project.run(StandInAgent([project.draft()]))

        assert code == ExitCode.SUCCESS
        assert DataModelRecord().entities(project.record()) == ["Invoice"]
        assert [name for name in self._pages_of(project) if name.endswith("-invoice.md")] == self._pages_of(project)
        assert len(project.pages()) == 1

    def test_an_entity_the_record_does_not_name_is_rejected_by_enter_and_never_written(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="a\na\n\n")
        draft = project.draft(project.invoice(), project.customer(), project.refund())

        project.run(StandInAgent([draft]))

        assert DataModelRecord().entities(project.record()) == ["Invoice", "Customer"]
        assert len(project.pages()) == 2
        assert "Refund" in project.output()

    def test_an_unknown_entity_the_person_approves_is_added(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="a\na\na\n")
        draft = project.draft(project.invoice(), project.customer(), project.refund())

        project.run(StandInAgent([draft]))

        assert DataModelRecord().entities(project.record()) == ["Invoice", "Customer", "Refund"]
        assert len(project.pages()) == 3

    def test_a_changed_entity_is_redrafted_once_by_the_agent_and_asked_again(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="c\na\na\n")
        first = project.draft()
        again = project.draft(project.invoice(extra_field="due"))
        agent = StandInAgent([first, again])

        code = project.run(agent)

        assert code == ExitCode.SUCCESS
        assert agent.calls == 2
        assert agent.givens[0] is None
        assert agent.givens[1] is not None
        assert [entity.name for entity in agent.givens[1].entities] == ["Invoice"]
        assert sorted(DataModelRecord().entities(project.record())) == ["Customer", "Invoice"]
        assert "due" in project.page_text("Invoice")
        assert len(project.pages()) == 2

    def test_a_second_change_counts_as_a_rejection(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="c\na\nc\n")
        agent = StandInAgent([project.draft(), project.draft(project.invoice(extra_field="due"))])

        project.run(agent)

        assert agent.calls == 2
        assert DataModelRecord().entities(project.record()) == ["Customer"]
        assert len(project.pages()) == 1

    def test_a_failing_agent_is_let_through_and_nothing_is_written(self, workspace: Path) -> None:
        project = DataModelProject(workspace)
        agent = StandInAgent(failure=SEDataModelAgentFailed("The agent failed.", "Run it again."))
        before = project.snapshot()

        with pytest.raises(SEDataModelAgentFailed):
            project.run(agent)

        assert agent.calls == 1
        assert project.snapshot() == before

    def test_no_approved_entity_prints_that_nothing_was_written_and_writes_nothing(self, workspace: Path) -> None:
        project = DataModelProject(workspace, keys="r\nr\n")
        before = project.snapshot()

        code = project.run(StandInAgent([project.draft()]))

        assert code == ExitCode.SUCCESS
        assert DataModelFlow.NOTHING_TEXT in project.output()
        assert project.snapshot() == before

    def test_an_agent_that_drafts_no_entity_writes_nothing(self, workspace: Path) -> None:
        project = DataModelProject(workspace)
        before = project.snapshot()

        code = project.run(StandInAgent([DataModelDraft()]))

        assert code == ExitCode.SUCCESS
        assert DataModelFlow.NOTHING_TEXT in project.output()
        assert project.snapshot() == before

    def test_without_a_terminal_the_review_is_refused_and_nothing_is_written(self, workspace: Path) -> None:
        project = DataModelProject(workspace, interactive=False)
        before = project.snapshot()

        with pytest.raises(SETerminalNonInteractiveError):
            project.run(StandInAgent([project.draft()]))

        assert project.snapshot() == before
