from __future__ import annotations

import io
from pathlib import Path
from typing import List, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.setup.summary.enums import SummaryGroupKind
from hscaffold.model.module.setup.summary.summary import SetupSummary
from hscaffold.module.setup.init.replay.exception import SESetupReplayClashError
from hscaffold.module.setup.init.summary.confirmation.confirmation import SummaryConfirmation
from hscaffold.module.setup.init.summary.unattended.summary import UnattendedSummary
from tests.module.setup.helpers import tree
from tests.module.setup.init.summary.unattended.clashing_summary import ClashingSummary


class TestUnattendedSummary:
    def _config(self, python: JsonValue = "python") -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": [python],
                "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "modules": {"qa": False},
            }
        )

    def _console(self) -> Tuple[TerminalConsole, io.StringIO, io.StringIO]:
        output = io.StringIO()
        stdin = io.StringIO("")
        probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=output, stdin=stdin)
        return TerminalConsole(probe=probe), output, stdin

    def test_the_summary_is_returned_with_its_files(self, tmp_path: Path) -> None:
        console, _, _ = self._console()
        summary = UnattendedSummary(console).display_summary(self._config(), tmp_path)
        assert isinstance(summary, SetupSummary)
        assert summary.file_count > 0

    def test_the_summary_is_printed_in_plain_text(self, tmp_path: Path) -> None:
        console, output, _ = self._console()
        UnattendedSummary(console).display_summary(self._config(), tmp_path)
        text = output.getvalue()
        assert "Summary" in text
        assert "acme-api" in text
        assert "Will write" in text
        assert "python  " in text
        assert "claude-code  " in text
        assert "\x1b" not in text

    def test_no_question_is_printed_and_nothing_is_read(self, tmp_path: Path) -> None:
        console, output, stdin = self._console()
        UnattendedSummary(console).display_summary(self._config(), tmp_path)
        assert SummaryConfirmation.QUESTION not in output.getvalue()
        assert "Write these files?" not in output.getvalue()
        assert "?" not in output.getvalue()
        assert stdin.tell() == 0

    def test_nothing_is_written(self, tmp_path: Path) -> None:
        console, _, _ = self._console()
        UnattendedSummary(console).display_summary(self._config(), tmp_path)
        assert tree(tmp_path) == {}
        assert list(tmp_path.iterdir()) == []

    def test_groups_list_the_pack_first_then_the_ai_tools(self) -> None:
        console, _, _ = self._console()
        groups = UnattendedSummary(console).groups(self._config())
        assert [(group.kind, group.source) for group in groups] == [
            (SummaryGroupKind.SKELETON, "python"),
            (SummaryGroupKind.AI_TOOL, "claude-code"),
        ]

    def test_a_chosen_toolchain_gives_the_paths_of_its_skeleton(self) -> None:
        console, _, _ = self._console()
        config = self._config({"id": "python", "toolchain": "poetry"})
        groups = UnattendedSummary(console).groups(config)
        expected: List[str] = [file.target_path for file in PythonPack().toolchain_skeleton(config, ["."], "poetry")]
        assert groups[0].source == "python"
        assert groups[0].paths == expected

    def test_a_clash_is_refused_with_its_files_and_sources(self, tmp_path: Path) -> None:
        console, _, _ = self._console()
        with pytest.raises(SESetupReplayClashError) as raised:
            ClashingSummary(console).display_summary(self._config(), tmp_path)
        for part in ("README.md", "python", "typescript"):
            assert part in raised.value.cause
        assert raised.value.exit_code == ExitCode.USAGE
        assert tree(tmp_path) == {}
