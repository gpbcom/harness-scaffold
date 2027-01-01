from __future__ import annotations

# Standard library imports
import io

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.model.module.lifecycle.override.figure.figure import ProposalFigures
from hscaffold.model.module.lifecycle.override.proposal.proposal import OverrideProposal
from hscaffold.model.module.lifecycle.override.side.side import FigureSide
from hscaffold.module.lifecycle.override.view.view import OverrideView

TARGET = "overrides/agents/reviewer.md"
SOURCE = "agents/reviewer.md"
HASH = "sha256:" + "0123abcd" * 8
BRANCH = "feature/override-reviewer-0123abcd"
ISSUES = "https://example.invalid/issues/new"
TEXT = "Read /home/ada/notes.md and https://ada:s3cret-token@example.invalid/api first.\n"
DIFFERENCE = f"--- /dev/null\n+++ b/{TARGET}\n+{TEXT}"


def measured_figures() -> ProposalFigures:
    return ProposalFigures(
        shaped=FigureSide(tickets=["TKT-A", "TKT-B"], time_s=3600, tokens=9000, cost=7.5),
        others=FigureSide(tickets=["TKT-C", "TKT-D", "TKT-E"], time_s=500, tokens=700, cost=1.5),
    )


def project_proposal() -> OverrideProposal:
    return OverrideProposal(
        level=OverrideLevel.PROJECT,
        source=SOURCE,
        target=TARGET,
        hash=HASH,
        text=TEXT,
        repository="demo",
        base="develop",
        branch=BRANCH,
        difference=DIFFERENCE,
        figures=measured_figures(),
    )


def engine_proposal() -> OverrideProposal:
    return OverrideProposal(
        level=OverrideLevel.ENGINE,
        source=SOURCE,
        target=SOURCE,
        hash=HASH,
        text="Review the tests first.\n",
        repository="harness-scaffold",
        issue_url=ISSUES,
    )


class TestOverrideView:
    def test_the_preview_names_the_repository_and_the_branches(self) -> None:
        shown = "\n".join(OverrideView().lines(project_proposal()))

        assert OverrideView.TITLE in shown
        assert "demo" in shown
        assert "develop" in shown
        assert BRANCH in shown

    def test_the_preview_holds_the_file_and_its_difference(self) -> None:
        lines = OverrideView().lines(project_proposal())

        assert any(("+ added" in line or "~ changed" in line) and TARGET in line for line in lines)
        shown = "\n".join(lines)
        for line in DIFFERENCE.splitlines():
            assert line in shown

    def test_the_preview_holds_the_figures(self) -> None:
        view = OverrideView()

        shown = "\n".join(view.lines(project_proposal()))

        for line in view.figure_lines(measured_figures()):
            assert line in shown

    def test_an_engine_proposal_shows_the_issue_address(self) -> None:
        shown = "\n".join(OverrideView().lines(engine_proposal()))

        assert ISSUES in shown
        assert "harness-scaffold" in shown

    def test_no_shaped_ticket_is_shown_as_not_measured(self) -> None:
        figures = ProposalFigures(others=FigureSide(tickets=["TKT-C"], time_s=500))

        shown = "\n".join(OverrideView().figure_lines(figures))

        assert ProposalFigures.NOT_MEASURED in shown
        assert "500" not in shown

    def test_both_sides_are_shown_with_their_tickets_and_figures(self) -> None:
        shaped, others = OverrideView().figure_lines(measured_figures())

        for expected in ("2", "TKT-A", "TKT-B", "3600", "9000", "7.5"):
            assert expected in shaped
        for expected in ("3", "TKT-C", "TKT-D", "TKT-E", "500", "700", "1.5"):
            assert expected in others

    def test_an_unknown_figure_is_shown_as_not_known(self) -> None:
        shaped, others = OverrideView().figure_lines(measured_figures())

        assert shaped.count(OverrideView.NOT_KNOWN) == 2
        assert others.count(OverrideView.NOT_KNOWN) == 2

    def test_the_description_holds_the_paths_the_hash_and_the_figures(self) -> None:
        view = OverrideView()

        description = view.description(project_proposal())

        for expected in (SOURCE, TARGET, HASH, *view.figure_lines(measured_figures())):
            assert expected in description

    def test_the_description_holds_no_content_no_absolute_path_and_no_credential(self) -> None:
        description = OverrideView().description(project_proposal())

        assert "/home/" not in description
        assert "s3cret-token" not in description
        assert "Read " not in description

    def test_show_prints_the_preview_through_the_console(self) -> None:
        output = io.StringIO()
        probe = ModeProbe(environment={"COLUMNS": "200"}, stdout=output, plain=True)

        OverrideView(TerminalConsole(probe=probe)).show(project_proposal())

        shown = output.getvalue()
        assert OverrideView.TITLE in shown
        assert TARGET in shown
        assert BRANCH in shown
