from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.model.module.setup.check.result.result import CheckResult
from hscaffold.module.setup.wizard.wizard import SetupWizard
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.tty import TtyProbe

STAND_IN_MODULE = "wizard_stand_in_capture"
BROKEN_MODULE = "wizard_broken_capture"
STAND_IN_SOURCE = """from hscaffold.extension.adapter.capture.capture import Capture


class StandInCapture(Capture):
    pass
"""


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


def a_capture_package(site: Path, module: str, source: str, class_name: str) -> None:
    package = ThrowAwayPackage(site, "wizard-capture").module(module, source)
    package.declare("hscaffold.captures", "playwright", f"{module}:{class_name}").install()


def a_welcome(tmp_path: Path, registry: Registry) -> Tuple[SetupWizard, TtyProbe]:
    folder = tmp_path / "project"
    folder.mkdir()
    probe = TtyProbe(answers="\n")
    console = TerminalConsole(probe=probe)
    return SetupWizard(folder=folder, version="1.2.3", registry=registry, console=console), probe


@pytest.fixture
def site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    folder = tmp_path / "site"
    folder.mkdir()
    monkeypatch.syspath_prepend(str(folder))
    yield folder
    sys.modules.pop(STAND_IN_MODULE, None)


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

    @pytest.mark.parametrize(
        "broken_source",
        [None, "raise ImportError('No module named playwright')\n"],
        ids=["not-registered", "not-importable"],
    )
    def test_a_capture_driver_that_cannot_be_loaded_is_a_warning_naming_the_extra_and_the_setup_goes_on(
        self, tmp_path: Path, site: Path, broken_source: Optional[str]
    ) -> None:
        if broken_source is not None:
            a_capture_package(site, BROKEN_MODULE, broken_source, "BrowserCapture")
        wizard, probe = a_welcome(tmp_path, Registry(paths=[str(site)]))
        asyncio.run(wizard._welcome())
        output = probe.output.getvalue()
        badge = wizard.console.theme.badge(LineKind.WARNING, probe.is_plain())
        lines = [line for line in output.splitlines() if "warn capture:" in line]
        assert len(lines) == 1
        assert lines[0].startswith(f"{badge} warn capture: ")
        assert "harness-scaffold[gui]" in lines[0]
        assert lines[0].endswith(" Needed only for a project with a graphical interface.")
        assert output.index("Folder check") < output.index(lines[0]) < output.index(SetupWizard.START_LINE)

    def test_a_capture_driver_that_loads_leaves_the_welcome_screen_without_a_capture_line(
        self, tmp_path: Path, site: Path
    ) -> None:
        a_capture_package(site, STAND_IN_MODULE, STAND_IN_SOURCE, "StandInCapture")
        registry = Registry(paths=[str(site)])
        assert registry.get(RegistryKind.CAPTURE, "playwright").__name__ == "StandInCapture"
        wizard, probe = a_welcome(tmp_path, registry)
        asyncio.run(wizard._welcome())
        output = probe.output.getvalue()
        assert "warn capture:" not in output
        assert "harness-scaffold[gui]" not in output
        assert SetupWizard.START_LINE in output
