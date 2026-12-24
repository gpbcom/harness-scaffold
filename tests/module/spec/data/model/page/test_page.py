from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.module.spec.data.model.exception import SEDataModelPageRefused
from hscaffold.module.spec.data.model.page.page import DataModelPages
from hscaffold.module.spec.exception import SESpecError


class TestDataModelPages:
    OWNER = "F11"

    def _entity(self, name: str = "Invoice") -> DataEntity:
        return DataEntity.model_validate(
            {
                "name": name,
                "fields": [
                    {"name": "total", "type": "Decimal", "required": True, "rule": "Never negative"},
                    {"name": "note", "type": "Text", "required": False},
                ],
                "relations": [{"target": "Customer", "description": "billed to"}],
                "states": ["Draft", "Paid"],
                "invariants": ["Total is never negative"],
            }
        )

    def _snapshot(self, roots: ScopeRoots) -> Dict[str, bytes]:
        return {
            path.relative_to(roots.project).as_posix(): path.read_bytes()
            for path in sorted(roots.project.rglob("*"))
            if path.is_file()
        }

    def _section(self, text: str, heading: str) -> List[str]:
        lines = text.splitlines()
        start = next(index for index, line in enumerate(lines) if line.startswith("## ") and line.endswith(heading))
        body: List[str] = []
        for line in lines[start + 1 :]:
            if line.startswith("## ") or line == "---":
                break
            body.append(line)
        return [line for line in body if line.strip()]

    def _bodies(self, roots: ScopeRoots, entity: DataEntity) -> Dict[str, List[str]]:
        return {section.heading: section.lines for section in DataModelPages(roots).sections(entity)}

    def test_the_constants_name_the_kind_and_the_headings(self) -> None:
        assert DataModelPages.KIND == "E"
        assert DataModelPages.FIELDS_HEADING == "Fields"
        assert DataModelPages.RELATIONS_HEADING == "Relations"
        assert DataModelPages.LIFECYCLE_HEADING == "Lifecycle"

    def test_the_sections_are_fields_relations_and_lifecycle_in_that_order(self, roots: ScopeRoots) -> None:
        sections = DataModelPages(roots).sections(self._entity())
        assert [section.heading for section in sections] == ["Fields", "Relations", "Lifecycle"]

    def test_the_sections_hold_a_table_of_fields_with_a_row_each(self, roots: ScopeRoots) -> None:
        sections = self._bodies(roots, self._entity())
        rows = sections[DataModelPages.FIELDS_HEADING]
        assert rows[0] == "| Field | Type | Required | Rule |"
        assert len(rows) == 4
        assert all(word in rows[2] for word in ("total", "Decimal", "Never negative"))
        assert all(word in rows[3] for word in ("note", "Text"))

    def test_the_sections_list_the_relations_as_bullets_of_target_and_description(self, roots: ScopeRoots) -> None:
        sections = self._bodies(roots, self._entity())
        assert sections[DataModelPages.RELATIONS_HEADING] == ["- Customer: billed to"]

    def test_the_lifecycle_holds_the_states_then_the_invariants(self, roots: ScopeRoots) -> None:
        text = "\n".join(self._bodies(roots, self._entity())[DataModelPages.LIFECYCLE_HEADING])
        assert text.index("Draft") < text.index("Paid") < text.index("Total is never negative")

    def test_a_section_with_nothing_to_show_holds_none(self, roots: ScopeRoots) -> None:
        sections = self._bodies(roots, DataEntity(name="Empty"))
        assert sections[DataModelPages.FIELDS_HEADING] == ["None."]
        assert sections[DataModelPages.RELATIONS_HEADING] == ["None."]
        assert sections[DataModelPages.LIFECYCLE_HEADING] == ["None."]

    def test_no_entity_writes_nothing(self, roots: ScopeRoots) -> None:
        before = self._snapshot(roots)
        assert DataModelPages(roots).write([], self.OWNER) == []
        assert self._snapshot(roots) == before

    def test_one_page_is_written_per_entity_in_order(self, roots: ScopeRoots) -> None:
        paths = DataModelPages(roots).write([self._entity("Invoice"), self._entity("Customer")], self.OWNER)
        assert len(paths) == 2
        assert paths[0].startswith("docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-invoice")
        assert paths[1].startswith("docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-customer")
        for path in paths:
            assert (roots.project / path).is_file()

    def test_a_page_holds_the_fields_relations_states_and_invariants_of_its_entity(self, roots: ScopeRoots) -> None:
        (path,) = DataModelPages(roots).write([self._entity()], self.OWNER)
        text = (roots.project / path).read_text(encoding="utf-8")
        assert "Invoice" in text.splitlines()[2]
        fields = "\n".join(self._section(text, "Fields"))
        assert "| Field | Type | Required | Rule |" in fields
        assert all(word in fields for word in ("total", "Decimal"))
        assert self._section(text, "Relations") == ["- Customer: billed to"]
        lifecycle = "\n".join(self._section(text, "Lifecycle"))
        assert all(word in lifecycle for word in ("Draft", "Paid", "Total is never negative"))

    def test_the_placeholder_of_each_filled_section_is_replaced(self, roots: ScopeRoots) -> None:
        (path,) = DataModelPages(roots).write([self._entity()], self.OWNER)
        text = (roots.project / path).read_text(encoding="utf-8")
        assert "_A table: field, type, required, rule, example._" not in text
        assert "_Links to the entities it refers to or that refer to it._" not in text
        assert "_Its states and what moves it between them._" not in text

    def test_the_sections_of_the_template_stay_in_order(self, roots: ScopeRoots) -> None:
        (path,) = DataModelPages(roots).write([self._entity()], self.OWNER)
        text = (roots.project / path).read_text(encoding="utf-8")
        headings = [line for line in text.splitlines() if line.startswith("## ")]
        names = [heading.split(" ", 2)[2] for heading in headings]
        assert names.index("Fields") < names.index("Relations") < names.index("Lifecycle")

    @pytest.mark.parametrize("owner", ["F99", "not-an-owner"])
    def test_a_refused_owner_raises_the_page_refusal_keeping_the_cause(self, roots: ScopeRoots, owner: str) -> None:
        before = self._snapshot(roots)
        with pytest.raises(SEDataModelPageRefused) as caught:
            DataModelPages(roots).write([self._entity()], owner)
        assert isinstance(caught.value.__cause__, SESpecError)
        assert self._snapshot(roots) == before
