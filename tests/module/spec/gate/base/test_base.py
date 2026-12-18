from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.git.process.process import GitProcess
from hscaffold.module.spec.exception import SESpecBaseUnreadable
from hscaffold.module.spec.gate.base.base import SpecGateBase


class TestSpecGateBase:
    def _git(self, root: Path, *arguments: str) -> str:
        return asyncio.run(GitProcess().call(list(arguments), root)).strip()

    def _repository(self, tmp_path: Path) -> Path:
        root = tmp_path / "repository"
        root.mkdir()
        self._git(root, "init", "-b", "develop")
        self._git(root, "config", "user.name", "Tester")
        self._git(root, "config", "user.email", "tester@example.com")
        self._git(root, "config", "commit.gpgsign", "false")
        (root / "kept.txt").write_text("kept\n", encoding="utf-8")
        (root / "gone.txt").write_text("gone\n", encoding="utf-8")
        (root / "moved.txt").write_text("moved\n", encoding="utf-8")
        self._git(root, "add", "-A")
        self._git(root, "commit", "-m", "base")
        return root

    def _commit(self, root: Path, message: str) -> None:
        self._git(root, "add", "-A")
        self._git(root, "commit", "-m", message)

    def _resolve(self, base: SpecGateBase, reference: str) -> str:
        return asyncio.run(base.resolve(reference))

    def _changed(self, base: SpecGateBase, commit: str) -> List[str]:
        return asyncio.run(base.changed(commit))

    def test_the_base_is_the_commit_where_head_left_the_reference(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        start = self._git(root, "rev-parse", "HEAD")
        self._git(root, "checkout", "-b", "feature")
        (root / "feature.txt").write_text("feature\n", encoding="utf-8")
        self._commit(root, "feature")
        self._git(root, "checkout", "develop")
        (root / "later.txt").write_text("later\n", encoding="utf-8")
        self._commit(root, "later")
        self._git(root, "checkout", "feature")

        assert self._resolve(SpecGateBase(root), "develop") == start

    @pytest.mark.parametrize("reference", ["no-such-branch", "origin/develop", "0123456789abcdef"])
    def test_an_unknown_reference_is_refused_and_named(self, tmp_path: Path, reference: str) -> None:
        root = self._repository(tmp_path)

        with pytest.raises(SESpecBaseUnreadable) as caught:
            self._resolve(SpecGateBase(root), reference)

        assert reference in str(caught.value)

    def test_a_folder_that_is_no_repository_is_refused_and_the_base_named(self, tmp_path: Path) -> None:
        root = tmp_path / "plain"
        root.mkdir()

        with pytest.raises(SESpecBaseUnreadable) as caught:
            self._resolve(SpecGateBase(root), "develop")

        assert "develop" in str(caught.value)

    def test_a_repository_with_no_commit_is_refused_and_the_base_named(self, tmp_path: Path) -> None:
        root = tmp_path / "empty"
        root.mkdir()
        self._git(root, "init", "-b", "develop")

        with pytest.raises(SESpecBaseUnreadable) as caught:
            self._resolve(SpecGateBase(root), "develop")

        assert "develop" in str(caught.value)

    def test_the_exit_code_of_an_unreadable_base_is_a_usage_error(self) -> None:
        assert SESpecBaseUnreadable.EXIT_CODE == 2

    def test_a_clean_tree_has_no_changed_file(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        base = SpecGateBase(root)

        assert self._changed(base, self._resolve(base, "develop")) == []

    def test_committed_staged_unstaged_and_untracked_files_are_changed_and_sorted(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        base = SpecGateBase(root)
        commit = self._resolve(base, "develop")
        self._git(root, "checkout", "-b", "feature")
        (root / "src").mkdir()
        (root / "src" / "committed.py").write_text("x = 1\n", encoding="utf-8")
        self._commit(root, "committed")
        (root / "staged.py").write_text("x = 2\n", encoding="utf-8")
        self._git(root, "add", "staged.py")
        (root / "kept.txt").write_text("changed\n", encoding="utf-8")
        (root / "a-untracked.py").write_text("x = 3\n", encoding="utf-8")

        assert self._changed(base, commit) == ["a-untracked.py", "kept.txt", "src/committed.py", "staged.py"]

    def test_a_deleted_file_is_left_out(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        base = SpecGateBase(root)
        commit = self._resolve(base, "develop")
        (root / "gone.txt").unlink()

        assert self._changed(base, commit) == []

    def test_a_moved_file_is_listed_under_its_new_name_only(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        base = SpecGateBase(root)
        commit = self._resolve(base, "develop")
        (root / "api").mkdir()
        self._git(root, "mv", "moved.txt", "api/moved.txt")

        assert self._changed(base, commit) == ["api/moved.txt"]

    def test_file_names_with_spaces_and_accents_are_kept_whole(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        base = SpecGateBase(root)
        commit = self._resolve(base, "develop")
        (root / "my file é.py").write_text("x = 1\n", encoding="utf-8")
        (root / "dossier été").mkdir()
        (root / "dossier été" / "à la carte.py").write_text("x = 2\n", encoding="utf-8")

        assert self._changed(base, commit) == ["dossier été/à la carte.py", "my file é.py"]

    def test_the_text_of_a_file_at_the_base_is_given(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        base = SpecGateBase(root)
        commit = self._resolve(base, "develop")
        (root / "kept.txt").write_text("changed\n", encoding="utf-8")

        assert asyncio.run(base.text(commit, "kept.txt")) == "kept\n"

    def test_the_text_of_a_file_absent_at_the_base_is_none(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        base = SpecGateBase(root)
        commit = self._resolve(base, "develop")
        (root / "new.txt").write_text("new\n", encoding="utf-8")

        assert asyncio.run(base.text(commit, "new.txt")) is None

    def test_the_text_of_a_file_with_spaces_and_accents_is_given(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        (root / "mon fichier é.txt").write_text("bonjour é\n", encoding="utf-8")
        self._commit(root, "accents")
        base = SpecGateBase(root)
        commit = self._git(root, "rev-parse", "HEAD")

        assert asyncio.run(base.text(commit, "mon fichier é.txt")) == "bonjour é\n"

    def test_the_text_at_a_commit_git_cannot_read_is_refused(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)

        with pytest.raises(SESpecBaseUnreadable):
            asyncio.run(SpecGateBase(root).text("0123456789abcdef0123456789abcdef01234567", "kept.txt"))
