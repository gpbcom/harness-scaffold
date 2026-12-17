from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.module.setup.check.folder.folder import FolderCheck
from hscaffold.module.setup.exception import SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError


def snapshot(folder: Path) -> List[str]:
    return sorted(str(path.relative_to(folder)) for path in folder.rglob("*"))


class TestFolderCheck:
    def test_a_folder_that_does_not_exist_is_accepted(self, tmp_path: Path) -> None:
        folder = tmp_path / "new"
        result = FolderCheck().check(folder)
        assert result.name == "Folder"
        assert result.status == CheckStatus.OK
        assert str(folder) in result.detail
        assert not folder.exists()

    def test_an_empty_folder_is_accepted(self, tmp_path: Path) -> None:
        result = FolderCheck().check(tmp_path)
        assert result.status == CheckStatus.OK
        assert str(tmp_path) in result.detail

    @pytest.mark.parametrize("name", sorted(FolderCheck.IGNORED_NAMES | FolderCheck.INTERVIEW_NAMES))
    def test_a_folder_holding_only_an_ignored_or_interview_entry_is_accepted(self, tmp_path: Path, name: str) -> None:
        (tmp_path / name).write_text("x", encoding="utf-8")
        assert FolderCheck().check(tmp_path).status == CheckStatus.OK

    def test_a_folder_holding_a_git_repository_is_accepted(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        (tmp_path / ".git" / "HEAD").write_text("ref", encoding="utf-8")
        assert FolderCheck().check(tmp_path).status == CheckStatus.OK

    def test_the_interview_files_together_are_accepted(self, tmp_path: Path) -> None:
        (tmp_path / "INTERVIEW.md").write_text("x", encoding="utf-8")
        (tmp_path / "harness.yaml").write_text("x", encoding="utf-8")
        assert FolderCheck().check(tmp_path).status == CheckStatus.OK

    def test_a_docs_folder_holding_only_the_interview_record_is_accepted(self, tmp_path: Path) -> None:
        (tmp_path / "docs").mkdir()
        (tmp_path / "docs" / "INTERVIEW.md").write_text("x", encoding="utf-8")
        assert FolderCheck().check(tmp_path).status == CheckStatus.OK

    def test_a_docs_folder_holding_another_file_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "docs").mkdir()
        (tmp_path / "docs" / "INTERVIEW.md").write_text("x", encoding="utf-8")
        (tmp_path / "docs" / "notes.md").write_text("x", encoding="utf-8")
        with pytest.raises(SESetupFolderHoldsProjectError) as caught:
            FolderCheck().check(tmp_path)
        assert "docs" in caught.value.cause

    def test_a_manifest_of_a_finished_setup_is_refused_with_upgrade(self, tmp_path: Path) -> None:
        manifest = tmp_path / ManifestFile.FOLDER_NAME / ManifestFile.FILE_NAME
        manifest.parent.mkdir()
        manifest.write_text("{}", encoding="utf-8")
        with pytest.raises(SESetupFolderAlreadySetUpError) as caught:
            FolderCheck().check(tmp_path)
        assert "hscaffold upgrade" in caught.value.action

    @pytest.mark.parametrize("name", ["pyproject.toml", "package.json", "main.py", "README.md"])
    def test_a_folder_holding_a_project_file_is_refused_with_adopt(self, tmp_path: Path, name: str) -> None:
        (tmp_path / name).write_text("x", encoding="utf-8")
        with pytest.raises(SESetupFolderHoldsProjectError) as caught:
            FolderCheck().check(tmp_path)
        assert str(tmp_path) in caught.value.cause
        assert name in caught.value.cause
        assert "hscaffold adopt" in caught.value.action

    def test_the_first_entry_in_sorted_order_is_named(self, tmp_path: Path) -> None:
        for name in ("zeta.py", "beta.py", "harness.yaml", ".git"):
            (tmp_path / name).write_text("x", encoding="utf-8")
        with pytest.raises(SESetupFolderHoldsProjectError) as caught:
            FolderCheck().check(tmp_path)
        assert "beta.py" in caught.value.cause
        assert "zeta.py" not in caught.value.cause

    def test_the_check_writes_nothing(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        (tmp_path / "harness.yaml").write_text("x", encoding="utf-8")
        before = snapshot(tmp_path)
        FolderCheck().check(tmp_path)
        assert snapshot(tmp_path) == before
