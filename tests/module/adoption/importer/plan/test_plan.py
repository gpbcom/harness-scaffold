from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.map.map import ImportMap
from hscaffold.model.module.adoption.importer.reading.reading import ImportReading
from hscaffold.module.adoption.importer.page.page import ImportedPage
from hscaffold.module.adoption.importer.plan.plan import ImportPlanner
from hscaffold.module.spec.page.kind.kind import SpecKindCatalog
from tests.module.adoption.importer.plan.helpers import PlanProject


class TestPlan:
    def _reading(self, *items: ImportItem) -> ImportReading:
        return ImportReading(source=ImportSource.BMAD, items=list(items))

    def _map(self, project: PlanProject, text: str = PlanProject.PAGE_TEXT) -> ImportMap:
        project.write(PlanProject.PAGE, text)
        return ImportMap(
            source=ImportSource.BMAD,
            aliases=[TextEntry(key="FR1", value="BR-F1-01")],
            pages=[TextEntry(key="BR-F1-01", value=PlanProject.PAGE)],
        )

    def _empty(self) -> ImportMap:
        return ImportMap(source=ImportSource.BMAD)

    def test_the_owner_of_a_functional_kind_is_its_only_folder(self, tmp_path: Path) -> None:
        planner = ImportPlanner(PlanProject(tmp_path).root)

        assert planner.owner(SpecKindCatalog().find("br")) == "F1"

    def test_the_owner_of_a_technical_kind_is_its_only_folder(self, tmp_path: Path) -> None:
        planner = ImportPlanner(PlanProject(tmp_path).root)

        assert planner.owner(SpecKindCatalog().find("req")) == "T01"

    def test_a_kind_that_takes_no_owner_has_none(self, tmp_path: Path) -> None:
        planner = ImportPlanner(PlanProject(tmp_path).root)

        assert planner.owner(SpecKindCatalog().find("d")) is None

    def test_a_kind_with_no_owner_folder_that_holds_it_has_none(self, tmp_path: Path) -> None:
        planner = ImportPlanner(PlanProject(tmp_path, functional=False).root)

        assert planner.owner(SpecKindCatalog().find("br")) is None

    def test_a_kind_held_by_two_owner_folders_has_none(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        project.owner("docs/specs/02-functional/f2-other", "business-rules")

        assert ImportPlanner(project.root).owner(SpecKindCatalog().find("br")) is None

    def test_an_owner_folder_that_does_not_hold_the_kind_is_not_counted(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        project.owner("docs/specs/02-functional/f2-other", "use-cases")

        assert ImportPlanner(project.root).owner(SpecKindCatalog().find("br")) == "F1"

    def test_the_specifications_folder_can_be_given(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        (project.root / "docs" / "specs").rename(project.root / "specs")

        assert ImportPlanner(project.root, folder="specs").owner(SpecKindCatalog().find("br")) == "F1"

    def test_an_item_with_no_kind_is_not_imported_with_its_reason(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        item = project.item("epic-1", kind=None)

        plan = ImportPlanner(project.root).plan(self._reading(item), self._empty())

        assert plan.not_imported == [item]
        assert plan.create == plan.replace == plan.unchanged == []

    def test_two_items_with_one_source_id_are_both_not_imported(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        first, second = project.item("FR1"), project.item("FR1", text="Other.")

        plan = ImportPlanner(project.root).plan(self._reading(first, second, project.item("FR2")), self._empty())

        assert [item.source_id for item in plan.not_imported] == ["FR1", "FR1"]
        assert {item.reason for item in plan.not_imported} == {"The source ID FR1 is used twice."}
        assert [item.source_id for item in plan.create] == ["FR2"]

    def test_an_item_of_an_unknown_kind_is_not_imported(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)

        plan = ImportPlanner(project.root).plan(self._reading(project.item(kind="zz")), self._empty())

        assert [item.reason for item in plan.not_imported] == ["No page kind zz is known."]
        assert plan.create == []

    def test_an_item_with_no_single_owner_folder_is_not_imported(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path, functional=False)

        plan = ImportPlanner(project.root).plan(self._reading(project.item()), self._empty())

        assert [item.reason for item in plan.not_imported] == [
            "No single owner folder of 02-functional takes a page of kind br."
        ]

    def test_an_item_with_two_owner_folders_is_not_imported(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        project.owner("docs/specs/02-functional/f2-other", "business-rules")

        plan = ImportPlanner(project.root).plan(self._reading(project.item()), self._empty())

        assert len(plan.not_imported) == 1
        assert plan.create == []

    def test_a_new_item_is_created_with_its_owner(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)

        plan = ImportPlanner(project.root).plan(
            self._reading(project.item("FR1"), project.item("NFR1", kind="req")), self._empty()
        )

        assert [(item.source_id, item.owner) for item in plan.create] == [("FR1", "F1"), ("NFR1", "T01")]
        assert plan.writes is True

    def test_a_kind_that_takes_no_owner_is_created_without_one(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)

        plan = ImportPlanner(project.root).plan(self._reading(project.item("DEC1", kind="d")), self._empty())

        assert [(item.source_id, item.owner) for item in plan.create] == [("DEC1", None)]

    def test_an_imported_item_whose_page_is_current_is_unchanged(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        item = project.item()
        import_map = self._map(project, ImportedPage().filled(PlanProject.PAGE_TEXT, item))

        plan = ImportPlanner(project.root).plan(self._reading(item), import_map)

        assert plan.unchanged == [item]
        assert plan.writes is False

    def test_an_imported_item_whose_page_differs_is_replaced(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        import_map = self._map(project, ImportedPage().filled(PlanProject.PAGE_TEXT, project.item()))

        plan = ImportPlanner(project.root).plan(self._reading(project.item(text="Users log in twice.")), import_map)

        assert [item.source_id for item in plan.replace] == ["FR1"]
        assert plan.writes is True

    def test_an_imported_item_whose_page_is_missing_is_not_imported(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        import_map = self._map(project)
        (project.root / PlanProject.PAGE).unlink()

        plan = ImportPlanner(project.root).plan(self._reading(project.item()), import_map)

        assert [item.reason for item in plan.not_imported] == ["The page BR-F1-01 that took it is missing."]
        assert plan.create == plan.replace == []

    def test_the_items_are_sorted_in_reading_order(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)

        plan = ImportPlanner(project.root).plan(
            self._reading(project.item("FR3"), project.item("FR1"), project.item("FR2")), self._empty()
        )

        assert [item.source_id for item in plan.create] == ["FR3", "FR1", "FR2"]

    def test_the_plan_keeps_the_source_and_the_changes_of_the_reading(self, tmp_path: Path) -> None:
        change = ImportedChange(name="add-2fa", file="openspec/changes/add-2fa", added=["auth/Login"])
        reading = ImportReading(source=ImportSource.OPENSPEC, changes=[change])

        plan = ImportPlanner(PlanProject(tmp_path).root).plan(reading, ImportMap(source=ImportSource.OPENSPEC))

        assert plan.source == ImportSource.OPENSPEC
        assert plan.changes == [change]

    def test_planning_writes_no_file(self, tmp_path: Path) -> None:
        project = PlanProject(tmp_path)
        import_map = self._map(project)
        before = project.snapshot()

        ImportPlanner(project.root).plan(self._reading(project.item(), project.item("FR2")), import_map)

        assert project.snapshot() == before
