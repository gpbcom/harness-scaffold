from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.label.label import IssueLabels


class TestIssueTemplates:
    FORMS = {CustomerIssueKind.BUG: "bug-report.yml", CustomerIssueKind.FEATURE: "feature-request.yml"}
    NOTES = {CustomerIssueKind.BUG: "bug.md", CustomerIssueKind.FEATURE: "feature.md"}

    def labels(self) -> IssueLabels:
        return IssueLabels.model_validate(AppConfigFile().section("board-issue"))

    def github(self) -> Path:
        return AppConfigFile().templates("adapter", "git", "github", "form")

    def gitlab(self) -> Path:
        return AppConfigFile().templates("adapter", "git", "gitlab", "issue")

    def form(self, name: str) -> dict:
        return yaml.safe_load((self.github() / name).read_text(encoding="utf-8"))

    def test_the_catalogue_holds_the_proposed_defaults(self) -> None:
        labels = self.labels()
        assert labels.approval_label == "needs-maintainer-approval"
        assert labels.label_of(CustomerIssueKind.BUG) == "USER-REPORTED-BUG"
        assert labels.label_of(CustomerIssueKind.FEATURE) == "USER-FEATURE-REQUEST"

    @pytest.mark.parametrize("name", ["bug-report.yml", "feature-request.yml", "config.yml"])
    def test_each_github_template_exists(self, name: str) -> None:
        assert (self.github() / name).is_file()

    @pytest.mark.parametrize("kind", list(CustomerIssueKind))
    def test_a_github_form_carries_the_kind_label_of_the_catalogue(self, kind: CustomerIssueKind) -> None:
        assert self.form(self.FORMS[kind])["labels"] == [self.labels().label_of(kind)]

    @pytest.mark.parametrize("kind", list(CustomerIssueKind))
    def test_a_github_form_opens_with_the_privacy_warning(self, kind: CustomerIssueKind) -> None:
        blocks: List[dict] = self.form(self.FORMS[kind])["body"]
        assert blocks[0]["type"] == "markdown"
        text = blocks[0]["attributes"]["value"].lower()
        assert "secret" in text
        assert "personal data" in text
        assert "mask" in text
        assert "logs" in text
        assert "screenshots" in text

    def test_the_chooser_refuses_blank_issues_and_links_the_security_policy(self) -> None:
        config = yaml.safe_load((self.github() / "config.yml").read_text(encoding="utf-8"))
        assert config["blank_issues_enabled"] is False
        urls = [link["url"] for link in config["contact_links"]]
        assert any("{{ site }}" in url and "{{ repository }}" in url for url in urls)

    @pytest.mark.parametrize("kind", list(CustomerIssueKind))
    def test_a_gitlab_template_warns_and_carries_the_kind_label(self, kind: CustomerIssueKind) -> None:
        text = (self.gitlab() / self.NOTES[kind]).read_text(encoding="utf-8")
        lowered = text.lower()
        assert "secret" in lowered
        assert "personal data" in lowered
        assert f'/label ~"{self.labels().label_of(kind)}"' in text
