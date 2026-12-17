from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileUnwritable
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.lifecycle.exception import SELifecycleConfigRefused
from hscaffold.module.spec.exception import (
    SESpecContentsUnparsable,
    SESpecKindUnknown,
    SESpecModuleOff,
    SESpecOwnerFolderMissing,
    SESpecOwnerInvalid,
    SESpecPageRequestInvalid,
)
from tests.module.spec.page.creation.helpers import CreationProject


class TestRefusal:
    def test_an_unknown_kind_creates_nothing_lists_the_kinds_and_exits_2(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        before = project.snapshot()

        with pytest.raises(SESpecKindUnknown) as refused:
            project.flow().new("zz", "F4", "X", None)

        message = f"{refused.value.cause}\n{refused.value.action}"
        assert all(kind in message for kind in ("uc", "fl", "br", "req", "q"))
        assert "zz" in message
        assert SESpecKindUnknown.EXIT_CODE == ExitCode.USAGE
        assert int(refused.value.exit_code) == 2
        assert project.snapshot() == before

    def test_an_owner_with_no_folder_names_the_folder_expected_and_creates_none(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        before = project.snapshot()

        with pytest.raises(SESpecOwnerFolderMissing) as refused:
            project.flow().new("br", "F9", "X", None)

        assert "docs/specs/02-functional/f09-<name>/business-rules" in refused.value.cause
        assert not list((project.docs / "02-functional").glob("f09*"))
        assert project.snapshot() == before

    @pytest.mark.parametrize(
        ("kind", "owner"),
        [("br", None), ("d", "F4"), ("br", "T01"), ("req", "F4"), ("br", "X4"), ("br", "F04")],
    )
    def test_an_owner_that_does_not_fit_the_kind_is_refused(
        self, tmp_path: Path, kind: str, owner: Optional[str]
    ) -> None:
        project = CreationProject(tmp_path)
        before = project.snapshot()

        with pytest.raises(SESpecOwnerInvalid):
            project.flow().new(kind, owner, "X", None)

        assert project.snapshot() == before

    def test_a_directory_in_place_of_ids_md_makes_the_write_fail_and_takes_no_id(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        blocker = project.rules / "ids.md"
        blocker.mkdir()
        before = project.snapshot()

        with pytest.raises(SETextFileUnwritable):
            project.flow().new("br", "F4", "Copies are masked", None)

        assert project.snapshot() == before
        blocker.rmdir()
        assert (
            project.flow().create_all([SpecPageRequest(kind="br", owner="F4", title="Copies are masked")])[0][0]
            == "BR-F4-08"
        )

    def test_a_readme_with_no_contents_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        (project.rules / "README.md").write_text("# 📏 Business rules\n\nNo table here.\n", encoding="utf-8")
        before = project.snapshot()

        with pytest.raises(SESpecContentsUnparsable) as refused:
            project.flow().new("br", "F4", "X", None)

        assert "Contents" in f"{refused.value.cause}\n{refused.value.action}"
        assert project.snapshot() == before

    def test_a_missing_folder_readme_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        (project.rules / "README.md").unlink()
        before = project.snapshot()

        with pytest.raises(SESpecContentsUnparsable):
            project.flow().new("br", "F4", "X", None)

        assert project.snapshot() == before

    def test_a_project_with_the_specs_module_off_is_refused(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path, specs=False)
        before = project.snapshot()

        with pytest.raises(SESpecModuleOff):
            project.flow().new("br", "F4", "X", None)

        assert project.snapshot() == before

    def test_a_project_with_no_harness_yaml_is_refused(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path, with_config=False)
        before = project.snapshot()

        with pytest.raises(SELifecycleConfigRefused):
            project.flow().new("br", "F4", "X", None)

        assert project.snapshot() == before

    @pytest.mark.parametrize(
        ("kind", "owner", "title", "batch"),
        [
            ("br", "F4", None, None),
            (None, None, None, None),
            ("br", "F4", "X", "batch.json"),
            (None, None, "X", "batch.json"),
        ],
    )
    def test_a_request_with_no_title_or_a_batch_beside_a_kind_is_refused(
        self, tmp_path: Path, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]
    ) -> None:
        project = CreationProject(tmp_path)
        project.write("batch.json", '[{"kind": "br", "owner": "F4", "title": "From a batch"}]')
        before = project.snapshot()

        with pytest.raises(SESpecPageRequestInvalid) as refused:
            project.flow().new(kind, owner, title, batch)

        assert int(refused.value.exit_code) == 2
        assert project.snapshot() == before
