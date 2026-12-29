from __future__ import annotations

# Standard library imports
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.model.module.mcp.progress.progress import TicketProgress
from hscaffold.module.mcp.exception import SEMcpTicketUnknown, SEMcpToolArgumentMissing
from hscaffold.module.mcp.tool.progress.progress import ProgressReportTool


class TestProgressReportTool:
    def test_it_is_the_progress_report_operation_over_the_tickets_folder(self) -> None:
        assert ProgressReportTool.OPERATION is McpOperation.PROGRESS_REPORT
        assert ProgressReportTool.OUTPUT_MODEL is TicketProgress
        assert ProgressReportTool.TICKETS_FOLDER == "docs/tickets"

    def test_the_answer_holds_what_the_progress_file_holds(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        report = run_read_only(ProgressReportTool(roots.project).answer(McpToolArguments(ticket="T1.01")))

        assert report == TicketProgress.model_validate(
            {
                "ticket": "T1.01",
                "assumptions": ["The loader reads YAML.", "No network is needed."],
                "events": ["Wave 1 started."],
                "follow-ups": ["Document the loader."],
            }
        )

    def test_a_ticket_folder_without_a_progress_file_gives_empty_lists_and_creates_nothing(
        self, roots: ScopeRoots, run_read_only: Callable
    ) -> None:
        (roots.project / "docs" / "tickets" / "T1.02").mkdir()

        report = run_read_only(ProgressReportTool(roots.project).answer(McpToolArguments(ticket="T1.02")))

        assert report == TicketProgress(ticket="T1.02")

    def test_a_ticket_without_a_folder_is_unknown(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        with pytest.raises(SEMcpTicketUnknown):
            run_read_only(ProgressReportTool(roots.project).answer(McpToolArguments(ticket="T9.99")))

    def test_a_missing_ticket_argument_is_refused(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        with pytest.raises(SEMcpToolArgumentMissing):
            run_read_only(ProgressReportTool(roots.project).answer(McpToolArguments()))
