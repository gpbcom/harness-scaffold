from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.check.structure.release.release import SpecReleaseCheck
from hscaffold.module.spec.exception import SESpecPageUnreadable
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.spec.check.helpers import CheckProject
from tests.module.spec.check.release.helpers import (
    PAGE,
    PHASES_FOLDER,
    TWO_RELEASES,
    UNKNOWN_STEP,
    UNTIL_FIXED,
    a_project,
    tag_repository,
)


class TestSpecReleaseCheck:
    def check(self, project: CheckProject) -> List[SpecFinding]:
        config = HarnessConfigFile().load(project.root / "harness.yaml")
        check = SpecReleaseCheck(project.root, config, CheckProject.FOLDER)
        return check.check(SpecTree(project.docs))

    def test_the_check_is_named_releases(self) -> None:
        assert SpecReleaseCheck.NAME == SpecCheckName.RELEASES

    def test_a_project_with_no_page_has_no_finding_and_needs_no_repository_or_roadmap(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        assert self.check(project) == []

    def test_a_valid_page_of_two_releases_has_no_finding(self, tmp_path: Path) -> None:
        assert self.check(a_project(tmp_path, TWO_RELEASES)) == []

    def test_a_step_the_roadmap_does_not_hold_is_named_on_the_releases_page(self, tmp_path: Path) -> None:
        project = a_project(tmp_path, UNKNOWN_STEP)

        findings = self.check(project)

        assert [(item.page, item.line, item.check) for item in findings] == [
            (PAGE, project.line_of(PAGE, "| 1.1.0"), SpecCheckName.RELEASES)
        ]
        assert "P7" in findings[0].message
        assert findings[0].message.endswith(UNTIL_FIXED)

    def test_outside_a_repository_the_tags_count_as_none(self, tmp_path: Path) -> None:
        project = a_project(tmp_path, ("| 1.0.0 | First | P1 | none |",))

        assert not (project.root / ".git").exists()
        assert self.check(project) == []

    def test_the_local_tags_of_a_repository_are_judged(self, tmp_path: Path) -> None:
        project = a_project(tmp_path, ("| 1.0.0 | First | P1 | none |",))
        tag_repository(project.root, "v2.0.0")

        findings = self.check(project)

        assert [item.check for item in findings] == [SpecCheckName.RELEASES]
        assert "v2.0.0" in findings[0].message

    def test_a_project_with_no_roadmap_knows_no_id(self, tmp_path: Path) -> None:
        project = a_project(tmp_path, ("| 1.0.0 | First | P1 | none |",))
        for path in project.path(PHASES_FOLDER).glob("*.md"):
            path.unlink()

        findings = self.check(project)

        assert len(findings) == 1
        assert "P1" in findings[0].message

    def test_a_page_outside_the_specifications_folder_is_named_from_the_root(self, tmp_path: Path) -> None:
        project = a_project(tmp_path, None)
        (project.root / "docs" / "plan.md").write_text(
            "| Version | Name | Reached when | Artefacts |\n| --- | --- | --- | --- |\n| 1.0.0 | First | P7 | none |\n",
            encoding="utf-8",
        )
        config = project.root / "harness.yaml"
        config.write_text(
            config.read_text(encoding="utf-8") + "release:\n  definitions-file: docs/plan.md\n", encoding="utf-8"
        )

        assert [item.page for item in self.check(project)] == ["docs/plan.md"]

    def test_a_page_that_is_not_utf_8_is_refused(self, tmp_path: Path) -> None:
        project = a_project(tmp_path, TWO_RELEASES)
        project.path(PAGE).write_bytes(b"\xff\xfe not text\n")

        with pytest.raises(SESpecPageUnreadable):
            self.check(project)
