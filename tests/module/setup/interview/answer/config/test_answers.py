from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.setup.exception import SESetupInterviewAnswerInvalidError
from hscaffold.module.setup.interview.answer.config.config import InterviewAnswers


def write(folder: Path, text: str) -> Path:
    path = folder / "harness.yaml"
    path.write_text(text, encoding="utf-8")
    return path


class TestInterviewAnswers:
    def test_a_folder_without_a_harness_file_gives_no_answers(self, tmp_path: Path) -> None:
        answers = InterviewAnswers().read(tmp_path)
        assert answers.from_interview == []
        assert answers.languages == []

    def test_only_the_keys_present_are_taken(self, tmp_path: Path) -> None:
        write(tmp_path, "git:\n  host: gitlab\n")
        answers = InterviewAnswers().read(tmp_path)
        assert answers.from_interview == ["git"]
        assert answers.git is not None
        assert answers.git.host == "gitlab"
        assert answers.languages == []

    def test_languages_are_read_as_ids_or_mappings(self, tmp_path: Path) -> None:
        write(tmp_path, "languages:\n  - python\n  - {id: typescript, toolchain: npm}\n")
        answers = InterviewAnswers().read(tmp_path)
        assert answers.from_interview == ["languages"]
        assert [choice.id for choice in answers.languages] == ["python", "typescript"]
        assert answers.languages[1].toolchain == "npm"

    def test_an_unknown_top_level_key_is_left_alone(self, tmp_path: Path) -> None:
        write(tmp_path, "something-else: 1\ngit:\n  host: gitlab\n")
        answers = InterviewAnswers().read(tmp_path)
        assert answers.from_interview == ["git"]

    @pytest.mark.parametrize(
        ("text", "name"),
        [
            ("git:\n  host: nowhere\n", "git"),
            ("- a\n- b\n", "harness.yaml"),
            ("git: [unclosed\n", "harness.yaml"),
        ],
    )
    def test_a_refused_file_exits_with_the_usage_code_naming_the_field(
        self, tmp_path: Path, text: str, name: str
    ) -> None:
        write(tmp_path, text)
        with pytest.raises(SESetupInterviewAnswerInvalidError) as raised:
            InterviewAnswers().read(tmp_path)
        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert name in str(raised.value)
