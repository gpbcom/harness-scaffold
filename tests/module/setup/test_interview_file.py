from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption
from hscaffold.module.setup.interview.catalog.file import InterviewFile
from hscaffold.module.setup.interview.exception import (
    SEInterviewFileInvalid,
    SEInterviewFileMissing,
    SEInterviewFileUnparsable,
    SEInterviewFileUnreadable,
)

SECRET: str = "topsecretvalue"


def write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "option.yaml"
    path.write_text(text, encoding="utf-8")
    return path


class TestInterviewFile:
    def test_a_valid_file_returns_its_model(self, tmp_path: Path) -> None:
        option = InterviewFile(TopicOption).read(write(tmp_path, "label: GitHub\n"))
        assert isinstance(option, TopicOption)
        assert option.label == "GitHub"

    def test_a_missing_path_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEInterviewFileMissing) as raised:
            InterviewFile(TopicOption).read(tmp_path / "absent.yaml")
        assert "absent.yaml" in raised.value.cause

    def test_a_folder_is_refused_as_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEInterviewFileUnreadable):
            InterviewFile(TopicOption).read(tmp_path)

    def test_a_file_that_is_not_utf_8_is_refused_as_unreadable(self, tmp_path: Path) -> None:
        path = tmp_path / "option.yaml"
        path.write_bytes(b"label: \xff\xfe\xfa\n")
        with pytest.raises(SEInterviewFileUnreadable):
            InterviewFile(TopicOption).read(path)

    def test_broken_yaml_is_refused_with_its_path_and_line(self, tmp_path: Path) -> None:
        path = write(tmp_path, "label: GitHub\nbad: [unclosed\nother: x\n")
        with pytest.raises(SEInterviewFileUnparsable) as raised:
            InterviewFile(TopicOption).read(path)
        assert str(path) in raised.value.cause
        assert "line " in raised.value.cause

    def test_a_label_of_201_characters_is_refused_with_its_path(self, tmp_path: Path) -> None:
        path = write(tmp_path, "label: " + "a" * 201 + "\n")
        with pytest.raises(SEInterviewFileInvalid) as raised:
            InterviewFile(TopicOption).read(path)
        assert str(path) in raised.value.cause

    def test_an_unknown_key_is_refused(self, tmp_path: Path) -> None:
        path = write(tmp_path, "label: GitHub\nunknown: 1\n")
        with pytest.raises(SEInterviewFileInvalid) as raised:
            InterviewFile(TopicOption).read(path)
        assert str(path) in raised.value.cause

    def test_the_text_of_the_file_is_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        path = write(tmp_path, f"label: {SECRET}\nunknown: {SECRET}\n")
        with pytest.raises(SEInterviewFileInvalid):
            InterviewFile(TopicOption).read(path)
        assert SECRET not in caplog.text
        good = write(tmp_path, f"label: {SECRET}\n")
        InterviewFile(TopicOption).read(good)
        assert SECRET not in caplog.text

    def test_it_logs_through_the_logger_it_is_given(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.INFO, logger="interview-test")
        path = write(tmp_path, "label: GitHub\n")
        InterviewFile(TopicOption, logging.getLogger("interview-test")).read(path)
        assert any(record.name == "interview-test" for record in caplog.records)
