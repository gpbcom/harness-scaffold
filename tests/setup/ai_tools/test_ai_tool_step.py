from __future__ import annotations

# Standard library imports
import os
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapters.ai.ai_tool import AiToolAdapter
from hscaffold.models.config.ai_tools.ai_tool_config import AiToolConfig
from hscaffold.models.config.ai_tools.enums import AiToolId, AiToolScope
from hscaffold.models.registry.enums import RegistryKind
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.ai_tools.ai_tool_step import AiToolStep
from hscaffold.modules.setup.exceptions import SESetupNoAiToolError
from hscaffold.registry.entry_point import EntryPointScanner
from hscaffold.registry.registry import Registry
from hscaffold.terminal.consoles.console import TerminalConsole
from tests.lifecycle.tty import TtyProbe


class TestAiToolStep:
    @pytest.fixture(autouse=True)
    def bare_machine(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        """Run in an empty work folder, with a PATH that holds no AI coding tool."""
        work = tmp_path / "work"
        work.mkdir()
        (tmp_path / "bin").mkdir()
        monkeypatch.chdir(work)
        monkeypatch.setenv("PATH", str(tmp_path / "bin"))
        return work

    def build(self, answers: str) -> Tuple[AiToolStep, TtyProbe]:
        probe = TtyProbe(answers)
        return AiToolStep(TerminalConsole(probe=probe), Registry()), probe

    def number_of(self, adapters: List[AiToolAdapter], wanted: AiToolAdapter) -> int:
        return [adapter.ID for adapter in adapters].index(wanted.ID) + 1

    def scopes_of(self, adapter: AiToolAdapter) -> List[AiToolScope]:
        return [AiToolScope(spec.name) for spec in adapter.scopes()]

    def is_dual(self, adapter: AiToolAdapter) -> bool:
        return {AiToolScope.PROJECT, AiToolScope.GLOBAL} <= set(self.scopes_of(adapter))

    def install(self, tmp_path: Path, executable: str, version: str) -> None:
        path = tmp_path / "bin" / executable
        path.write_text(f"#!/bin/sh\necho {version}\n", encoding="utf-8")
        path.chmod(0o755)

    def test_the_step_is_the_fourth_of_five(self) -> None:
        assert (AiToolStep.NUMBER, AiToolStep.TITLE, AiToolStep.KEY) == (4, "AI coding tools", "ai-tools")

    def test_the_adapters_are_one_per_registered_name(self) -> None:
        step, _ = self.build("")
        names = Registry().names(RegistryKind.AI_TOOL)
        assert [adapter.ID for adapter in step.adapters()] == names
        assert len(names) == 5

    def test_every_adapter_is_listed_with_its_scopes_and_availability(self) -> None:
        step, probe = self.build("1\n\n")
        step.answer(WizardAnswers())
        output = probe.output.getvalue()
        for adapter in step.adapters():
            assert adapter.DISPLAY_NAME in output
        assert "project or global" in output
        assert "not found" in output

    def test_a_project_only_adapter_asks_no_scope_question(self) -> None:
        adapters = self.build("")[0].adapters()
        only_project = [adapter for adapter in adapters if not self.is_dual(adapter)]
        assert only_project
        for adapter in only_project:
            step, probe = self.build(f"{self.number_of(adapters, adapter)}\n")
            result = step.answer(WizardAnswers())
            assert result.ai_tools == [AiToolConfig(id=AiToolId(adapter.ID), scope=AiToolScope.PROJECT)]
            assert f"{adapter.DISPLAY_NAME} scope" not in probe.output.getvalue()

    def test_a_tool_with_both_scopes_asks_its_scope_and_keeps_the_answer(self) -> None:
        adapters = self.build("")[0].adapters()
        dual = [adapter for adapter in adapters if self.is_dual(adapter)]
        assert dual
        step, probe = self.build(f"{self.number_of(adapters, dual[0])}\nglobal\n")
        result = step.answer(WizardAnswers())
        assert result.ai_tools == [AiToolConfig(id=AiToolId(dual[0].ID), scope=AiToolScope.GLOBAL)]
        assert f"{dual[0].DISPLAY_NAME} scope" in probe.output.getvalue()

    def test_the_project_scope_is_the_default_of_the_scope_question(self) -> None:
        adapters = self.build("")[0].adapters()
        dual = next(adapter for adapter in adapters if self.is_dual(adapter))
        step, _ = self.build(f"{self.number_of(adapters, dual)}\n\n")
        result = step.answer(WizardAnswers())
        assert result.ai_tools[0].scope == AiToolScope.PROJECT

    def test_a_global_choice_shows_the_global_folder_and_what_stays_in_the_project(self) -> None:
        adapters = self.build("")[0].adapters()
        dual = next(adapter for adapter in adapters if self.is_dual(adapter))
        global_root = next(spec.root for spec in dual.scopes() if AiToolScope(spec.name) == AiToolScope.GLOBAL)
        step, probe = self.build(f"{self.number_of(adapters, dual)}\nglobal\n")
        step.answer(WizardAnswers())
        output = probe.output.getvalue()
        assert global_root in output
        assert AiToolStep.STAYS_IN_PROJECT in output

    def test_a_project_choice_does_not_say_what_stays_in_the_project(self) -> None:
        adapters = self.build("")[0].adapters()
        dual = next(adapter for adapter in adapters if self.is_dual(adapter))
        step, probe = self.build(f"{self.number_of(adapters, dual)}\nproject\n")
        step.answer(WizardAnswers())
        assert AiToolStep.STAYS_IN_PROJECT not in probe.output.getvalue()

    def test_the_tools_found_are_preselected_and_shown_with_their_version(self, tmp_path: Path) -> None:
        adapters = self.build("")[0].adapters()
        found = next(adapter for adapter in adapters if not self.is_dual(adapter))
        self.install(tmp_path, found.executable, "9.8.7")
        step, probe = self.build("\n")
        result = step.answer(WizardAnswers())
        assert [config.id for config in result.ai_tools] == [found.ID]
        assert "found: 9.8.7" in probe.output.getvalue()

    def test_the_tools_are_saved_in_the_order_they_are_listed(self) -> None:
        adapters = self.build("")[0].adapters()
        singles = [adapter for adapter in adapters if not self.is_dual(adapter)][:2]
        assert len(singles) == 2
        numbers = ",".join(str(self.number_of(adapters, adapter)) for adapter in reversed(singles))
        step, _ = self.build(f"{numbers}\n")
        result = step.answer(WizardAnswers())
        assert [config.id for config in result.ai_tools] == [adapter.ID for adapter in singles]

    def test_a_tool_that_lacks_something_gets_a_warning_for_each_lack(self) -> None:
        adapters = self.build("")[0].adapters()
        lacking = [adapter for adapter in adapters if adapter.lacks() and not self.is_dual(adapter)]
        assert lacking
        step, probe = self.build(f"{self.number_of(adapters, lacking[0])}\n")
        step.answer(WizardAnswers())
        output = probe.output.getvalue()
        for lack in lacking[0].lacks():
            assert lack.message in output

    def test_no_tool_is_accepted_after_a_confirmation(self) -> None:
        step, probe = self.build("\ny\n")
        result = step.answer(WizardAnswers())
        assert result.ai_tools == []
        assert "none" in probe.output.getvalue()

    def test_refusing_the_confirmation_asks_the_tools_again(self) -> None:
        step, _ = self.build("\nn\n1\n\n")
        result = step.answer(WizardAnswers())
        assert len(result.ai_tools) == 1

    def test_the_step_ends_with_its_summary_line(self) -> None:
        step, probe = self.build("\ny\n")
        step.answer(WizardAnswers())
        assert "Step 4 of 5 AI coding tools: none" in probe.output.getvalue()

    def test_a_registry_with_no_adapter_is_refused(self, tmp_path: Path) -> None:
        registry = Registry(scanner=EntryPointScanner(paths=[str(tmp_path)]))
        step = AiToolStep(TerminalConsole(probe=TtyProbe("")), registry)
        assert step.adapters() == []
        with pytest.raises(SESetupNoAiToolError):
            step.answer(WizardAnswers())

    def test_a_tool_kept_from_the_interview_is_not_asked(self) -> None:
        kept = [AiToolConfig(id=AiToolId.CLAUDE_CODE, scope=AiToolScope.PROJECT)]
        step, probe = self.build("y\n")
        result = step.answer(WizardAnswers(ai_tools=kept, from_interview=["ai-tools"]))
        output = probe.output.getvalue()
        assert result.ai_tools == kept
        assert AiToolStep.FROM_INTERVIEW in output
        assert "numbers separated by commas" not in output

    def test_no_file_is_written(self, bare_machine: Path) -> None:
        step, _ = self.build("1\n\n")
        step.answer(WizardAnswers())
        assert os.listdir(bare_machine) == []
