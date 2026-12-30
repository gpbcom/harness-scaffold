from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.module.spec.template.enums import SpecTemplateKind
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.exception import SESpecTemplateSetUnreadable
from hscaffold.module.spec.page.template.template import SpecPageTemplate


class TestTemplateSet:
    DIAGRAMS: ClassVar[List[str]] = ["## Flowchart", "## Sequence diagram"]
    SHIPPED: ClassVar[List[Tuple[str, SpecTemplateKind, str, str, List[str]]]] = [
        ("readme", SpecTemplateKind.README, "readmes/root.md", "README.md", []),
        ("readme-vision", SpecTemplateKind.README, "readmes/vision.md", "00-vision/README.md", []),
        ("readme-users", SpecTemplateKind.README, "readmes/users.md", "01-users/README.md", []),
        ("readme-functional", SpecTemplateKind.README, "readmes/functional.md", "02-functional/README.md", []),
        ("readme-technical", SpecTemplateKind.README, "readmes/technical.md", "03-technical/README.md", []),
        ("readme-decisions", SpecTemplateKind.README, "readmes/decisions.md", "06-decisions/README.md", []),
        ("readme-questions", SpecTemplateKind.README, "readmes/questions.md", "07-questions/README.md", []),
        ("readme-templates", SpecTemplateKind.README, "readmes/templates.md", "_templates/README.md", []),
        ("use-case", SpecTemplateKind.PAGE, "pages/use-case.md", "_templates/use-case.md", DIAGRAMS),
        ("entity", SpecTemplateKind.PAGE, "pages/entity.md", "_templates/entity.md", []),
        ("business-rule", SpecTemplateKind.PAGE, "pages/business-rule.md", "_templates/business-rule.md", []),
        ("flow", SpecTemplateKind.PAGE, "pages/flow.md", "_templates/flow.md", DIAGRAMS),
        ("screen", SpecTemplateKind.PAGE, "pages/screen.md", "_templates/screen.md", []),
        ("persona", SpecTemplateKind.PAGE, "pages/persona.md", "_templates/persona.md", []),
        ("requirement", SpecTemplateKind.PAGE, "pages/requirement.md", "_templates/requirement.md", []),
        ("interface", SpecTemplateKind.PAGE, "pages/interface.md", "_templates/interface.md", []),
        ("decision", SpecTemplateKind.PAGE, "pages/decision.md", "_templates/decision.md", []),
        ("question", SpecTemplateKind.PAGE, "pages/question.md", "_templates/question.md", []),
        ("releases", SpecTemplateKind.PAGE, "pages/releases.md", "_templates/releases.md", []),
    ]

    @staticmethod
    def config() -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    @staticmethod
    def entry(template_id: str = "page", file: str = "page.md", target: str = "_templates/page.md") -> str:
        return (
            f"  - id: {template_id}\n"
            '    version: "1"\n'
            "    kind: page\n"
            f"    file: {file}\n"
            f"    target: {target}\n"
            '    required-sections: ["## Goal"]\n'
        )

    @staticmethod
    def written(folder: Path, text: str, files: Tuple[str, ...] = ("page.md", "other.md")) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "templates.yaml").write_text(text, encoding="utf-8")
        for name in files:
            (folder / name).write_text("## Goal\n", encoding="utf-8")
        return folder

    def test_the_shipped_set_lists_the_nineteen_entries_in_order(self) -> None:
        entries = SpecPageTemplate().entries()

        actual = [(e.id, e.kind, e.file, e.target, list(e.required_sections), e.version) for e in entries]
        expected = [(i, k, f, t, s, "1") for i, k, f, t, s in self.SHIPPED]
        assert actual == expected

    def test_every_shipped_file_exists(self) -> None:
        template_set = SpecPageTemplate()

        for entry in template_set.entries():
            assert (template_set.folder / entry.file).is_file()

    def test_every_shipped_template_renders(self) -> None:
        template_set = SpecPageTemplate()
        renderer = TemplateRenderer(template_set.templates())

        for entry in template_set.entries():
            rendered = renderer.render(entry.id, self.config())
            assert rendered.text.strip()
            assert rendered.template_id == entry.id

    def test_the_root_readme_holds_the_project_name(self) -> None:
        renderer = TemplateRenderer(SpecPageTemplate().templates())

        assert "demo" in renderer.render("readme", self.config()).text

    @pytest.mark.parametrize("template_id", ["use-case", "flow"])
    def test_the_diagram_page_templates_hold_both_diagram_sections(self, template_id: str) -> None:
        text = TemplateRenderer(SpecPageTemplate().templates()).render(template_id, self.config()).text
        words = [DocumentHeading().words(line) for line in DocumentIcons().fill(text).splitlines()]

        for section in self.DIAGRAMS:
            assert section in words

    def test_every_page_template_holds_a_section(self) -> None:
        template_set = SpecPageTemplate()
        renderer = TemplateRenderer(template_set.templates())

        for entry in template_set.entries():
            if entry.kind == SpecTemplateKind.PAGE:
                text = renderer.render(entry.id, self.config()).text
                assert any(line.startswith("## ") for line in text.splitlines())

    def test_templates_are_template_objects_with_the_path_of_folder_and_file(self) -> None:
        template_set = SpecPageTemplate()

        templates = template_set.templates()

        assert all(isinstance(t, Template) for t in templates)
        assert [t.id for t in templates] == [row[0] for row in self.SHIPPED]
        assert [t.path for t in templates] == [template_set.folder / row[2] for row in self.SHIPPED]
        assert {t.version for t in templates} == {"1"}

    def test_a_set_written_to_a_folder_is_read(self, tmp_path: Path) -> None:
        folder = self.written(tmp_path, "templates:\n" + self.entry() + self.entry("b", "other.md", "_templates/b.md"))

        template_set = SpecPageTemplate(folder)

        assert template_set.folder == folder
        assert [e.id for e in template_set.entries()] == ["page", "b"]
        assert [t.path for t in template_set.templates()] == [folder / "page.md", folder / "other.md"]

    def test_no_templates_yaml_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecTemplateSetUnreadable):
            SpecPageTemplate(tmp_path).entries()

    def test_a_file_that_is_not_utf8_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "templates.yaml").write_bytes(b"templates: \xff\xfe\x00\xc3\x28\n")

        with pytest.raises(SESpecTemplateSetUnreadable):
            SpecPageTemplate(tmp_path).entries()

    def test_text_that_is_not_yaml_is_refused(self, tmp_path: Path) -> None:
        folder = self.written(tmp_path, "templates: [unclosed\n  - : :\n")

        with pytest.raises(SESpecTemplateSetUnreadable):
            SpecPageTemplate(folder).entries()

    @pytest.mark.parametrize("text", ["- a\n- b\n", "just text\n", "other: []\n", "templates: nope\n", "templates:\n"])
    def test_a_top_level_without_a_templates_list_is_refused(self, tmp_path: Path, text: str) -> None:
        folder = self.written(tmp_path, text)

        with pytest.raises(SESpecTemplateSetUnreadable):
            SpecPageTemplate(folder).entries()

    def test_an_entry_the_model_refuses_is_refused(self, tmp_path: Path) -> None:
        folder = self.written(tmp_path, "templates:\n" + self.entry().replace("kind: page", "kind: nothing"))

        with pytest.raises(SESpecTemplateSetUnreadable):
            SpecPageTemplate(folder).entries()

    def test_two_entries_with_the_same_id_are_refused(self, tmp_path: Path) -> None:
        text = "templates:\n" + self.entry() + self.entry("page", "other.md", "_templates/b.md")
        folder = self.written(tmp_path, text)

        with pytest.raises(SESpecTemplateSetUnreadable):
            SpecPageTemplate(folder).entries()

    def test_two_entries_with_the_same_target_are_refused(self, tmp_path: Path) -> None:
        text = "templates:\n" + self.entry() + self.entry("b", "other.md", "_templates/page.md")
        folder = self.written(tmp_path, text)

        with pytest.raises(SESpecTemplateSetUnreadable):
            SpecPageTemplate(folder).entries()

    def test_an_entry_whose_file_is_absent_is_refused(self, tmp_path: Path) -> None:
        folder = self.written(tmp_path, "templates:\n" + self.entry(), files=())

        with pytest.raises(SESpecTemplateSetUnreadable):
            SpecPageTemplate(folder).entries()

    @pytest.mark.parametrize("method", ["entries", "templates"])
    def test_both_readers_refuse_a_missing_templates_yaml(self, tmp_path: Path, method: str) -> None:
        with pytest.raises(SESpecTemplateSetUnreadable):
            getattr(SpecPageTemplate(tmp_path), method)()

    def test_the_refusal_names_the_file_and_keeps_its_cause(self, tmp_path: Path) -> None:
        folder = self.written(tmp_path, "templates: [unclosed\n  - : :\n")

        with pytest.raises(SESpecTemplateSetUnreadable) as caught:
            SpecPageTemplate(folder).entries()

        assert "templates.yaml" in caught.value.cause
        assert caught.value.__cause__ is not None
