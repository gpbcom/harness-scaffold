from __future__ import annotations

# Standard library imports
from datetime import date
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileKeyInvalid
from hscaffold.model.module.setup.interview.answer.carry.carry import AnswerCarry
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart
from hscaffold.module.setup.interview.answer.config.config import InterviewAnswers
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from tests.module.setup.interview.sample_source import SampleQuestionSource

DAY = date(2026, 12, 3)


def started_record() -> InterviewRecord:
    source = SampleQuestionSource()
    return AnswerRecorder().begin("acme-api", source.catalogue_version(), "claude-code", DAY, source.topics())


def question(topic_id: str) -> InterviewQuestion:
    return SampleQuestionSource().questions(topic_id)[0]


def extra_question(key: str) -> InterviewQuestion:
    return InterviewQuestion(
        id="TT-02.2",
        topic_id="TT-02",
        topic_title="Git host",
        part=InterviewPart.TECHNICAL,
        position=2,
        total=2,
        text="Another technical question?",
        harness_key=key,
    )


def answered_record() -> InterviewRecord:
    recorder = AnswerRecorder()
    record = recorder.choose(started_record(), question("TT-01"), "python", "ada", DAY)
    return recorder.choose(record, question("TT-02"), "gitlab", "ada", DAY)


def git_host_record(host: str) -> InterviewRecord:
    return AnswerRecorder().type_answer(started_record(), question("TT-02"), host, "ada", DAY)


def carried_answers() -> List[AnswerCarry]:
    return [AnswerCarry(key="languages", value=["python"]), AnswerCarry(key="git.host", value="gitlab")]


def loaded(folder: Path) -> Dict[str, Dict[str, str]]:
    return yaml.safe_load((folder / "harness.yaml").read_text(encoding="utf-8"))


class TestAnswersCarry:
    def test_an_answered_language_and_git_host_become_values(self) -> None:
        values = InterviewAnswers().values(answered_record())
        assert values == carried_answers()

    def test_a_list_section_carries_each_value_once_in_the_order_first_seen(self) -> None:
        recorder = AnswerRecorder()
        record = recorder.type_answer(answered_record(), extra_question("languages"), "typescript", "ada", DAY)
        assert InterviewAnswers().values(record) == [
            AnswerCarry(key="languages", value=["python", "typescript"]),
            AnswerCarry(key="git.host", value="gitlab"),
        ]
        repeated = recorder.type_answer(answered_record(), extra_question("languages"), "python", "ada", DAY)
        assert InterviewAnswers().values(repeated) == carried_answers()

    def test_a_typed_answer_carries_its_text(self) -> None:
        assert InterviewAnswers().values(git_host_record("gitlab")) == [AnswerCarry(key="git.host", value="gitlab")]

    def test_a_proposed_answer_is_not_carried(self) -> None:
        record = AnswerRecorder().propose(started_record(), question("TT-02"), "gitlab", "claude-code", None, DAY)
        assert InterviewAnswers().values(record) == []

    def test_an_open_answer_is_not_carried(self) -> None:
        record = AnswerRecorder().leave_open(started_record(), question("TT-02"), "Not decided.", "ada", DAY)
        assert InterviewAnswers().values(record) == []

    def test_a_not_applicable_answer_is_not_carried(self) -> None:
        record = AnswerRecorder().not_applicable(started_record(), question("TT-02"), "No git.", "ada", DAY)
        assert InterviewAnswers().values(record) == []

    @pytest.mark.parametrize("key", ["gui.theme", "ai-tools"])
    def test_a_key_the_wizard_does_not_read_is_left_out(self, key: str) -> None:
        record = AnswerRecorder().type_answer(answered_record(), extra_question(key), "dark", "ada", DAY)
        assert InterviewAnswers().values(record) == carried_answers()

    def test_carry_creates_harness_yaml_with_only_the_carried_keys(self, tmp_path: Path) -> None:
        written, differing = InterviewAnswers().carry(answered_record(), tmp_path)
        assert written == ["git.host", "languages"]
        assert differing == []
        data = loaded(tmp_path)
        assert set(data) == {"git", "languages"}
        assert data["git"] == {"host": "gitlab"}

    def test_a_second_carry_writes_nothing_and_keeps_the_bytes(self, tmp_path: Path) -> None:
        answers = InterviewAnswers()
        answers.carry(answered_record(), tmp_path)
        before = (tmp_path / "harness.yaml").read_bytes()
        written, differing = answers.carry(answered_record(), tmp_path)
        assert (written, differing) == ([], [])
        assert (tmp_path / "harness.yaml").read_bytes() == before

    def test_a_key_with_another_value_is_returned_and_not_written(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("git:\n  host: github\n", encoding="utf-8")
        before = (tmp_path / "harness.yaml").read_bytes()
        written, differing = InterviewAnswers().carry(git_host_record("gitlab"), tmp_path)
        assert (written, differing) == ([], ["git.host"])
        assert (tmp_path / "harness.yaml").read_bytes() == before

    def test_a_key_in_overwrite_is_written_over_its_other_value(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("git:\n  host: github\n", encoding="utf-8")
        written, differing = InterviewAnswers().carry(git_host_record("gitlab"), tmp_path, ["git.host"])
        assert (written, differing) == (["git.host"], [])
        assert loaded(tmp_path)["git"]["host"] == "gitlab"

    def test_differences_lists_the_keys_with_another_value_sorted(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("git:\n  host: github\n", encoding="utf-8")
        assert InterviewAnswers().differences(answered_record(), tmp_path) == ["git.host"]

    def test_differences_reads_only(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("git:\n  host: github\n", encoding="utf-8")
        before = (tmp_path / "harness.yaml").read_bytes()
        InterviewAnswers().differences(answered_record(), tmp_path)
        assert (tmp_path / "harness.yaml").read_bytes() == before

    def test_a_missing_file_is_no_difference_and_is_not_created(self, tmp_path: Path) -> None:
        assert InterviewAnswers().differences(answered_record(), tmp_path) == []
        assert not (tmp_path / "harness.yaml").exists()

    def test_an_invalid_value_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        with pytest.raises(SEHarnessFileKeyInvalid):
            InterviewAnswers().carry(git_host_record("not-a-host-at-all"), tmp_path)
        assert not (tmp_path / "harness.yaml").exists()

    def test_the_wizard_skips_the_carried_keys(self, tmp_path: Path) -> None:
        InterviewAnswers().carry(answered_record(), tmp_path)
        from_interview: List[str] = list(InterviewAnswers().read(tmp_path).from_interview)
        assert "languages" in from_interview
        assert "git" in from_interview
