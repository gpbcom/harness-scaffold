from __future__ import annotations

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.freshness.enums import FreshnessReportFormat
from tests.module.spec.freshness.freshness.helpers import FreshnessProject


class TestStale:
    def test_a_changed_entity_makes_stale_the_pictures_of_its_screens_and_no_other(
        self, project: FreshnessProject
    ) -> None:
        # Criterion 3.
        page = project.docs / project.FEATURE / "data" / "e-f6-01-contact.md"
        page.write_text(page.read_text(encoding="utf-8") + "| `phone` | Text | No | | |\n", encoding="utf-8")

        code = project.check(FreshnessReportFormat.JSON)

        findings = project.findings()
        shots = [item for item in findings if item["check"] == "screenshot"]
        assert code == ExitCode.FAILURE
        assert {item["screen"] for item in findings} == {"S-F6-01"}
        assert {item["problem"] for item in findings} == {"stale"}
        assert len(shots) == len(project.STATES) * len(project.DEVICES) * len(project.THEMES)

    @pytest.mark.parametrize("content", [None, "not json"], ids=["missing", "unreadable"])
    def test_an_unusable_manifest_makes_every_screenshot_stale_and_is_named(
        self, project: FreshnessProject, content: str
    ) -> None:
        # Criterion 8.
        manifest = project.manifest()
        if content is None:
            manifest.unlink()
        else:
            manifest.write_text(content, encoding="utf-8")
        name = manifest.relative_to(project.root).as_posix()

        code = project.check(FreshnessReportFormat.JSON)

        findings = project.findings()
        shots = [item for item in findings if item["check"] == "screenshot"]
        assert code == ExitCode.FAILURE
        assert [item["path"] for item in findings if item["check"] == "manifest"] == [name]
        assert {item["problem"] for item in shots} == {"stale"}
        assert len(shots) == len(project.names())

    def test_the_text_report_names_the_missing_manifest(self, project: FreshnessProject) -> None:
        # Criterion 8.
        project.manifest().unlink()

        code = project.check()

        assert code == ExitCode.FAILURE
        assert "gui-manifest.json" in project.output
