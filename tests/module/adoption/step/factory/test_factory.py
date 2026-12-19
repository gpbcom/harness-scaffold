from __future__ import annotations

from pathlib import Path

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.module.adoption.step.factory.factory import AdoptStepFactory
from tests.module.adoption.step.recording_step import RecordingStep


class TestAdoptStepFactory:
    def test_create_gives_a_new_step_of_the_class_given_on_the_same_inputs(self, tmp_path: Path) -> None:
        state = AdoptState(root=tmp_path)
        console = TerminalConsole()
        registry = Registry()
        factory = AdoptStepFactory(RecordingStep, state, console, registry)
        first = factory.create()
        second = factory.create()
        assert isinstance(first, RecordingStep)
        assert first is not second
        assert first.state is state
        assert first.console is console
        assert first.registry is registry
