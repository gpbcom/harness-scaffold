from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.freshness.enums import FreshnessReportFormat
from tests.module.spec.freshness.freshness.helpers import FreshnessProject


class TestClean:
    def test_a_complete_and_fresh_project_prints_nothing_and_exits_with_success(
        self, project: FreshnessProject
    ) -> None:
        # Criterion 5.
        before = project.tree()

        code = project.check()

        assert code == ExitCode.SUCCESS
        assert project.output == ""
        assert project.tree() == before

    @pytest.mark.parametrize(
        ("gap", "expected"), [(False, ExitCode.SUCCESS), (True, ExitCode.FAILURE)], ids=["clean", "gap"]
    )
    def test_a_copy_with_other_file_times_gives_the_same_result(
        self, project: FreshnessProject, tmp_path: Path, gap: bool, expected: ExitCode
    ) -> None:
        # Criterion 4.
        if gap:
            project.shot(project.FIRST, "normal", "desktop", "dark").unlink()
        before = project.tree()
        first = project.check(FreshnessReportFormat.JSON)
        report = project.output
        clone = tmp_path / "clone"
        shutil.copytree(project.root, clone)
        for index, path in enumerate(sorted(path for path in clone.rglob("*") if path.is_file())):
            os.utime(path, (1_000_000 + index, 1_000_000 + index))

        second = project.check(FreshnessReportFormat.JSON, root=clone)

        assert first == second == expected
        assert project.output == report
        assert project.tree() == before

    @pytest.mark.parametrize(("gui", "interface"), [(False, True), (True, False)], ids=["no-gui", "no-interface"])
    def test_a_project_with_no_declared_interface_is_off_and_left_unchanged(
        self, tmp_path: Path, gui: bool, interface: bool
    ) -> None:
        # Criterion 6.
        project = FreshnessProject(tmp_path, gui=gui, interface=interface)
        before = project.tree()

        code = project.check()

        assert code == ExitCode.SUCCESS
        assert project.output.strip() == "No graphical interface declared: nothing to check."
        assert project.tree() == before

    def test_an_orphaned_picture_is_only_a_note(self, project: FreshnessProject) -> None:
        # Criterion 10.
        mockup = project.path("s-f6-09-gone", "normal", "desktop")
        mockup.write_text("<html></html>\n", encoding="utf-8")
        shot = project.shot("s-f6-09-gone", "normal", "desktop", "light")
        shot.write_bytes(project.shot(project.FIRST, "normal", "desktop", "light").read_bytes())
        before = project.tree()

        code = project.check()

        lines = project.output.splitlines()
        assert code == ExitCode.SUCCESS
        assert len(lines) == 2
        assert all(line.startswith("NOTE") and "orphaned" in line for line in lines)
        assert project.tree() == before

    def test_a_native_desktop_screen_is_only_a_note(self, tmp_path: Path) -> None:
        # Criterion 10.
        project = FreshnessProject(tmp_path, kind="desktop")
        before = project.tree()

        code = project.check()

        lines = project.output.splitlines()
        assert code == ExitCode.SUCCESS
        assert len(lines) == len(project.names())
        assert all(line.startswith("NOTE") and "not-captured" in line for line in lines)
        assert project.tree() == before
