from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.lifecycle.exception import SELifecycleConfigRefused
from hscaffold.module.spec.exception import SESpecFolderInvalid, SESpecModuleOff
from hscaffold.module.spec.flow import SpecFlow
from tests.module.spec.check.helpers import CheckProject


class TestSpecFlow:
    def _flow(self, project: CheckProject, folder: Optional[str] = None) -> SpecFlow:
        return SpecFlow(project.roots(), folder=folder)

    def test_the_folder_is_docs_specs_by_default(self, tmp_path: Path) -> None:
        flow = self._flow(CheckProject(tmp_path))

        assert SpecFlow.DEFAULT_FOLDER == "docs/specs"
        assert SpecFlow.MODULE_KEY == "modules.specs"
        assert flow.folder == "docs/specs"
        assert flow.root == tmp_path / "project"

    def test_the_folder_given_is_kept(self, tmp_path: Path) -> None:
        assert self._flow(CheckProject(tmp_path), "notes/specs").folder == "notes/specs"

    @pytest.mark.parametrize(
        ("given", "expected"),
        [
            ("docs/specs", "docs/specs"),
            ("docs/specs/", "docs/specs"),
            ("docs\\specs", "docs/specs"),
            ("docs\\specs\\", "docs/specs"),
            ("docs//", "docs"),
            ("specs", "specs"),
        ],
    )
    def test_a_folder_is_normalised_to_slashes_with_no_trailing_slash(
        self, tmp_path: Path, given: str, expected: str
    ) -> None:
        flow = self._flow(CheckProject(tmp_path))

        assert flow._normalised_folder(given) == expected

    @pytest.mark.parametrize(
        "given", ["", "   ", "/", "/etc/specs", "C:/specs", "C:\\specs", ".", "..", "../specs", "docs/../x", "a/./b"]
    )
    def test_a_folder_that_is_empty_absolute_or_leaves_the_project_is_refused(self, tmp_path: Path, given: str) -> None:
        flow = self._flow(CheckProject(tmp_path))

        with pytest.raises(SESpecFolderInvalid) as raised:
            flow._normalised_folder(given)

        assert raised.value.EXIT_CODE == ExitCode.USAGE

    def test_a_project_with_the_module_on_gives_its_configuration(self, tmp_path: Path) -> None:
        config = self._flow(CheckProject(tmp_path))._spec_config()

        assert config.modules.specs is True

    def test_a_project_with_the_specs_module_off_is_refused_with_exit_code_1(self, tmp_path: Path) -> None:
        flow = self._flow(CheckProject(tmp_path, specs=False))

        with pytest.raises(SESpecModuleOff) as raised:
            flow._spec_config()

        assert raised.value.EXIT_CODE == ExitCode.FAILURE
        assert "modules.specs" in raised.value.cause

    def test_a_project_with_no_harness_yaml_is_refused(self, tmp_path: Path) -> None:
        flow = self._flow(CheckProject(tmp_path, with_config=False))

        with pytest.raises(SELifecycleConfigRefused):
            flow._spec_config()
