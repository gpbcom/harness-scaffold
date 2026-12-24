from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.inference.config.config import InferenceConfig
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.scan.tool.tool import ToolFinding
from hscaffold.module.adoption.inference.tool.tool import InferenceToolChoice


class TestInferenceToolChoice:
    UNKNOWN = "no-such-tool"

    @pytest.fixture
    def path_folder(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        folder = tmp_path / "bin"
        folder.mkdir()
        monkeypatch.setenv("PATH", str(folder))
        return folder

    def a_scan(self, root: Path, tools: List[str]) -> ScanResult:
        return ScanResult(
            root=root,
            ai_tools=[ToolFinding(id=tool, name=tool, files=[FileFinding(path="AGENTS.md")]) for tool in tools],
        )

    def an_executable(self, folder: Path) -> None:
        executable = folder / ClaudeCodeAdapter.EXECUTABLE
        executable.write_text("#!/bin/sh\necho 1.0.0\n", encoding="utf-8")
        executable.chmod(0o755)

    def choose(
        self, choice: InferenceToolChoice, config: InferenceConfig, scan: Optional[ScanResult]
    ) -> Optional[AiToolAdapter]:
        return asyncio.run(choice.choose(config, scan))

    def test_no_reason_is_held_before_a_choice(self) -> None:
        assert InferenceToolChoice(Registry()).reason is None

    def test_an_unregistered_configured_tool_gives_a_reason_that_names_it(
        self, tmp_path: Path, path_folder: Path
    ) -> None:
        choice = InferenceToolChoice(Registry())
        config = InferenceConfig(ai_tool=self.UNKNOWN)
        assert self.choose(choice, config, self.a_scan(tmp_path, [])) is None
        assert self.UNKNOWN in str(choice.reason)

    def test_a_scan_with_no_ai_tool_gives_a_reason(self, tmp_path: Path, path_folder: Path) -> None:
        choice = InferenceToolChoice(Registry())
        assert self.choose(choice, InferenceConfig(), self.a_scan(tmp_path, [])) is None
        assert choice.reason

    def test_no_scan_and_no_configured_tool_gives_a_reason(self, path_folder: Path) -> None:
        choice = InferenceToolChoice(Registry())
        assert self.choose(choice, InferenceConfig(), None) is None
        assert choice.reason

    @pytest.mark.parametrize("configured", [None, "claude-code"])
    def test_a_tool_without_its_executable_gives_a_reason_that_names_it(
        self, tmp_path: Path, path_folder: Path, configured: Optional[str]
    ) -> None:
        choice = InferenceToolChoice(Registry())
        config = InferenceConfig(ai_tool=configured)
        assert self.choose(choice, config, self.a_scan(tmp_path, ["claude-code"])) is None
        assert "claude" in str(choice.reason).lower()

    def test_the_first_registered_tool_of_the_scan_that_is_available_is_chosen(
        self, tmp_path: Path, path_folder: Path
    ) -> None:
        self.an_executable(path_folder)
        choice = InferenceToolChoice(Registry())
        adapter = self.choose(choice, InferenceConfig(), self.a_scan(tmp_path, [self.UNKNOWN, "claude-code"]))
        assert isinstance(adapter, ClaudeCodeAdapter)

    def test_the_configured_tool_is_chosen_without_a_scan(self, path_folder: Path) -> None:
        self.an_executable(path_folder)
        choice = InferenceToolChoice(Registry())
        adapter = self.choose(choice, InferenceConfig(ai_tool="claude-code"), None)
        assert isinstance(adapter, ClaudeCodeAdapter)
