from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.module.ticket.phase.drawing.drawing import PhaseGraphDrawing
from hscaffold.module.ticket.phase.drawing.factory.factory import PhaseGraphDrawingFactory


class TestPhaseGraphDrawingFactory:
    def test_create_gives_a_phase_graph_drawing_with_the_given_arguments(self, tmp_path: Path) -> None:
        drawing = PhaseGraphDrawingFactory(tmp_path, "P5", "develop", ("draw", "{folder}")).create()
        assert isinstance(drawing, PhaseGraphDrawing)
        assert drawing.root == tmp_path
        assert drawing.phase == "P5"
        assert drawing.development_branch == "develop"
        assert drawing.command == ("draw", "{folder}")

    def test_create_uses_the_default_command_when_none_is_given(self, tmp_path: Path) -> None:
        drawing = PhaseGraphDrawingFactory(tmp_path, "P5", "develop").create()
        assert drawing.command == PhaseGraphDrawing.DRAW_COMMAND

    def test_create_gives_a_new_drawing_each_time(self, tmp_path: Path) -> None:
        factory = PhaseGraphDrawingFactory(tmp_path, "P5", "develop")
        assert factory.create() is not factory.create()
