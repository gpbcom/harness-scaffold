from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.commands.checks_command import ChecksCommand
from bootstrap_harness.checks.models.check_entry import CheckEntry
from bootstrap_harness.checks.models.check_status import CheckStatus
from bootstrap_harness.checks.verdicts.verdict_file import VerdictFile

TICKET = "T9.01"


def entries(count: int) -> List[CheckEntry]:
    return [
        CheckEntry(
            name=f"check-{number:02d}",
            command=f"run check {number}",
            exit_code=0,
            status=CheckStatus.PASSED,
            output="x" * 120,
        )
        for number in range(count)
    ]


def a_command(tmp_path: Path, count: int = 6) -> ChecksCommand:
    command = ChecksCommand()
    command.verdict_file = VerdictFile(tmp_path)
    command.verdict_file.write(TICKET, {"passed": True}, entries(count))
    return command


class TestVerdictPageCommand:
    def test_the_option_names_are_page_and_page_size(self) -> None:
        assert ChecksCommand.PAGE_OPTION == "--page"
        assert ChecksCommand.PAGE_SIZE_OPTION == "--page-size"

    def test_page_zero_prints_the_first_page_as_one_json_line(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        command = a_command(tmp_path)
        code = command.handle(["--ticket", TICKET, "--page", "0"])
        captured = capsys.readouterr()
        assert code == 0
        assert len(captured.out.splitlines()) == 1
        assert json.loads(captured.out) == VerdictFile(tmp_path).page(TICKET, 0)

    def test_paging_runs_no_check_and_writes_no_evidence_file(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        command = a_command(tmp_path)
        folder = VerdictFile(tmp_path).path(TICKET).parent
        command.handle(["--ticket", TICKET, "--page", "0"])
        capsys.readouterr()
        assert sorted(path.name for path in folder.iterdir()) == [VerdictFile.FILE_NAME]

    def test_the_page_size_is_passed_as_size_chars(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        command = a_command(tmp_path)
        code = command.handle(["--ticket", TICKET, "--page", "0", "--page-size", "300"])
        printed = json.loads(capsys.readouterr().out)
        assert code == 0
        assert printed == VerdictFile(tmp_path).page(TICKET, 0, 300)
        assert printed["size_chars"] == 300

    def test_following_next_offset_gives_every_check_once(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        command = a_command(tmp_path, 8)
        names: List[str] = []
        offset = 0
        for _ in range(50):
            assert command.handle(["--ticket", TICKET, "--page", str(offset), "--page-size", "400"]) == 0
            page = json.loads(capsys.readouterr().out)
            names.extend(check["name"] for check in page["checks"])
            if page["next_offset"] is None:
                break
            offset = page["next_offset"]
        assert names == [f"check-{number:02d}" for number in range(8)]

    def test_a_missing_verdict_file_returns_one_with_the_error_on_stderr(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        command = ChecksCommand()
        command.verdict_file = VerdictFile(tmp_path)
        code = command.handle(["--ticket", TICKET, "--page", "0"])
        captured = capsys.readouterr()
        assert code == 1
        assert captured.out == ""
        assert captured.err.strip() != ""

    def test_an_offset_past_the_total_returns_one_with_nothing_on_stdout(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        command = a_command(tmp_path)
        total = VerdictFile(tmp_path).page(TICKET, 0)["total"]
        assert isinstance(total, int)
        code = command.handle(["--ticket", TICKET, "--page", str(total + 1)])
        captured = capsys.readouterr()
        assert code == 1
        assert captured.out == ""
        assert captured.err.strip() != ""

    @pytest.mark.parametrize(
        "argv",
        [
            ["--ticket", TICKET, "--page", "first"],
            ["--ticket", TICKET, "--page", "0", "--page-size", "big"],
            ["--ticket", "not-a-ticket", "--page", "0"],
        ],
    )
    def test_bad_arguments_print_the_usage_and_return_two(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: List[str]
    ) -> None:
        command = a_command(tmp_path)
        code = command.handle(argv)
        captured = capsys.readouterr()
        assert code == 2
        assert captured.out == ""
        assert "checks.py" in captured.err
