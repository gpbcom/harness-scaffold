from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.change.text.text import SpecChangeText
from hscaffold.module.spec.change.exception import (
    SESpecChangeFormatOff,
    SESpecChangeNotOpen,
    SESpecChangeProposalInvalid,
    SESpecChangeProposalMissing,
)
from tests.module.spec.change.helpers import ChangeProject
from tests.module.spec.check.helpers import CheckProject


class TestCheck:
    OPTIONS = re.compile(r"^ {6}Options: 1 \(recommended\) .+; 2 .+; 3 .+; 4 .+\.$")

    def _problems(self, project: ChangeProject) -> str:
        return "\n".join(project.problem_lines())

    def test_a_valid_proposal_exits_0_and_prints_nothing_to_fix(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()
        before = project.snapshot()

        code = project.check().check(project.TICKET)

        assert code == ExitCode.SUCCESS
        assert project.problem_lines() == []
        assert "WARN" not in project.output()
        assert project.snapshot() == before

    def test_a_modified_id_that_does_not_exist_exits_1_and_names_the_item(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        text = project.modified_text().replace("BR-F4-01", "BR-F4-99")
        project.write_proposal(modified={"BR-F4-99": text})
        before = project.snapshot()

        code = project.check().check(project.TICKET)

        assert code == ExitCode.FAILURE
        lines = project.problem_lines()
        assert len(lines) == 1
        assert re.match(
            rf"^FAIL {{2}}\S*{project.TICKET}\.md {{2}}Modified BR-F4-99: no page holds this ID\.$", lines[0]
        )
        assert project.snapshot() == before

    def test_a_removed_id_that_does_not_exist_exits_1_and_names_the_item(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(removed={"BR-F4-99": project.REASON})

        code = project.check().check(project.TICKET)

        assert code == ExitCode.FAILURE
        assert "Removed BR-F4-99: no page holds this ID." in self._problems(project)

    def test_an_added_id_that_is_already_given_exits_1_and_names_the_item(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(added={"BR-F4-02": project.added_text().replace(project.ADDED_ID, "BR-F4-02")})
        before = project.snapshot()

        code = project.check().check(project.TICKET)

        assert code == ExitCode.FAILURE
        assert "Added BR-F4-02: the ID is already given." in self._problems(project)
        assert project.snapshot() == before

    def test_a_page_that_would_break_a_structural_check_gives_its_finding_and_exits_1(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        broken = project.body(CheckProject.RULE_ONE)
        assert "## Why\n\nFilled in.\n" in broken
        project.write_proposal(modified={"BR-F4-01": broken.replace("## Why\n\nFilled in.\n", "", 1)})
        before = project.snapshot()

        code = project.check().check(project.TICKET)

        assert code == ExitCode.FAILURE
        found = [ChangeProject.FINDING.match(line) for line in project.output().splitlines()]
        pages = {match["page"]: match["check"] for match in found if match}
        assert pages.get(CheckProject.RULE_ONE) == "sections"
        assert project.snapshot() == before

    def test_a_contradiction_prints_its_warning_with_the_recommended_option_first_and_exits_0(
        self, tmp_path: Path
    ) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(modified={"BR-F4-01": project.contradicting_text()})
        before = project.snapshot()

        code = project.check().check(project.TICKET)

        assert code == ExitCode.SUCCESS
        lines = project.output().splitlines()
        warnings = [number for number, line in enumerate(lines) if line.startswith("WARN  contradiction  ")]
        assert len(warnings) == 1
        first = warnings[0]
        assert lines[first].startswith(f"WARN  contradiction  {CheckProject.RULE_ONE}:")
        assert "25 seconds" in lines[first]
        assert "30 seconds" in lines[first]
        assert self.OPTIONS.match(lines[first + 1])
        assert lines[first + 2] == "      Nothing was changed."
        assert project.problem_lines() == []
        assert project.snapshot() == before

    def test_the_check_is_run_through_judge_that_counts_only_problems_and_findings(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(modified={"BR-F4-01": project.contradicting_text()})
        flow = project.check()

        assert flow.judge(project.TICKET) is True
        assert flow.proposal is not None
        assert flow.tree is not None
        assert project.path(CheckProject.RULE_ONE) in [document.path for document in flow.tree.pages()]
        assert all(isinstance(item, SpecChangeText) for item in flow.texts)
        assert project.path(CheckProject.RULE_ONE) in [item.path for item in flow.texts]

    def test_a_proposal_with_a_problem_is_not_judged_true(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(removed={"BR-F4-99": project.REASON})

        assert project.check().judge(project.TICKET) is False

    @pytest.mark.parametrize("change_format", [None, "in-place"])
    def test_a_project_not_on_delta_is_refused_naming_the_key(
        self, tmp_path: Path, change_format: Optional[str]
    ) -> None:
        project = ChangeProject(tmp_path, change_format)
        before = project.snapshot()

        with pytest.raises(SESpecChangeFormatOff) as raised:
            project.check().check(project.TICKET)

        assert project.KEY in raised.value.message
        assert project.snapshot() == before

    def test_a_missing_proposal_is_refused_with_exit_code_2(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)

        with pytest.raises(SESpecChangeProposalMissing) as raised:
            project.check().check(project.TICKET)

        assert raised.value.EXIT_CODE == ExitCode.USAGE

    def test_a_proposal_with_no_item_is_refused(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal()
        before = project.snapshot()

        with pytest.raises(SESpecChangeProposalInvalid) as raised:
            project.check().check(project.TICKET)

        assert raised.value.EXIT_CODE == ExitCode.FAILURE
        assert project.snapshot() == before

    def test_a_proposal_that_is_not_open_is_refused(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(modified={"BR-F4-01": project.modified_text()}, state="merged", merged_at="2026-12-11")

        with pytest.raises(SESpecChangeNotOpen) as raised:
            project.check().check(project.TICKET)

        assert raised.value.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("broken", [False, True])
    def test_spec_check_prints_and_returns_the_same_with_and_without_the_section_specs(
        self, tmp_path: Path, broken: bool
    ) -> None:
        results = []
        for name, change_format in (("without", None), ("with", "delta")):
            (tmp_path / name).mkdir()
            project = ChangeProject(tmp_path / name, change_format)
            if broken:
                project.replace(CheckProject.RULE_TWO, "## Why\n\nFilled in.\n", "## Why\n\n")
            results.append(project.spec_check())

        assert results[0] == results[1]
        assert results[0][0] == (ExitCode.FAILURE if broken else ExitCode.SUCCESS)
        assert (results[0][1] != "") is broken
