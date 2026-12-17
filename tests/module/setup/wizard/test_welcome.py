from __future__ import annotations

# Standard library imports
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.model.module.setup.check.result.result import CheckResult
from hscaffold.module.setup.wizard.wizard import SetupWizard
from tests.module.lifecycle.tty import TtyProbe


def a_result(name: str, status: CheckStatus, detail: str) -> CheckResult:
    return CheckResult(name=name, status=status, detail=detail)


RESULTS: List[CheckResult] = [
    a_result("Operating system", CheckStatus.OK, "Linux 7.0 x86_64"),
    a_result("Terminal", CheckStatus.WARN, "not interactive"),
    a_result("Git", CheckStatus.FAIL, "not found"),
]


def a_wizard(answers: str = "\n") -> Tuple[SetupWizard, TtyProbe]:
    probe = TtyProbe(answers=answers)
    return SetupWizard(version="1.2.3", console=TerminalConsole(probe=probe)), probe


class TestWizardWelcome:
    def test_the_header_names_the_version_and_the_title(self) -> None:
        wizard, probe = a_wizard()
        wizard.show_welcome(RESULTS)
        output = probe.output.getvalue()
        assert "hscaffold 1.2.3" in output
        assert SetupWizard.TITLE in output

    def test_the_introduction_says_nothing_is_written_before_the_summary(self) -> None:
        wizard, probe = a_wizard()
        wizard.show_welcome(RESULTS)
        output = probe.output.getvalue()
        assert "Set up the harness and the skeleton of a new project." in output
        assert "Nothing is written until you confirm the summary." in output

    @pytest.mark.parametrize(
        ("word", "name", "detail"),
        [
            ("ok", "Operating system", "Linux 7.0 x86_64"),
            ("warn", "Terminal", "not interactive"),
            ("fail", "Git", "not found"),
        ],
    )
    def test_each_result_is_a_line_with_its_word_its_name_and_its_detail(
        self, word: str, name: str, detail: str
    ) -> None:
        wizard, probe = a_wizard()
        wizard.show_welcome(RESULTS)
        output = probe.output.getvalue()
        assert "Machine check" in output
        line = next(line for line in output.splitlines() if name in line)
        assert word in line
        assert detail in line

    def test_no_escape_code_is_printed_under_no_color(self) -> None:
        wizard, probe = a_wizard()
        wizard.show_welcome(RESULTS)
        assert "\x1b" not in probe.output.getvalue()

    def test_the_folder_check_shows_its_title_and_line(self) -> None:
        wizard, probe = a_wizard()
        wizard.show_folder(a_result("Folder", CheckStatus.OK, "/tmp/acme is empty"))
        output = probe.output.getvalue()
        assert "Folder check" in output
        assert "/tmp/acme is empty" in output
        assert "ok" in output

    @pytest.mark.parametrize("word", ["ok", "warn", "fail"])
    def test_each_status_is_written_as_its_word(self, word: str) -> None:
        wizard, probe = a_wizard()
        wizard.show_folder(a_result("Folder", CheckStatus(word), "detail"))
        assert word in probe.output.getvalue()

    def test_wait_writes_the_start_line_and_reads_one_line(self) -> None:
        wizard, probe = a_wizard(answers="\nrest\n")
        wizard.wait()
        assert SetupWizard.START_LINE in probe.output.getvalue()
        assert probe.stdin is not None
        assert probe.stdin.readline() == "rest\n"
