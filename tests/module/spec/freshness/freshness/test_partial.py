from __future__ import annotations

from typing import Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.freshness.enums import FreshnessReportFormat
from hscaffold.module.lifecycle.exception import SELifecycleConfigRefused
from hscaffold.module.spec.exception import SESpecFolderMissing
from hscaffold.module.spec.freshness.exception import SESpecFreshnessOptionsInvalid
from tests.module.spec.freshness.freshness.helpers import FreshnessProject


class TestPartial:
    def test_the_screen_option_checks_only_that_screen(self, project: FreshnessProject) -> None:
        # Criterion 12.
        for stem in project.STEMS:
            project.shot(stem, "normal", "desktop", "dark").unlink()
        project.path("s-f6-09-gone", "normal", "desktop").write_text("<html></html>\n", encoding="utf-8")

        code = project.check(FreshnessReportFormat.JSON, screen="S-F6-02")

        assert code == ExitCode.FAILURE
        assert [(item["screen"], item["problem"]) for item in project.findings()] == [("S-F6-02", "missing")]

    def test_the_changed_option_checks_only_the_screens_the_change_touches(self, project: FreshnessProject) -> None:
        # Criterion 12.
        project.shot(project.SECOND, "normal", "desktop", "dark").unlink()
        project.commit()
        page = project.docs / project.FEATURE / "data" / "e-f6-01-contact.md"
        page.write_text(page.read_text(encoding="utf-8") + "\nA new note.\n", encoding="utf-8")

        code = project.check(FreshnessReportFormat.JSON, changed=True, base="HEAD")

        assert code == ExitCode.FAILURE
        assert {item["screen"] for item in project.findings()} == {"S-F6-01"}

    def test_a_change_that_touches_no_screen_leaves_the_gaps_of_the_others_out(self, project: FreshnessProject) -> None:
        # Criterion 12.
        project.shot(project.SECOND, "normal", "desktop", "dark").unlink()
        project.commit()
        (project.root / "notes.txt").write_text("Unrelated.\n", encoding="utf-8")

        code = project.check(changed=True, base="HEAD")

        assert code == ExitCode.SUCCESS
        assert project.output == ""

    def test_the_changed_option_without_a_base_is_refused(self, project: FreshnessProject) -> None:
        # Criterion 12.
        with pytest.raises(SESpecFreshnessOptionsInvalid):
            project.check(changed=True)

    @pytest.mark.parametrize("content", [None, "gui: 3\n"], ids=["missing", "invalid-gui"])
    def test_an_unusable_configuration_is_refused(self, project: FreshnessProject, content: Optional[str]) -> None:
        # Criterion 9.
        config = project.root / "harness.yaml"
        if content is None:
            config.unlink()
        else:
            text = config.read_text(encoding="utf-8")
            config.write_text(text[: text.index("gui:")] + content, encoding="utf-8")

        with pytest.raises(SELifecycleConfigRefused):
            project.check()

    def test_a_missing_specifications_folder_is_refused(self, project: FreshnessProject) -> None:
        with pytest.raises(SESpecFolderMissing):
            project.check(folder="docs/absent")
