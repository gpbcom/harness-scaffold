from __future__ import annotations

# Standard library imports
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.label.label import IssueLabels
from hscaffold.module.board.issue.form.form import IssueFormRender


class TestGitLabForms:
    def test_the_two_markdown_templates_are_rendered(self, config_for: Callable[..., HarnessConfig]) -> None:
        texts, _ = IssueFormRender().render(config_for("gitlab"))

        assert sorted(texts) == [".gitlab/issue_templates/bug.md", ".gitlab/issue_templates/feature.md"]

    @pytest.mark.parametrize("name", ["bug", "feature"])
    def test_each_template_warns_against_secrets_and_personal_data(
        self, config_for: Callable[..., HarnessConfig], name: str
    ) -> None:
        texts, _ = IssueFormRender().render(config_for("gitlab"))
        text = texts[f".gitlab/issue_templates/{name}.md"].lower()

        assert "secret" in text
        assert "customer data" in text or "personal data" in text

    @pytest.mark.parametrize(("name", "kind"), [("bug", CustomerIssueKind.BUG), ("feature", CustomerIssueKind.FEATURE)])
    def test_each_template_carries_the_label_of_its_kind(
        self, config_for: Callable[..., HarnessConfig], name: str, kind: CustomerIssueKind
    ) -> None:
        texts, _ = IssueFormRender().render(config_for("gitlab"))

        assert IssueLabels().label_of(kind) in texts[f".gitlab/issue_templates/{name}.md"]

    def test_the_origins_name_the_gitlab_adapter(self, config_for: Callable[..., HarnessConfig]) -> None:
        texts, origins = IssueFormRender().render(config_for("gitlab"))

        assert sorted(origins) == sorted(texts)
        for origin in origins.values():
            assert origin[0] == "gitlab"
        assert origins[".gitlab/issue_templates/bug.md"][1].endswith("bug.md")

    def test_the_report_names_the_degradation_and_is_not_off(self, config_for: Callable[..., HarnessConfig]) -> None:
        report = IssueFormRender().report(config_for("gitlab"))

        assert report.host == "gitlab"
        assert report.paths == [".gitlab/issue_templates/bug.md", ".gitlab/issue_templates/feature.md"]
        assert report.off() is False
