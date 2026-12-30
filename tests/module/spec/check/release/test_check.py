from __future__ import annotations

from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from tests.module.spec.check.release.helpers import (
    PAGE,
    ROADMAP_FOLDER,
    TWO_RELEASES,
    UNKNOWN_STEP,
    UNTIL_FIXED,
    a_project,
)


class TestSpecCheck:
    def test_a_sample_with_two_releases_prints_nothing_and_succeeds(self, tmp_path: Path) -> None:
        assert a_project(tmp_path, TWO_RELEASES).run() == (ExitCode.SUCCESS, "")

    def test_a_step_the_roadmap_does_not_hold_fails_with_its_page_line_and_id(self, tmp_path: Path) -> None:
        project = a_project(tmp_path, UNKNOWN_STEP)

        code, output = project.run()

        assert code == ExitCode.FAILURE
        findings = project.findings(output)
        assert [(page, line, check) for page, line, check, _ in findings] == [
            (PAGE, project.line_of(PAGE, "| 1.1.0"), "releases")
        ]
        assert "P7" in findings[0][3]
        assert findings[0][3].endswith(UNTIL_FIXED)

    def test_windows_line_ends_give_the_same_output_and_exit_code(self, tmp_path: Path) -> None:
        unix = a_project(tmp_path / "unix", UNKNOWN_STEP)
        windows = a_project(tmp_path / "windows", UNKNOWN_STEP)
        windows.path(PAGE).write_bytes(unix.path(PAGE).read_bytes().replace(b"\n", b"\r\n"))

        code, output = windows.run()

        assert (code, output) == unix.run()
        assert code == ExitCode.FAILURE
        assert [check for _, _, check, _ in windows.findings(output)] == ["releases"]

    def test_a_project_with_no_releases_page_prints_nothing_and_succeeds(self, tmp_path: Path) -> None:
        assert a_project(tmp_path, None).run() == (ExitCode.SUCCESS, "")

    def test_a_configured_releases_page_needs_no_id_in_its_name(self, tmp_path: Path) -> None:
        project = a_project(tmp_path, TWO_RELEASES, page=f"{ROADMAP_FOLDER}/plan.md", configured=True)

        assert project.run() == (ExitCode.SUCCESS, "")
