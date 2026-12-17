from __future__ import annotations

import asyncio

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.setup.exception import (
    SESetupFolderAlreadySetUpError,
    SESetupFolderHoldsProjectError,
    SESetupGitMissingError,
    SESetupNoTerminalError,
)
from hscaffold.module.setup.wizard.wizard import SetupWizard
from tests.module.setup.wizard.wizard.conftest import CancellingConsole, WizardBuilder


class TestWizardRefusals:
    def test_a_folder_holding_a_project_is_refused_naming_it_before_any_read(self, build: WizardBuilder) -> None:
        wizard, probe, folder = build(answers=["unread"])
        (folder / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
        with pytest.raises(SESetupFolderHoldsProjectError) as error:
            asyncio.run(wizard.init())
        assert str(folder) in error.value.cause
        assert probe.in_stream().tell() == 0
        assert "Project name" not in probe.output.getvalue()

    def test_a_folder_holding_the_manifest_is_refused_as_already_set_up(self, build: WizardBuilder) -> None:
        wizard, probe, folder = build(answers=["unread"])
        manifest = folder / ".hscaffold" / "manifest.json"
        manifest.parent.mkdir()
        manifest.write_text("{}\n", encoding="utf-8")
        with pytest.raises(SESetupFolderAlreadySetUpError):
            asyncio.run(wizard.init())
        assert probe.in_stream().tell() == 0

    def test_without_a_terminal_it_exits_2_and_asks_and_writes_nothing(self, build: WizardBuilder) -> None:
        wizard, probe, folder = build(answers=["unread"], interactive=False)
        with pytest.raises(SESetupNoTerminalError) as error:
            asyncio.run(wizard.init())
        assert error.value.exit_code == ExitCode.USAGE
        assert probe.in_stream().tell() == 0
        assert probe.output.getvalue() == ""
        assert list(folder.iterdir()) == []

    def test_without_git_on_the_path_the_wizard_stops_before_any_question(self, build: WizardBuilder) -> None:
        wizard, probe, _ = build(answers=["unread"], environment={"PATH": ""})
        with pytest.raises(SESetupGitMissingError):
            asyncio.run(wizard.init())
        assert probe.in_stream().tell() == 0
        assert "Project name" not in probe.output.getvalue()

    def test_ctrl_c_returns_the_cancelled_code_and_says_nothing_was_written(self, build: WizardBuilder) -> None:
        wizard, probe, folder = build(console_type=CancellingConsole)
        assert asyncio.run(wizard.init()) == ExitCode.CANCELLED
        assert ExitCode.CANCELLED == 130
        assert SetupWizard.CANCELLED_LINE == "Setup cancelled. Nothing was written."
        assert SetupWizard.CANCELLED_LINE in probe.output.getvalue()
        assert list(folder.iterdir()) == []
