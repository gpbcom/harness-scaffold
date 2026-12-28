from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.ticket.run.refusal.refusal import HandoffRefusal
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.ticket.phase.exception import SETicketPhaseNotDone
from hscaffold.module.ticket.run.integration.integration import TicketIntegration


class TestReadmeParity:
    def test_the_end_of_a_phase_draws_one_graph_per_readme_folder(
        self, end_phase: Callable[..., ExitCode], graph_files: Callable[[], List[str]], phase_project: Path
    ) -> None:
        """Proves the parity rows of ``TKT-29`` and ``.claude/scripts/docs/readmes.py``."""
        assert graph_files() == []

        assert end_phase() == ExitCode.SUCCESS

        assert {".graphify/graph.svg", "src/pkg/.graphify/graph.svg"} <= set(graph_files())
        assert not (phase_project / ".graphify").exists()

    def test_a_phase_with_a_ticket_left_draws_no_graph(
        self, end_phase: Callable[..., ExitCode], graph_files: Callable[[], List[str]]
    ) -> None:
        """Proves the parity row of ``TKT-29``."""
        with pytest.raises(SETicketPhaseNotDone):
            end_phase(done=False)

        assert graph_files() == []

    def test_a_code_graph_drawn_by_a_ticket_is_never_integrated(
        self, graph_hand_off: Tuple[Path, TicketIntegration]
    ) -> None:
        """Proves the parity row of ``TKT-29``."""
        root, integration = graph_hand_off

        refused = asyncio.run(integration.integrate(["K01"]))

        assert refused == [HandoffRefusal(task="K01", files=["src/.graphify/graph.svg"])]
        assert not (root / "src" / ".graphify").exists()

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks a check of the shape of each folder's README."
    )
    def test_a_readme_without_the_shape_of_the_root_one_is_reported(
        self, phase_project: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Proves the parity rows of ``TKT-29`` and ``.claude/scripts/docs/readmes.py``."""
        roots = ScopeRoots(project=phase_project, home=tmp_path / "home")

        asyncio.run(Doctor(roots, "1.0.0").doctor())

        assert "src/pkg/README.md" in capsys.readouterr().out

    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="The engine lacks the removal of the graphs of folders that have no README.",
    )
    def test_a_graph_that_no_readme_shows_is_removed_when_the_phase_ends(
        self, end_phase: Callable[..., ExitCode], graph_files: Callable[[], List[str]]
    ) -> None:
        """Proves the parity row of ``.claude/scripts/docs/readmes.py``."""
        end_phase()

        assert "src/old/.graphify/graph.svg" not in graph_files()
