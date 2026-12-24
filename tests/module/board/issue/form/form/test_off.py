from __future__ import annotations

# Standard library imports
from typing import Callable

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.board.issue.form.form import IssueFormRender


class TestFormsOff:
    def test_plain_git_renders_nothing(self, config_for: Callable[..., HarnessConfig]) -> None:
        files = IssueFormRender().render(config_for("plain", None))

        assert files == []

    def test_plain_git_reports_off(self, config_for: Callable[..., HarnessConfig]) -> None:
        report = IssueFormRender().report(config_for("plain", None))

        assert report.host == "plain"
        assert report.paths == []
        assert report.degradation is not None
        assert report.off() is True

    def test_bitbucket_renders_nothing(self, config_for: Callable[..., HarnessConfig]) -> None:
        files = IssueFormRender().render(config_for("bitbucket"))

        assert files == []

    def test_bitbucket_reports_a_degradation_that_is_not_off(self, config_for: Callable[..., HarnessConfig]) -> None:
        report = IssueFormRender().report(config_for("bitbucket"))

        assert report.paths == []
        assert report.degradation is not None
        assert report.degradation.reason
        assert report.off() is False
