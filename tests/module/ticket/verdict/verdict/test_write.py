from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.model.module.ticket.verdict.enums import CheckStatus
from hscaffold.module.ticket.verdict.exception import SEVerdictFileMissing, SEVerdictFileUnreadable
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.module.ticket.verdict.verdict.helpers import (
    TICKET,
    a_file,
    a_written_file,
    sample_commands,
    sample_outputs,
    sample_record,
)


class TestVerdictFileWrite:
    def _checks(self, file: VerdictFile) -> Dict[str, Dict[str, JsonValue]]:
        data = json.loads(file.path.read_text(encoding="utf-8"))
        return {check["name"]: check for check in data["checks"]}

    def test_the_file_is_verdict_json_in_the_run_folder_of_the_ticket(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)

        assert file.path == tmp_path / ".git" / VerdictFile.FOLDER / TICKET / VerdictFile.FILE_NAME
        assert VerdictFile.FILE_NAME == "verdict.json"

    def test_a_file_that_was_not_written_does_not_exist(self, tmp_path: Path) -> None:
        assert not a_file(tmp_path).exists()

    def test_write_makes_the_folders_and_returns_the_path(self, tmp_path: Path) -> None:
        file = a_file(tmp_path)

        written = file.write(sample_record())

        assert written == file.path
        assert file.exists()

    def test_each_check_has_its_name_command_exit_code_status_and_output(self, tmp_path: Path) -> None:
        file = a_written_file(tmp_path)

        checks = self._checks(file)

        lint = checks["python-lint"]
        assert lint["command"] == sample_commands()["python-lint"]
        assert lint["exit-code"] == 1
        assert lint["status"] == "failed"
        assert lint["output"] == sample_outputs()["python-lint"]
        assert checks["merge"]["exit-code"] == 0
        assert checks["merge"]["status"] == "passed"

    def test_the_skipped_check_appears_as_skipped_and_never_as_passed(self, tmp_path: Path) -> None:
        checks = self._checks(a_written_file(tmp_path))

        assert checks["typescript"]["status"] == CheckStatus.SKIPPED.value == "skipped"

    def test_the_timed_out_check_appears_as_timed_out_and_never_as_passed(self, tmp_path: Path) -> None:
        checks = self._checks(a_written_file(tmp_path))

        assert checks["build"]["status"] == CheckStatus.TIMED_OUT.value == "timed-out"
        assert checks["build"]["exit-code"] is None
        assert checks["build"]["output"] == sample_outputs()["build"]

    def test_only_the_passing_check_is_passed(self, tmp_path: Path) -> None:
        checks = self._checks(a_written_file(tmp_path))

        passed: List[str] = [name for name, check in checks.items() if check["status"] == "passed"]

        assert passed == ["merge"]

    def test_the_file_holds_every_check_once_in_order(self, tmp_path: Path) -> None:
        file = a_written_file(tmp_path)

        data = json.loads(file.path.read_text(encoding="utf-8"))

        assert [check["name"] for check in data["checks"]] == [check.name for check in sample_record().checks]
        assert data["ticket"] == TICKET
        assert data["passed"] is False

    def test_the_write_leaves_only_the_verdict_in_its_folder(self, tmp_path: Path) -> None:
        file = a_written_file(tmp_path)

        assert [path.name for path in file.path.parent.iterdir()] == [VerdictFile.FILE_NAME]

    def test_writing_again_replaces_the_file(self, tmp_path: Path) -> None:
        file = a_written_file(tmp_path)
        shorter = sample_record().model_copy(update={"checks": sample_record().checks[:2]})

        file.write(shorter)

        assert [check["name"] for check in json.loads(file.path.read_text(encoding="utf-8"))["checks"]] == [
            check.name for check in shorter.checks
        ]
        assert [path.name for path in file.path.parent.iterdir()] == [VerdictFile.FILE_NAME]

    def test_read_gives_back_what_was_written(self, tmp_path: Path) -> None:
        file = a_written_file(tmp_path)

        assert file.read() == sample_record()

    def test_a_missing_file_cannot_be_read(self, tmp_path: Path) -> None:
        with pytest.raises(SEVerdictFileMissing):
            a_file(tmp_path).read()

    @pytest.mark.parametrize(
        "content",
        [b"not json at all", b"[1, 2]", b"{}", b'{"ticket": "bad", "passed": true, "checks": []}', b"\xff\xfe\x00"],
    )
    def test_a_file_that_is_not_a_valid_record_cannot_be_read(self, tmp_path: Path, content: bytes) -> None:
        file = a_file(tmp_path)
        file.path.parent.mkdir(parents=True)
        file.path.write_bytes(content)

        with pytest.raises(SEVerdictFileUnreadable):
            file.read()

    def test_the_write_is_logged_with_counts_and_never_the_content(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.INFO):
            a_file(tmp_path).write(sample_record())

        messages = " ".join(record.getMessage() for record in caplog.records if record.levelno == logging.INFO)
        assert messages
        assert "E501 line too long" not in messages
