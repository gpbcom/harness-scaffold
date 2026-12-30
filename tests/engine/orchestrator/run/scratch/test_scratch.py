from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.scratch.exception import SEScratchFolderError
from hscaffold.engine.orchestrator.run.scratch.scratch import ScratchFolder


class TestScratchFolder:
    def test_the_path_is_the_tmp_sibling_of_the_folder_it_is_beside(self, tmp_path: Path) -> None:
        assert ScratchFolder(tmp_path / "tree").path == tmp_path / "tree.tmp"

    def test_a_dot_in_the_name_is_kept(self, tmp_path: Path) -> None:
        assert ScratchFolder(tmp_path / "T9.53").path == tmp_path / "T9.53.tmp"

    def test_with_a_run_the_path_is_the_child_of_the_tmp_sibling_named_after_it(self, tmp_path: Path) -> None:
        assert ScratchFolder(tmp_path / "tree", run="K01-a").path == tmp_path / "tree.tmp" / "K01-a"

    @pytest.mark.parametrize("run", [None, "K01-a"])
    def test_nothing_is_created_on_construction(self, tmp_path: Path, run: Optional[str]) -> None:
        ScratchFolder(tmp_path / "tree", run=run)
        assert list(tmp_path.iterdir()) == []

    @pytest.mark.parametrize("run", [None, "K01-a"])
    def test_create_makes_the_folder_and_returns_it(self, tmp_path: Path, run: Optional[str]) -> None:
        scratch = ScratchFolder(tmp_path / "tree", run=run)
        assert scratch.create() == scratch.path
        assert scratch.path.is_dir()

    @pytest.mark.parametrize("run", [None, "K01-a"])
    def test_create_on_an_existing_folder_is_no_error(self, tmp_path: Path, run: Optional[str]) -> None:
        scratch = ScratchFolder(tmp_path / "tree", run=run)
        scratch.path.mkdir(parents=True)
        assert scratch.create() == scratch.path
        assert scratch.path.is_dir()

    def test_create_makes_the_missing_parents(self, tmp_path: Path) -> None:
        scratch = ScratchFolder(tmp_path / "absent" / "tree")
        scratch.create()
        assert scratch.path.is_dir()

    @pytest.mark.parametrize("variable", ["TEMP", "TMP", "TMPDIR"])
    def test_apply_sets_each_temporary_variable_to_the_folder(self, tmp_path: Path, variable: str) -> None:
        scratch = ScratchFolder(tmp_path / "tree")
        environment: Dict[str, str] = {}
        scratch.apply(environment)
        assert environment[variable] == str(scratch.path)

    def test_apply_overrides_a_session_folder_and_keeps_the_other_variables(self, tmp_path: Path) -> None:
        scratch = ScratchFolder(tmp_path / "tree")
        session = str(tmp_path / "session")
        environment = {"TEMP": session, "TMP": session, "TMPDIR": session, "OTHER": "kept"}
        scratch.apply(environment)
        folder = str(scratch.path)
        assert environment == {"TEMP": folder, "TMP": folder, "TMPDIR": folder, "OTHER": "kept"}

    @pytest.mark.parametrize("run", [None, "K01-a"])
    def test_remove_deletes_the_folder_it_made_with_its_content(self, tmp_path: Path, run: Optional[str]) -> None:
        scratch = ScratchFolder(tmp_path / "tree", run=run)
        nested = scratch.create() / "nested"
        nested.mkdir()
        (nested / "file.txt").write_text("content", encoding="utf-8")
        scratch.remove()
        assert not scratch.path.exists()

    @pytest.mark.parametrize("run", [None, "K01-a"])
    def test_remove_does_nothing_when_nothing_was_made(self, tmp_path: Path, run: Optional[str]) -> None:
        ScratchFolder(tmp_path / "tree", run=run).remove()
        assert list(tmp_path.iterdir()) == []

    @pytest.mark.parametrize("run", [None, "K01-a"])
    def test_remove_does_nothing_when_the_folder_it_made_is_missing(self, tmp_path: Path, run: Optional[str]) -> None:
        scratch = ScratchFolder(tmp_path / "tree", run=run)
        scratch.create().rmdir()
        scratch.remove()
        assert not scratch.path.exists()

    @pytest.mark.parametrize("run", [None, "K01-a"])
    @pytest.mark.parametrize("created", [False, True])
    def test_remove_leaves_a_folder_it_did_not_make_and_its_content(
        self, tmp_path: Path, run: Optional[str], created: bool
    ) -> None:
        scratch = ScratchFolder(tmp_path / "tree", run=run)
        scratch.path.mkdir(parents=True)
        kept = scratch.path / "file.txt"
        kept.write_text("content", encoding="utf-8")
        if created:
            scratch.create()
        scratch.remove()
        assert kept.read_text(encoding="utf-8") == "content"

    def test_remove_also_deletes_the_empty_shared_folder_it_made(self, tmp_path: Path) -> None:
        scratch = ScratchFolder(tmp_path / "tree", run="K01-a")
        scratch.create()
        scratch.remove()
        assert list(tmp_path.iterdir()) == []

    def test_remove_leaves_a_shared_folder_that_existed_before(self, tmp_path: Path) -> None:
        shared = tmp_path / "tree.tmp"
        shared.mkdir()
        scratch = ScratchFolder(tmp_path / "tree", run="K01-a")
        scratch.create()
        scratch.remove()
        assert shared.is_dir()
        assert list(shared.iterdir()) == []

    def test_remove_leaves_a_shared_folder_it_made_that_holds_content(self, tmp_path: Path) -> None:
        scratch = ScratchFolder(tmp_path / "tree", run="K01-a")
        scratch.create()
        other = tmp_path / "tree.tmp" / "file.txt"
        other.write_text("content", encoding="utf-8")
        scratch.remove()
        assert not scratch.path.exists()
        assert other.read_text(encoding="utf-8") == "content"

    def test_removing_one_run_leaves_the_folder_of_another_and_its_content(self, tmp_path: Path) -> None:
        first = ScratchFolder(tmp_path / "tree", run="K01-a")
        second = ScratchFolder(tmp_path / "tree", run="K02-b")
        first.create()
        kept = second.create() / "file.txt"
        kept.write_text("content", encoding="utf-8")
        first.remove()
        assert not first.path.exists()
        assert kept.read_text(encoding="utf-8") == "content"

    def test_create_under_a_path_that_is_a_file_is_refused(self, tmp_path: Path) -> None:
        blocker = tmp_path / "file"
        blocker.write_text("content", encoding="utf-8")
        with pytest.raises(SEScratchFolderError):
            ScratchFolder(blocker / "tree").create()
