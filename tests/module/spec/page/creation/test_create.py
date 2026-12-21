from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# First-party imports
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from tests.module.spec.page.creation.helpers import CreationProject


class TestCreate:
    TITLE = "Copies are masked"
    NAME = "br-f4-08-copies-are-masked.md"
    PATH = f"{CreationProject.OWNER_FOLDER}/{NAME}"

    def _create(self, project: CreationProject, title: str = TITLE) -> Tuple[str, str]:
        return project.flow().create_all([SpecPageRequest(kind="br", owner="F4", title=title)])[0]

    def _shipped_template(self) -> str:
        text = (SpecPageTemplate().folder / "pages" / "business-rule.md").read_text(encoding="utf-8")
        return DocumentIcons().fill(text)

    def test_the_next_business_rule_of_f4_is_br_f4_08_and_its_name_starts_br_f4_08(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)

        spec_id, path = self._create(project)

        assert spec_id == "BR-F4-08"
        assert path == self.PATH
        assert (project.root / path).is_file()
        assert Path(path).name.startswith("br-f4-08-")

    def test_a_deleted_business_rule_below_the_highest_is_not_reused(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        project.rule_file(3).unlink()

        spec_id, path = self._create(project)

        assert spec_id == "BR-F4-08"
        assert not project.rule_file(3).exists()
        assert "br-f4-03" not in path

    def test_an_id_given_once_is_not_given_again_after_its_page_and_row_are_deleted(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        first_id, first_path = self._create(project)
        (project.root / first_path).unlink()
        readme = project.rules / "README.md"
        kept = [line for line in readme.read_text(encoding="utf-8").splitlines() if first_id not in line]
        readme.write_text("\n".join(kept) + "\n", encoding="utf-8")

        second_id, _ = self._create(project, "Another rule")

        assert first_id == "BR-F4-08"
        assert second_id == "BR-F4-09"

    def test_the_page_keeps_the_sections_of_its_template_in_order(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)

        _, path = self._create(project)

        page = (project.root / path).read_text(encoding="utf-8")
        assert project.headings(page) == project.headings(self._shipped_template())
        assert "# 📏 BR-F4-08 Copies are masked" in page.splitlines()
        assert "**Status:** ⬜ to specify" in page.splitlines()
        assert "Business rule template" not in page

    def test_the_page_starts_with_its_breadcrumb(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)

        _, path = self._create(project)

        first = (project.root / path).read_text(encoding="utf-8").splitlines()[0]
        assert first.startswith("🏠 [Demo specifications](../../../README.md)")
        assert "🧩 [Functional capabilities](../../README.md)" in first
        assert "📚 [F4 Specifications](../README.md)" in first
        assert first.endswith("📏 BR-F4-08 Copies are masked")

    def test_the_page_ends_with_a_footer_linking_its_previous_page_and_up(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)

        _, path = self._create(project)

        lines = (project.root / path).read_text(encoding="utf-8").rstrip("\n").splitlines()
        footer = lines[-1]
        assert lines[-3:-1] == ["---", ""]
        assert footer.startswith("⬅️ [BR-F4-07 ")
        assert "](br-f4-07-rule-seven.md)" in footer
        assert footer.endswith(" · ⬆️ [Up](README.md)")

    def test_the_previous_page_now_links_to_the_new_one(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        before = project.rule_file(7).read_text(encoding="utf-8")

        self._create(project)

        footer = project.rule_file(7).read_text(encoding="utf-8").rstrip("\n").splitlines()[-1]
        old_footer = before.rstrip("\n").splitlines()[-1]
        assert footer.startswith(old_footer)
        assert "➡️ [BR-F4-08 " in footer
        assert footer.endswith(f"]({self.NAME})")

    def test_the_new_row_is_the_last_of_the_contents_of_its_folder(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        before = project.table_rows((project.rules / "README.md").read_text(encoding="utf-8"))

        self._create(project)

        rows = project.table_rows((project.rules / "README.md").read_text(encoding="utf-8"))
        assert rows[:-1] == before
        assert rows[-1] == f"| 📏 | BR-F4-08 | [{self.TITLE}]({self.NAME}) | ⬜ |"

    def test_a_project_override_of_the_template_gives_the_override_sections(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        examples = DocumentIcons().heading(2, "examples", "Examples")
        override = self._shipped_template().replace(
            examples, f"## Review checklist\n\n_Who reviewed it._\n\n{examples}"
        )
        project.write(project.OVERRIDE, override)

        _, path = self._create(project)

        page = (project.root / path).read_text(encoding="utf-8")
        expected: List[str] = project.headings(override)
        assert "## Review checklist" in expected
        assert project.headings(page) == expected

    def test_a_decision_is_created_in_its_section_with_the_id_d1(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)

        spec_id, path = project.flow().create_all([SpecPageRequest(kind="d", owner=None, title="Use YAML")])[0]

        assert spec_id == "D1"
        assert path == "docs/specs/06-decisions/d1-use-yaml.md"
        assert (project.root / path).is_file()

    def test_the_contents_of_the_decisions_readme_gets_a_table(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)

        project.flow().create_all([SpecPageRequest(kind="d", owner=None, title="Use YAML")])

        rows = project.table_rows((project.decisions / "README.md").read_text(encoding="utf-8"))
        assert rows[0].replace(" ", "") == "||ID|Page|Status|"
        assert rows[-1] == "| 📜 | D1 | [Use YAML](d1-use-yaml.md) | ⬜ |"

    def test_the_path_returned_uses_forward_slashes(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)

        _, path = self._create(project)

        assert "\\" not in path
        assert path == self.PATH
