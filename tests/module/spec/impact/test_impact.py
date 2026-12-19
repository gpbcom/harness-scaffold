from __future__ import annotations

# Standard library imports
import shutil
from contextlib import suppress
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import (
    SESpecFolderInvalid,
    SESpecFolderMissing,
    SESpecIdUnknown,
    SESpecModuleOff,
)
from tests.module.spec.impact.helpers import ImpactProject


class TestSpecImpact:
    ID = "BR-F4-01"
    OTHER = "BR-F4-02"

    def _four(self, project: ImpactProject) -> List[str]:
        """Cite BR-F4-01 from two pages, one ticket and one test, and return the expected lines."""
        rule_line = project.cite(project.RULE_TWO, self.ID)
        case_line = project.cite(project.USE_CASE, self.ID)
        ticket = project.write_ticket("T1.01", f"# T1.01\n\nIt changes {self.ID}.\n")
        test = project.write_file("tests/test_a.py", f"def test_a():\n    assert '{self.ID}'\n")
        return [
            project.row(f"{project.FOLDER}/{project.RULE_TWO}", rule_line, "page", self.ID),
            project.row(f"{project.FOLDER}/{project.USE_CASE}", case_line, "page", self.ID),
            project.row(ticket, 3, "ticket", self.ID),
            project.row(test, 2, "test", self.ID),
        ]

    def test_an_id_cited_by_two_pages_a_ticket_and_a_test_lists_the_four_items_in_order(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)
        expected = self._four(project)

        code, output = project.run_impact([self.ID])

        assert code == ExitCode.SUCCESS
        assert output == "\n".join(expected) + "\n"

    def test_a_plan_task_and_a_source_file_follow_the_ticket_and_the_test(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)
        page_line = project.cite(project.USE_CASE, self.ID)
        ticket = project.write_ticket("T1.01", f"# T1.01\n\n{self.ID}\n")
        plan = project.write_plan("T1.01", [{"id": "K02", "title": "Tests", "brief": f"Test {self.ID}."}])
        test = project.write_file("tests/test_a.py", f"# {self.ID}\n")
        source = project.write_file("src/a.py", f"# {self.ID}\n")
        task_line = project.line_of_text(plan, self.ID)

        code, output = project.run_impact([self.ID])

        assert code == ExitCode.SUCCESS
        assert output.splitlines() == [
            project.row(f"{project.FOLDER}/{project.USE_CASE}", page_line, "page", self.ID),
            project.row(ticket, 3, "ticket", self.ID),
            project.row(plan, task_line, "task", self.ID, "K02"),
            project.row(test, 1, "test", self.ID),
            project.row(source, 1, "file", self.ID),
        ]

    def test_an_allocated_id_that_nothing_cites_prints_that_and_exits_0(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)

        code, output = project.run_impact([self.ID])

        assert code == ExitCode.SUCCESS
        assert output == "Nothing cites BR-F4-01.\n"

    def test_an_id_that_only_a_record_holds_is_allocated(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)
        project.write(
            f"{project.RULES}/ids.md", "# Given IDs\n\nThis file is written by `hscaffold spec new`.\n\n- BR-F4-77\n"
        )

        code, output = project.run_impact(["BR-F4-77"])

        assert code == ExitCode.SUCCESS
        assert output == "Nothing cites BR-F4-77.\n"

    def test_an_unallocated_id_is_refused_with_the_closest_ids_and_prints_nothing(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)

        with pytest.raises(SESpecIdUnknown) as raised:
            project.run_impact(["BR-F4-99"])

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert raised.value.EXIT_CODE == 2
        assert "BR-F4-99" in raised.value.cause
        assert self.ID in raised.value.cause
        assert self.OTHER in raised.value.cause
        assert project.stream.getvalue() == ""

    def test_one_unknown_id_among_known_ones_refuses_the_whole_run(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)
        project.cite(project.USE_CASE, self.ID)

        with pytest.raises(SESpecIdUnknown) as raised:
            project.run_impact([self.ID, "BR-F4-98"])

        assert "BR-F4-98" in raised.value.cause
        assert project.stream.getvalue() == ""

    def test_two_unknown_ids_are_both_named_in_the_order_asked(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)

        with pytest.raises(SESpecIdUnknown) as raised:
            project.run_impact(["BR-F4-98", "BR-F4-99"])

        assert raised.value.cause.index("BR-F4-98") < raised.value.cause.index("BR-F4-99")

    def test_several_ids_give_the_union_and_a_line_that_cites_two_of_them_once(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)
        project.replace(project.USE_CASE, "Filled in.", f"Filled in. See {self.ID} and {self.OTHER}.")
        both = project.line_of_text(f"{project.FOLDER}/{project.USE_CASE}", f"See {self.ID} and")
        one = project.cite(project.RULE_ONE, self.OTHER)

        code, output = project.run_impact([self.ID, self.OTHER])

        assert code == ExitCode.SUCCESS
        assert output.splitlines() == [
            project.row(f"{project.FOLDER}/{project.RULE_ONE}", one, "page", self.OTHER),
            project.row(f"{project.FOLDER}/{project.USE_CASE}", both, "page", f"{self.ID}, {self.OTHER}"),
        ]

    @pytest.mark.parametrize(
        "asked",
        [["BR-F4-01", "BR-F4-01"], ["br-f4-01"], ["  BR-F4-01  "], ["BR-F4-01", "br-f4-01", " BR-F4-01"]],
    )
    def test_an_id_given_twice_in_lower_case_or_with_spaces_counts_once(self, tmp_path: Path, asked: List[str]) -> None:
        project = ImpactProject(tmp_path)
        line = project.cite(project.USE_CASE, self.ID)

        code, output = project.run_impact(asked)

        assert code == ExitCode.SUCCESS
        assert output == project.row(f"{project.FOLDER}/{project.USE_CASE}", line, "page", self.ID) + "\n"

    def test_a_ticket_that_cannot_be_read_prints_a_warning_that_names_it_and_the_rest_is_listed(
        self, tmp_path: Path
    ) -> None:
        project = ImpactProject(tmp_path)
        broken = project.write_bytes("docs/tickets/T1.01/TICKET.md", b"# \xff\xfe " + self.ID.encode() + b"\n")
        fine = project.write_ticket("T1.02", f"# T1.02\n\n{self.ID}\n")

        code, output = project.run_impact([self.ID])

        lines = output.splitlines()
        assert code == ExitCode.SUCCESS
        assert broken in lines[0]
        assert lines[1:] == [project.row(fine, 3, "ticket", self.ID)]

    @pytest.mark.parametrize(
        "asked",
        [["BR-F4-01"], ["BR-F4-02", "BR-F4-01"], ["BR-F4-77"], ["BR-F4-99"]],
        ids=["a list", "several ids", "an empty list", "a refusal"],
    )
    def test_no_file_changes_on_any_run(self, tmp_path: Path, asked: List[str]) -> None:
        project = ImpactProject(tmp_path)
        project.cite(project.USE_CASE, self.ID)
        project.write_ticket("T1.01", f"{self.ID}\n")
        project.write(f"{project.RULES}/ids.md", "# Given IDs\n\n- BR-F4-77\n")
        before = project.snapshot()

        with suppress(SESpecIdUnknown):
            project.run_impact(asked)

        assert project.snapshot() == before

    def test_two_runs_print_the_same_text(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)
        self._four(project)

        _, first = project.run_impact([self.ID])
        project.console = None
        _, second = project.run_impact([self.ID])

        assert first == second
        assert first != ""

    def test_a_project_with_the_specs_module_off_is_refused(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path, specs=False)

        with pytest.raises(SESpecModuleOff) as raised:
            project.run_impact([self.ID])

        assert "modules.specs" in raised.value.cause

    def test_a_missing_folder_is_refused_and_its_cause_names_the_setting(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)
        shutil.rmtree(project.docs)

        with pytest.raises(SESpecFolderMissing) as raised:
            project.run_impact([self.ID])

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert raised.value.cause == "Cannot list: docs/specs does not exist, the folder of specs.folder."
        assert raised.value.action == "Run hscaffold spec init, or name another folder with --folder."
        assert project.stream.getvalue() == ""

    @pytest.mark.parametrize("folder", ["../outside", "/etc", "docs/../../x", ""])
    def test_a_folder_outside_the_project_is_refused(self, tmp_path: Path, folder: str) -> None:
        project = ImpactProject(tmp_path)

        with pytest.raises(SESpecFolderInvalid) as raised:
            project.run_impact([self.ID], folder=folder)

        assert raised.value.EXIT_CODE == ExitCode.USAGE

    def test_the_folder_option_reads_that_folder(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)
        line = project.cite(project.USE_CASE, self.ID)
        shutil.move(str(project.docs), str(project.root / "specs"))

        code, output = project.run_impact([self.ID], folder="specs")

        assert code == ExitCode.SUCCESS
        assert output == project.row(f"specs/{project.USE_CASE}", line, "page", self.ID) + "\n"
