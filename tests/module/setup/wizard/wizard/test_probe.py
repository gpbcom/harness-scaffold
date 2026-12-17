from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.setup.wizard.step.ai.tool import AiToolStep
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.wizard.wizard.conftest import WizardBuilder


class TestWizardProbe:
    def test_nothing_is_probed_before_init(self, build: WizardBuilder) -> None:
        wizard, _, _ = build()
        assert wizard.availability == {}

    def test_every_ai_tool_of_the_registry_is_probed(self, build: WizardBuilder) -> None:
        wizard, _, _ = build()
        asyncio.run(wizard.init())
        assert sorted(wizard.availability) == sorted(Registry().names(RegistryKind.AI_TOOL))
        assert all(isinstance(found, ToolAvailability) for found in wizard.availability.values())

    def test_the_ai_tools_step_shows_what_the_probe_found(
        self, build: WizardBuilder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        adapter = AiToolStep(TerminalConsole(probe=TtyProbe("")), Registry()).adapters()[0]
        tools = tmp_path / "tools"
        tools.mkdir()
        if sys.platform == "win32":
            (tools / f"{adapter.executable}.cmd").write_text("@echo 9.9.9\r\n", encoding="utf-8")
        else:
            fake = tools / adapter.executable
            fake.write_text("#!/bin/sh\necho 9.9.9\n", encoding="utf-8")
            fake.chmod(0o755)
        monkeypatch.setenv("PATH", f"{tools}{os.pathsep}{os.environ.get('PATH', '')}")
        wizard, probe, _ = build()
        asyncio.run(wizard.init())
        assert wizard.availability[adapter.ID].installed is True
        assert f"{adapter.DISPLAY_NAME}: " in probe.output.getvalue()
        assert "found: 9.9.9" in probe.output.getvalue()
