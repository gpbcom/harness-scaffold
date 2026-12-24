from __future__ import annotations

from pathlib import Path

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.step.factory.factory import AdoptStepFactory
from tests.module.adoption.step.recording_step import RecordingStep


class TestAdoptStepFactoryOptions:
    def test_a_step_built_without_options_has_the_default_options(self, tmp_path: Path) -> None:
        factory = AdoptStepFactory(RecordingStep, AdoptState(root=tmp_path), TerminalConsole(), Registry())
        assert factory.options == AdoptOptions()
        assert factory.create().options == AdoptOptions()

    def test_a_step_built_with_options_carries_their_values(self, tmp_path: Path) -> None:
        options = AdoptOptions(assume_yes=True, dry_run=True)
        factory = AdoptStepFactory(RecordingStep, AdoptState(root=tmp_path), TerminalConsole(), Registry(), options)
        step = factory.create()
        assert step.options.assume_yes is True
        assert step.options.dry_run is True

    def test_a_step_built_by_itself_has_the_default_options(self, tmp_path: Path) -> None:
        step = RecordingStep(AdoptState(root=tmp_path), TerminalConsole(), Registry())
        assert step.options == AdoptOptions()
