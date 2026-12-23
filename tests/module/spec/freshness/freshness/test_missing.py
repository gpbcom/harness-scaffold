from __future__ import annotations

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.freshness.enums import FreshnessReportFormat
from tests.module.spec.freshness.freshness.helpers import FreshnessProject


class TestMissing:
    def test_a_state_with_no_mock_up_is_named_with_its_screen(self, project: FreshnessProject) -> None:
        # Criterion 1.
        for device in project.DEVICES:
            project.path(project.FIRST, "error", device).unlink()

        code = project.check(FreshnessReportFormat.JSON)

        missing = [item for item in project.findings() if item["check"] == "mock-up"]
        assert code == ExitCode.FAILURE
        assert {(item["screen"], item["state"], item["problem"]) for item in missing} == {
            ("S-F6-01", "error", "missing")
        }
        assert sorted(str(item["device"]) for item in missing) == ["desktop", "mobile"]

    def test_the_text_report_names_the_screen_and_the_state_with_no_mock_up(self, project: FreshnessProject) -> None:
        # Criterion 1.
        project.path(project.FIRST, "error", "desktop").unlink()

        code = project.check()

        assert code == ExitCode.FAILURE
        assert any("S-F6-01" in line and "state error" in line for line in project.output.splitlines())
        assert "S-F6-02" not in project.output

    def test_a_missing_dark_screenshot_names_screen_state_device_and_theme(self, project: FreshnessProject) -> None:
        # Criterion 2.
        project.shot(project.FIRST, "normal", "mobile", "dark").unlink()

        code = project.check(FreshnessReportFormat.JSON)

        found = [
            (item["screen"], item["state"], item["device"], item["theme"], item["check"], item["problem"])
            for item in project.findings()
        ]
        assert code == ExitCode.FAILURE
        assert found == [("S-F6-01", "normal", "mobile", "dark", "screenshot", "missing")]

    def test_a_state_marked_none_asks_for_no_mock_up(self, project: FreshnessProject) -> None:
        # Criterion 7.
        project.write_screen(project.FIRST, "U01", "u01-alex", images={"error": "none: shown by the shell"})
        project.freshen()

        code = project.check()

        assert not project.path(project.FIRST, "error", "desktop").exists()
        assert code == ExitCode.SUCCESS
        assert project.output == ""

    def test_a_missing_mock_up_gives_itself_and_its_missing_screenshots_once_each(
        self, project: FreshnessProject
    ) -> None:
        # Flow 8a of UC-F10-05.
        project.path(project.FIRST, "empty", "desktop").unlink()
        for theme in project.THEMES:
            project.shot(project.FIRST, "empty", "desktop", theme).unlink()

        code = project.check(FreshnessReportFormat.JSON)

        found = [(item["check"], item["problem"], item["theme"]) for item in project.findings()]
        assert code == ExitCode.FAILURE
        assert sorted(found, key=str) == sorted(
            [("mock-up", "missing", None), ("screenshot", "missing", "dark"), ("screenshot", "missing", "light")],
            key=str,
        )
        assert {(item["screen"], item["state"], item["device"]) for item in project.findings()} == {
            ("S-F6-01", "empty", "desktop")
        }

    def test_a_screen_page_with_no_states_section_is_a_finding_of_the_page(self, project: FreshnessProject) -> None:
        # Flow 3a of UC-F10-05.
        page = project.write_screen(project.SECOND, "U02", "u02-sam", states=False)
        project.freshen()

        code = project.check(FreshnessReportFormat.JSON)

        findings = project.findings()
        assert code == ExitCode.FAILURE
        assert [(item["check"], item["problem"], item["status"]) for item in findings] == [("page", "invalid", "fail")]
        assert findings[0]["path"] == page.relative_to(project.root).as_posix()
        assert "## States" in str(findings[0]["message"])

    @pytest.mark.parametrize("field", ["screen", "state", "device", "theme", "check", "message"])
    def test_a_json_finding_has_the_field(self, project: FreshnessProject, field: str) -> None:
        # Criterion 11.
        project.shot(project.FIRST, "normal", "desktop", "dark").unlink()

        project.check(FreshnessReportFormat.JSON)

        assert project.findings()[0][field]

    def test_the_json_report_exits_like_the_text_report(self, project: FreshnessProject) -> None:
        # Criterion 11.
        project.shot(project.FIRST, "normal", "desktop", "dark").unlink()

        text = project.check(FreshnessReportFormat.TEXT)
        lines = project.output.splitlines()
        machine = project.check(FreshnessReportFormat.JSON)

        assert text == machine == ExitCode.FAILURE
        assert len(lines) == len(project.findings()) == 1
