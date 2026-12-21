from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.coverage.drawing.drawing import SpecPageDrawing
from hscaffold.module.spec.exception import SESpecFactsInvalid
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestSpecPageDrawing:
    TITLE = "Copies are masked"
    PAGE = f"{CheckProject.RULES}/br-f4-03-copies-are-masked.md"
    FACTS = "facts.json"
    SECTIONS = ("Statement", "Why", "Examples", "Applies to", "Exceptions", "Configurable", "Open questions")
    MERMAID = '```mermaid\nflowchart TD\n    A["Start"] --> B["End"]\n```'

    def _draw(
        self,
        project: CheckProject,
        facts: Optional[List[Dict[str, str]]] = None,
        raw: Optional[str] = None,
        kind: str = "br",
        title: str = TITLE,
        name: Optional[str] = FACTS,
    ) -> Tuple[ExitCode, str]:
        if raw is not None:
            (project.root / self.FACTS).write_text(raw, encoding="utf-8")
        elif facts is not None:
            (project.root / self.FACTS).write_text(json.dumps(facts), encoding="utf-8")
        probe = TtyProbe(interactive=False)
        flow = SpecPageDrawing(project.roots(), console=TerminalConsole(probe=probe))
        code = flow.new(kind, "F4", title, name)
        return code, probe.output.getvalue()

    def _page(self, project: CheckProject, relative: str = PAGE) -> str:
        return (project.root / "docs" / "specs" / relative).read_text(encoding="utf-8")

    def _words(self, text: str) -> str:
        heading = DocumentHeading()
        return "\n".join(heading.words(line) if line.startswith("## ") else line for line in text.splitlines())

    def _template(self, name: str) -> str:
        raw = (CheckProject.TEMPLATES / name).read_text(encoding="utf-8")
        return DocumentIcons().fill(raw)

    def _headings(self, page: str) -> List[str]:
        return re.findall(r"^## (.+)$", self._words(page), flags=re.MULTILINE)

    def _body(self, page: str, heading: str) -> str:
        page = self._words(page)
        match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |^---$)", page, flags=re.MULTILINE | re.DOTALL)
        assert match is not None, f"No section {heading}"
        return match.group(1).strip()

    def _pages_of_rules(self, project: CheckProject) -> List[str]:
        return sorted(path.name for path in (project.docs / CheckProject.RULES).glob("br-f4-*.md"))

    def test_the_page_is_created_and_its_id_and_path_are_printed(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        code, output = self._draw(project, [{"section": "Statement", "text": "A copy hides its secrets."}])

        assert code == ExitCode.SUCCESS
        assert output.strip() == f"BR-F4-03 docs/specs/{self.PAGE}"
        assert (project.docs / self.PAGE).is_file()

    def test_the_status_line_says_the_page_is_drawn_from_the_code(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        self._draw(project, [{"section": "Statement", "text": "A copy hides its secrets."}])

        lines = self._page(project).splitlines()
        assert "**Status:** 🔄 drawn from the code" in lines
        assert "**Status:** ⬜ to specify" not in lines

    def test_the_status_text_is_built_from_the_list_of_icons(self) -> None:
        assert DocumentIcons().badge("running", "drawn from the code") == SpecPageDrawing.STATUS
        assert SpecPageDrawing.STATUS == "🔄 drawn from the code"

    def test_the_template_status_line_is_replaced_by_its_text_built_from_the_list(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        self._draw(project, [{"section": "Statement", "text": "A copy hides its secrets."}])

        lines = self._page(project).splitlines()
        assert f"{SpecPageTemplate.STATUS_PREFIX} {SpecPageDrawing.STATUS}" in lines
        assert f"{SpecPageTemplate.STATUS_PREFIX} {SpecPageTemplate().status()}" not in lines

    def test_the_sections_of_a_drawn_page_are_found_by_their_words(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        self._draw(project, [{"section": "Why", "text": "It protects people."}])
        page = self._page(project)

        iconed = re.sub(r"^## ", "## 🔹 ", page, flags=re.MULTILINE)
        project.write(self.PAGE, iconed)

        assert [item for item in project.findings(project.run()[1]) if item[2] == "sections"] == []

    def test_every_section_of_the_template_is_present_once_and_in_order(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        self._draw(project, [{"section": "Why", "text": "It protects people."}])

        assert self._headings(self._page(project)) == list(self.SECTIONS)

    def test_a_fact_with_no_source_ends_with_proposed(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        self._draw(project, [{"section": "Statement", "text": "A copy hides its secrets."}])

        assert self._body(self._page(project), "Statement") == "- A copy hides its secrets. (Proposed)"

    def test_a_fact_with_an_existing_source_ends_with_its_id_and_not_with_proposed(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        self._draw(project, [{"section": "Statement", "text": "A copy hides its secrets.", "source": "BR-F4-01"}])

        body = self._body(self._page(project), "Statement")
        assert body == "- A copy hides its secrets. (BR-F4-01)"
        assert "(Proposed)" not in body

    def test_a_text_that_already_ends_with_proposed_is_not_marked_twice(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        self._draw(project, [{"section": "Statement", "text": "A copy hides its secrets. (Proposed)"}])

        assert self._body(self._page(project), "Statement") == "- A copy hides its secrets. (Proposed)"

    def test_the_facts_of_a_section_are_one_line_each_in_the_order_of_the_file(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        facts = [
            {"section": "Why", "text": "Second in the file."},
            {"section": "Statement", "text": "First of its section.", "source": "BR-F4-02"},
            {"section": "Why", "text": "Third in the file.", "source": "BR-F4-01"},
        ]

        self._draw(project, facts)

        page = self._page(project)
        assert self._body(page, "Statement") == "- First of its section. (BR-F4-02)"
        assert self._body(page, "Why") == "- Second in the file. (Proposed)\n- Third in the file. (BR-F4-01)"

    def test_a_section_with_no_fact_keeps_the_body_of_its_template(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        template = self._template("business-rule.md")

        self._draw(project, [{"section": "Statement", "text": "A copy hides its secrets."}])

        page = self._page(project)
        for heading in self.SECTIONS[1:]:
            assert self._body(page, heading) == self._body(template + "\n---\n", heading)
        assert "_The rule in one sentence._" not in page

    def test_a_mermaid_block_of_a_section_is_kept_and_the_facts_come_after_it(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        template = self._template("business-rule.md")
        override = project.root / CheckProject.OVERRIDE
        override.parent.mkdir(parents=True)
        override.write_text(
            template.replace("_A table of cases that pass and cases that fail, with values._", self.MERMAID),
            encoding="utf-8",
        )

        self._draw(project, [{"section": "Examples", "text": "A secret is masked."}])

        body = self._body(self._page(project), "Examples")
        assert body.startswith(self.MERMAID)
        assert body.endswith("- A secret is masked. (Proposed)")
        assert "_A table of cases" not in body

    def test_a_page_without_facts_keeps_every_template_body_and_the_status_line(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        code, _ = self._draw(project, [])

        page = self._page(project)
        assert code == ExitCode.SUCCESS
        assert "**Status:** 🔄 drawn from the code" in page.splitlines()
        assert self._headings(page) == list(self.SECTIONS)
        assert "_The rule in one sentence._" in page

    def test_a_use_case_is_drawn_with_its_own_sections(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        template = self._template("use-case.md")

        code, output = self._draw(project, [{"section": "Summary", "text": "A person checks it."}], kind="uc")

        page = self._page(project, output.split()[1].removeprefix("docs/specs/"))
        assert code == ExitCode.SUCCESS
        assert output.startswith("UC-F4-02 ")
        assert self._headings(page) == self._headings(template)
        assert self._body(page, "Summary") == "- A person checks it. (Proposed)"

    def test_the_same_kind_owner_and_title_twice_gives_one_page(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        facts = [{"section": "Statement", "text": "A copy hides its secrets."}]
        self._draw(project, facts)
        before = project.snapshot()

        code, output = self._draw(project, facts)

        assert code == ExitCode.SUCCESS
        assert output.strip() == f"BR-F4-03 docs/specs/{self.PAGE}"
        assert self._pages_of_rules(project).count("br-f4-03-copies-are-masked.md") == 1
        assert not any(name.startswith("br-f4-04") for name in self._pages_of_rules(project))
        assert project.snapshot() == before

    @pytest.mark.parametrize(
        "facts",
        [
            "{not json",
            '{"section": "Statement", "text": "x"}',
            '"Statement"',
            '[{"section": "Statement", "text": "x", "colour": "red"}]',
            '[{"section": "Nowhere", "text": "x"}]',
            '[{"section": "Statement", "text": "x", "source": "BR-F4-99"}]',
            '[{"section": "Statement", "text": "x"}, {"section": "Why", "text": "y", "source": "UC-F4-77"}]',
        ],
        ids=["not-json", "not-a-list", "a-string", "unknown-key", "unknown-section", "unknown-source", "late-source"],
    )
    def test_a_refused_facts_file_raises_and_leaves_the_project_unchanged(self, tmp_path: Path, facts: str) -> None:
        project = CheckProject(tmp_path)
        (project.root / self.FACTS).write_text(facts, encoding="utf-8")
        before = project.snapshot()

        with pytest.raises(SESpecFactsInvalid) as raised:
            self._draw(project)

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert project.snapshot() == before

    def test_a_missing_facts_file_raises_and_leaves_the_project_unchanged(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        before = project.snapshot()

        with pytest.raises(SESpecFactsInvalid):
            self._draw(project, name="no-such-facts.json")

        assert project.snapshot() == before

    def test_an_absolute_path_to_the_facts_file_is_read(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        outside = tmp_path / "outside.json"
        outside.write_text(json.dumps([{"section": "Statement", "text": "Found."}]), encoding="utf-8")

        code, _ = self._draw(project, name=str(outside))

        assert code == ExitCode.SUCCESS
        assert self._body(self._page(project), "Statement") == "- Found. (Proposed)"
