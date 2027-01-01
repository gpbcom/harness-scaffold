from __future__ import annotations

# Standard library imports
from typing import Callable, ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.label.label import IssueLabels
from hscaffold.module.board.issue.form.form import IssueFormRender


class TestGitHubForms:
    BUG: ClassVar[str] = ".github/ISSUE_TEMPLATE/bug-report.yml"
    FEATURE: ClassVar[str] = ".github/ISSUE_TEMPLATE/feature-request.yml"
    CONFIG: ClassVar[str] = ".github/ISSUE_TEMPLATE/config.yml"
    TYPES: ClassVar[Tuple[str, ...]] = ("markdown", "textarea", "input", "dropdown", "checkboxes")

    def _load(self, text: str) -> Dict[str, JsonValue]:
        loaded = yaml.safe_load(text)
        assert isinstance(loaded, dict)
        return loaded

    def _texts(self, config: HarnessConfig, render: Optional[IssueFormRender] = None) -> Dict[str, str]:
        files = (render or IssueFormRender()).render(config)
        return {file.path: file.text for file in files}

    def _assert_text(self, value: JsonValue) -> None:
        assert isinstance(value, str)
        assert value

    def _body(self, form: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        body = form["body"]
        assert isinstance(body, list)
        items: List[Dict[str, JsonValue]] = []
        for item in body:
            assert isinstance(item, dict)
            items.append(item)
        return items

    def _assert_form_schema(self, form: Dict[str, JsonValue]) -> None:
        self._assert_text(form["name"])
        self._assert_text(form["description"])
        for item in self._body(form):
            assert item["type"] in self.TYPES
            if item["type"] != "markdown":
                self._assert_text(item["id"])

    def test_the_two_forms_and_the_configuration_are_rendered(self, config_for: Callable[..., HarnessConfig]) -> None:
        files = IssueFormRender().render(config_for("github"))

        assert [file.path for file in files] == sorted([self.BUG, self.FEATURE, self.CONFIG])

    @pytest.mark.parametrize("path", [BUG, FEATURE])
    def test_each_form_passes_the_issue_form_schema(self, config_for: Callable[..., HarnessConfig], path: str) -> None:
        texts = self._texts(config_for("github"))

        self._assert_form_schema(self._load(texts[path]))

    def test_the_configuration_passes_its_schema(self, config_for: Callable[..., HarnessConfig]) -> None:
        texts = self._texts(config_for("github"))
        configuration = self._load(texts[self.CONFIG])

        assert isinstance(configuration["blank_issues_enabled"], bool)
        links = configuration["contact_links"]
        assert isinstance(links, list)
        assert links
        for link in links:
            assert isinstance(link, dict)
            for key in ("name", "url", "about"):
                self._assert_text(link[key])

    def test_the_bug_form_requires_the_description(self, config_for: Callable[..., HarnessConfig]) -> None:
        texts = self._texts(config_for("github"))
        areas = [
            item
            for item in self._body(self._load(texts[self.BUG]))
            if item["type"] == "textarea" and item["id"] == "what-happens"
        ]

        assert len(areas) == 1
        validations = areas[0]["validations"]
        assert isinstance(validations, dict)
        assert validations["required"] is True

    def test_the_bug_form_has_two_required_confirmations(self, config_for: Callable[..., HarnessConfig]) -> None:
        texts = self._texts(config_for("github"))
        boxes = [item for item in self._body(self._load(texts[self.BUG])) if item["type"] == "checkboxes"]

        assert len(boxes) == 1
        attributes = boxes[0]["attributes"]
        assert isinstance(attributes, dict)
        options = attributes["options"]
        assert isinstance(options, list)
        assert len(options) == 2
        labels = []
        for option in options:
            assert isinstance(option, dict)
            assert option["required"] is True
            labels.append(str(option["label"]).lower())
        assert any("not reported" in label for label in labels)
        assert any("no secret" in label and "personal data" in label for label in labels)

    def test_the_bug_form_warns_against_secrets_and_personal_data(
        self, config_for: Callable[..., HarnessConfig]
    ) -> None:
        texts = self._texts(config_for("github"))
        text = texts[self.BUG].lower()

        assert "secret" in text
        assert "personal data" in text
        assert "mask" in text
        assert "log" in text
        assert "screenshot" in text

    def test_the_configuration_refuses_blank_issues_and_links_the_security_policy(
        self, config_for: Callable[..., HarnessConfig]
    ) -> None:
        texts = self._texts(config_for("github"))
        configuration = self._load(texts[self.CONFIG])
        links = configuration["contact_links"]
        assert isinstance(links, list)
        urls = [str(link["url"]) for link in links if isinstance(link, dict)]

        assert configuration["blank_issues_enabled"] is False
        assert any(url.endswith("/security/policy") and "acme/demo" in url for url in urls)

    @pytest.mark.parametrize(("path", "kind"), [(BUG, CustomerIssueKind.BUG), (FEATURE, CustomerIssueKind.FEATURE)])
    def test_the_labels_of_a_form_are_those_of_its_kind(
        self, config_for: Callable[..., HarnessConfig], path: str, kind: CustomerIssueKind
    ) -> None:
        texts = self._texts(config_for("github"))

        assert self._load(texts[path])["labels"] == [IssueLabels().label_of(kind)]

    def test_every_text_ends_with_one_line_feed(self, config_for: Callable[..., HarnessConfig]) -> None:
        texts = self._texts(config_for("github"))

        for text in texts.values():
            assert text.endswith("\n")
            assert not text.endswith("\n\n")

    def test_the_origins_give_the_adapter_and_the_template_of_each_path(
        self, config_for: Callable[..., HarnessConfig]
    ) -> None:
        files = IssueFormRender().render(config_for("github"))

        assert {file.path: (file.tool, file.template) for file in files} == {
            self.BUG: ("github", "form/bug-report.yml"),
            self.FEATURE: ("github", "form/feature-request.yml"),
            self.CONFIG: ("github", "form/config.yml"),
        }

    def test_the_report_lists_the_three_paths_and_skips_nothing(self, config_for: Callable[..., HarnessConfig]) -> None:
        report = IssueFormRender().report(config_for("github"))

        assert report.host == "github"
        assert report.paths == sorted([self.BUG, self.FEATURE, self.CONFIG])
        assert report.skipped == []
        assert report.degradation is None
        assert report.off() is False

    def test_without_a_repository_the_configuration_is_skipped_with_a_reason(
        self, config_for: Callable[..., HarnessConfig]
    ) -> None:
        render = IssueFormRender()
        config = config_for("github", None)

        report = render.report(config)
        texts = self._texts(config, render)

        assert [entry.key for entry in report.skipped] == [self.CONFIG]
        assert report.skipped[0].value
        assert report.paths == sorted([self.BUG, self.FEATURE])
        assert sorted(texts) == [self.BUG, self.FEATURE]
