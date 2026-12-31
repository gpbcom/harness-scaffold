from __future__ import annotations

# Standard library imports
import asyncio
import logging

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from tests.extension.adapter.pm.stub_pm_tool import StubPmToolAdapter


class TestProjectToolAdapterComment:
    def test_writing_a_comment_degrades_by_default(self) -> None:
        degradation = asyncio.run(StubPmToolAdapter().comment("42", "The areas of the ticket."))

        assert isinstance(degradation, Degradation)
        assert degradation.adapter == "stub"
        assert degradation.operation == "comment"
        assert degradation.reason
        assert degradation.instead

    def test_reading_the_comments_degrades_by_default(self) -> None:
        degradation = asyncio.run(StubPmToolAdapter().comments("42"))

        assert isinstance(degradation, Degradation)
        assert degradation.adapter == "stub"
        assert degradation.operation == "comments"
        assert degradation.reason
        assert degradation.instead

    def test_writing_a_comment_that_degrades_logs_one_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            asyncio.run(StubPmToolAdapter().comment("42", "The areas of the ticket."))

        assert [record.levelno for record in caplog.records].count(logging.WARNING) == 1

    def test_reading_comments_that_degrades_logs_one_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            asyncio.run(StubPmToolAdapter().comments("42"))

        assert [record.levelno for record in caplog.records].count(logging.WARNING) == 1

    @pytest.mark.parametrize("operation", ["comment", "comments"])
    def test_a_comment_operation_is_not_abstract(self, operation: str) -> None:
        assert callable(getattr(ProjectToolAdapter, operation))
        assert operation not in ProjectToolAdapter.__abstractmethods__

    @pytest.mark.parametrize("operation", ["comment", "comments"])
    def test_a_comment_operation_is_optional_in_the_contract(self, operation: str) -> None:
        assert callable(getattr(ProjectToolAdapter, operation))
        assert operation not in ProjectToolAdapter.OPERATIONS
        assert operation not in ProjectToolAdapter.CONTRACT.operations
