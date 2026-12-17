from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import List

import pytest
import yaml

from hscaffold.core.config.exception import SEHarnessFileKeyInvalid
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.model.core.config.ai.tool.enums import AiToolId
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import TopicState
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.exception import SEInterviewOptionUnknown, SEInterviewTopicUnknown
from hscaffold.module.setup.interview.mode.revisit.revisit import InterviewRevisit
from tests.module.setup.interview.mode.revisit.helpers import DAY, LATER, Project, confirmed_record, question


def answer_of(record: InterviewRecord, topic_id: str) -> InterviewAnswer:
    topic = record.topic(topic_id)
    assert topic is not None
    return topic.answers[0]


class TestInterviewRevisit:
    def test_a_new_option_replaces_the_answer_and_keeps_the_old_one_in_its_history(self, tmp_path: Path) -> None:
        revisit = Project(tmp_path).revisit()
        revised = revisit.revise(confirmed_record(), question("TT-02"), "gitlab", "Bob", LATER)
        current = answer_of(revised, "TT-02")
        assert current.option == "gitlab"
        assert current.answer == "GitLab"
        assert current.state == AnswerState.ANSWERED
        assert current.given_by == "Bob"
        assert current.on == LATER
        assert current.harness_key == "git.host"
        assert len(current.history) == 1
        old = current.history[-1]
        assert old.option == "github"
        assert old.answer == "GitHub"
        assert old.given_by == "Ana"
        assert old.on == DAY
        assert old.history == []
        topic = revised.topic("TT-02")
        assert topic is not None
        assert topic.state == TopicState.ANSWERED
        assert topic.reason is None
        assert revised.status == RecordStatus.IN_REVIEW
        assert revised.confirmed_by is None
        assert revised.confirmed_on is None

    def test_a_second_change_appends_to_the_history_oldest_first(self, tmp_path: Path) -> None:
        revisit = Project(tmp_path).revisit()
        once = revisit.revise(confirmed_record(), question("TT-02"), "gitlab", "Bob", LATER)
        twice = revisit.revise(once, question("TT-02"), "bitbucket", "Cy", date(2026, 12, 10))
        history = answer_of(twice, "TT-02").history
        assert [item.option for item in history] == ["github", "gitlab"]

    def test_a_typed_answer_is_recorded_with_the_free_option_and_stripped(self, tmp_path: Path) -> None:
        revisit = Project(tmp_path).revisit()
        revised = revisit.revise(confirmed_record(), question("TT-02"), "  Forgejo  ", "Bob", LATER)
        current = answer_of(revised, "TT-02")
        assert current.option == AnswerRecorder.FREE_OPTION
        assert current.answer == "Forgejo"

    def test_the_same_answer_returns_the_very_same_record(self, tmp_path: Path) -> None:
        revisit = Project(tmp_path).revisit()
        record = confirmed_record()
        assert revisit.revise(record, question("TT-02"), "github", "Bob", LATER) is record

    @pytest.mark.parametrize("answer", ["", "   ", "\n\t"])
    def test_a_blank_answer_is_refused(self, tmp_path: Path, answer: str) -> None:
        revisit = Project(tmp_path).revisit()
        with pytest.raises(SEInterviewOptionUnknown):
            revisit.revise(confirmed_record(), question("TT-02"), answer, "Bob", LATER)

    def test_a_topic_the_record_lacks_is_refused(self, tmp_path: Path) -> None:
        revisit = Project(tmp_path).revisit()
        stray = question("TT-02").model_copy(update={"topic_id": "XX-99"})
        with pytest.raises(SEInterviewTopicUnknown):
            revisit.revise(confirmed_record(), stray, "gitlab", "Bob", LATER)

    def test_save_writes_the_record_and_the_harness_key_over_the_old_value(self, tmp_path: Path) -> None:
        project = Project(tmp_path)
        assert project.revisit().save(question("TT-02"), "gitlab", "Bob") is True
        data = yaml.safe_load(project.harness_path.read_text(encoding="utf-8"))
        assert data["git"]["host"] == "gitlab"
        text = project.record_path.read_text(encoding="utf-8")
        assert "GitLab" in text
        assert "in-review" in text

    def test_an_invalid_value_changes_neither_file(self, tmp_path: Path) -> None:
        project = Project(tmp_path)
        before = project.bytes()
        with pytest.raises(SEHarnessFileKeyInvalid):
            project.revisit().save(question("TT-02"), "nowhere", "Bob")
        assert project.bytes() == before

    def test_keeping_the_answer_returns_false_and_writes_nothing(self, tmp_path: Path) -> None:
        project = Project(tmp_path)
        before = project.bytes()
        assert project.revisit().save(question("TT-02"), "github", "Bob") is False
        assert project.bytes() == before

    def test_show_lists_the_answers_with_their_dates_authors_and_the_next_step(self, tmp_path: Path) -> None:
        project = Project(tmp_path)
        before = project.bytes()
        assert project.revisit(AiToolId.CLAUDE_CODE).show("TT-02") == ExitCode.SUCCESS
        output = project.probe.output.getvalue()
        assert "TT-02 Git host" in output
        assert "state: answered" in output
        assert "GitHub" in output
        assert "Ana" in output
        assert "2026-12-03" in output
        assert InterviewRevisit.NEXT_STEP.format(tool="claude-code", topic="TT-02") in output
        assert project.bytes() == before

    def test_show_names_the_nearest_topics_of_an_unknown_id_and_writes_nothing(self, tmp_path: Path) -> None:
        project = Project(tmp_path)
        before = project.bytes()
        with pytest.raises(SEInterviewTopicUnknown) as caught:
            project.revisit().show("TT-2")
        assert caught.value.cause == "Invalid topic: 'TT-2'."
        assert "TT-02 Git host" in caught.value.action
        assert project.bytes() == before

    def test_nearest_lists_at_most_the_maximum_closest_first(self, tmp_path: Path) -> None:
        names: List[str] = InterviewRevisit(Project(tmp_path).roots).nearest(confirmed_record(), "TT-02")
        assert names[0] == "TT-02 Git host"
        assert len(names) <= InterviewRevisit.NEAREST_MAX

    def test_show_without_a_terminal_is_refused_and_writes_nothing(self, tmp_path: Path) -> None:
        project = Project(tmp_path)
        project.probe.interactive = False
        before = project.bytes()
        with pytest.raises(SETerminalNonInteractiveError):
            project.revisit().show("TT-02")
        assert project.bytes() == before
