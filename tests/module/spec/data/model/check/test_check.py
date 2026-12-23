from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.module.spec.data.model.check.check import DataModelCheck
from tests.module.spec.data.model.check.helpers import DataModelProject


class TestDataModelCheck:
    def _ask(self, project: DataModelProject, check: DataModelCheck) -> List[ClarificationFinding]:
        return check.questions(project.tree(), project.config())

    def _labels(self, finding: ClarificationFinding) -> List[str]:
        return [option.label for option in finding.options]

    def test_the_check_is_the_data_model_check_of_the_entity_pages(self) -> None:
        assert DataModelCheck.NAME is ClarificationCheck.DATA_MODEL
        assert DataModelCheck.ENTITY_KIND == "E"

    def test_the_entity_pages_are_the_pages_of_the_entity_kind_sorted_by_path(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path)
        check = DataModelCheck(project.root, packs=[])

        found = check.entity_pages(project.tree())

        assert [document.relative for document in found] == [project.ENTITY_ONE, project.ENTITY_TWO]

    def test_two_entity_pages_that_give_a_field_two_types_make_one_finding_that_names_both_pages(
        self, tmp_path: Path
    ) -> None:
        project = DataModelProject(tmp_path)

        found = self._ask(project, DataModelCheck(project.root, packs=[]))

        assert len(found) == 1
        assert found[0].check is ClarificationCheck.DATA_MODEL
        assert found[0].page == project.ENTITY_TWO
        assert found[0].line == project.row_line(project.ENTITY_TWO, "port")
        assert project.ENTITY_ONE in found[0].finding
        assert project.ENTITY_TWO in found[0].finding
        assert self._labels(found[0]) == [
            f"Use integer as on {project.ENTITY_ONE}",
            f"Use text as on {project.ENTITY_TWO}",
        ]

    def test_a_type_that_differs_only_in_case_and_spaces_and_a_name_that_differs_only_in_case_are_no_conflict(
        self, tmp_path: Path
    ) -> None:
        project = DataModelProject(tmp_path, conflict=False)
        assert self._ask(project, DataModelCheck(project.root, packs=[])) == []

    def test_a_code_model_with_a_field_its_page_lacks_makes_one_finding_naming_the_file_and_the_page(
        self, tmp_path: Path
    ) -> None:
        project = DataModelProject(tmp_path, conflict=False)
        model = project.code_model("HarnessConfiguration", 3, ["name", "port", "extra"])

        found = self._ask(project, DataModelCheck(project.root, packs=[project.pack(model)]))

        assert len(found) == 1
        assert found[0].check is ClarificationCheck.DATA_MODEL
        assert found[0].page == project.ENTITY_ONE
        assert found[0].line == project.fields_line(project.ENTITY_ONE)
        assert found[0].finding == (
            f"{project.MODEL_FILE} line 3 gives HarnessConfiguration the field extra, "
            f"which {project.ENTITY_ONE} does not list."
        )
        assert self._labels(found[0]) == [
            f"Add extra to {project.ENTITY_ONE}",
            "Keep " + project.ENTITY_ONE + " as it is and say why",
        ]

    def test_each_missing_field_makes_one_finding(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path, conflict=False)
        model = project.code_model("HarnessConfiguration", 3, ["name", "first", "second"])

        found = self._ask(project, DataModelCheck(project.root, packs=[project.pack(model)]))

        assert [finding.finding.split(" the field ")[1].split(",")[0] for finding in found] == ["first", "second"]

    @pytest.mark.parametrize(
        ("name", "matches"),
        [
            ("HarnessConfiguration", True),
            ("harness_configuration", True),
            ("HarnessConfigurations", True),
            ("Harness", False),
            ("Unrelated", False),
        ],
    )
    def test_a_code_model_is_matched_to_a_page_by_its_name_on_letters_and_digits_only(
        self, tmp_path: Path, name: str, matches: bool
    ) -> None:
        project = DataModelProject(tmp_path, conflict=False)
        model = project.code_model(name, 3, ["name", "port", "extra"])

        found = self._ask(project, DataModelCheck(project.root, packs=[project.pack(model)]))

        assert len(found) == (1 if matches else 0)

    def test_a_code_model_with_only_listed_fields_makes_no_finding(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path, conflict=False)
        model = project.code_model("HarnessConfiguration", 3, ["name", "port"])
        assert self._ask(project, DataModelCheck(project.root, packs=[project.pack(model)])) == []

    def test_a_project_with_no_entity_page_gives_nothing_and_scans_no_code(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path, entities=False)
        pack = project.pack(project.code_model("HarnessConfiguration", 3, ["name", "extra"]))

        found = self._ask(project, DataModelCheck(project.root, packs=[pack]))

        assert found == []
        assert pack.calls == []

    def test_the_packs_default_to_those_of_the_configuration(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path, conflict=False)
        project.root.joinpath(project.MODEL_FILE).write_text(
            "from pydantic import BaseModel\n\n\nclass HarnessConfiguration(BaseModel):\n"
            "    name: str\n    port: int\n    extra: str\n",
            encoding="utf-8",
        )

        found = self._ask(project, DataModelCheck(project.root))

        assert len(found) == 1
        assert "the field extra" in found[0].finding

    def test_the_pages_given_keep_the_findings_of_those_pages_and_the_conflicts_with_one_of_them(
        self, tmp_path: Path
    ) -> None:
        project = DataModelProject(tmp_path)
        models = [
            project.code_model("HarnessConfiguration", 3, ["name", "port", "first"]),
            project.code_model("SetupStep", 9, ["name", "port", "second"]),
        ]
        everything = self._ask(project, DataModelCheck(project.root, [project.pack(*models)]))
        assert {finding.page for finding in everything} == {project.ENTITY_ONE, project.ENTITY_TWO}
        assert len(everything) == 3

        only_one = self._ask(project, DataModelCheck(project.root, [project.pack(*models)], pages=[project.ENTITY_ONE]))

        assert len(only_one) == 2
        assert any(project.ENTITY_ONE in finding.finding and finding.page == project.ENTITY_TWO for finding in only_one)
        assert any("the field first" in finding.finding for finding in only_one)
        assert not any("the field second" in finding.finding for finding in only_one)

    def test_a_page_given_that_is_no_entity_page_keeps_nothing(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path)
        model = project.code_model("HarnessConfiguration", 3, ["name", "extra"])
        check = DataModelCheck(project.root, [project.pack(model)], pages=[project.USE_CASE])
        assert self._ask(project, check) == []

    def test_the_notices_are_emptied_first(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path, entities=False)
        check = DataModelCheck(project.root, packs=[])
        check.notices.append("An old notice.")

        self._ask(project, check)

        assert check.notices == []

    def test_no_file_of_the_project_changes(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path)
        model = project.code_model("HarnessConfiguration", 3, ["name", "extra"])
        before = project.snapshot()

        self._ask(project, DataModelCheck(project.root, [project.pack(model)]))

        assert project.snapshot() == before
