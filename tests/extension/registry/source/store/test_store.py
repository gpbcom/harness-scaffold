from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.extension.registry.source.exception import SEPackSourceWriteError
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.enums import PackKind


def build(folder: Path, files: Dict[str, str]) -> Path:
    for name, content in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return folder


def listing(folder: Path) -> List[str]:
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*"))


def nothing() -> None:
    return None


KIND = PackKind("workflow")


class TestPackStore:
    def test_the_folder_of_a_pack_is_below_the_hidden_packs_folder(self, tmp_path: Path) -> None:
        assert PackStore(tmp_path).folder(KIND, "default") == tmp_path / ".hscaffold" / "packs" / "workflow" / "default"

    def test_the_folder_parts_are_pinned(self) -> None:
        assert PackStore.FOLDER_PARTS == (".hscaffold", "packs")

    def test_an_absent_pack_is_not_held(self, tmp_path: Path) -> None:
        assert PackStore(tmp_path).holds(KIND, "default") is False

    def test_a_placed_pack_is_held(self, tmp_path: Path) -> None:
        checkout = build(tmp_path / "checkout", {"a.txt": "one"})
        store = PackStore(tmp_path / "project")
        store.place(KIND, "default", checkout, nothing)
        assert store.holds(KIND, "default") is True

    def test_place_copies_the_files_without_the_git_folder(self, tmp_path: Path) -> None:
        checkout = build(tmp_path / "checkout", {"a.txt": "one", "sub/b.txt": "two", ".git/HEAD": "ref"})
        store = PackStore(tmp_path / "project")
        folder = store.place(KIND, "default", checkout, nothing)
        assert folder == store.folder(KIND, "default")
        assert listing(folder) == ["a.txt", "sub", "sub/b.txt"]
        assert (folder / "sub" / "b.txt").read_text(encoding="utf-8") == "two"

    def test_place_replaces_an_older_version(self, tmp_path: Path) -> None:
        store = PackStore(tmp_path / "project")
        store.place(KIND, "default", build(tmp_path / "old", {"old.txt": "old"}), nothing)
        folder = store.place(KIND, "default", build(tmp_path / "new", {"new.txt": "new"}), nothing)
        assert listing(folder) == ["new.txt"]

    def test_place_calls_then_once_the_new_folder_is_in_place(self, tmp_path: Path) -> None:
        store = PackStore(tmp_path / "project")
        seen: List[List[str]] = []
        store.place(
            KIND,
            "default",
            build(tmp_path / "checkout", {"a.txt": "one"}),
            lambda: seen.append(listing(store.folder(KIND, "default"))),
        )
        assert seen == [["a.txt"]]

    def test_place_puts_the_old_folder_back_when_then_raises(self, tmp_path: Path) -> None:
        store = PackStore(tmp_path / "project")
        store.place(KIND, "default", build(tmp_path / "old", {"old.txt": "old"}), nothing)

        def refuse() -> None:
            raise SEException("The lock failed.", "Try again.")

        with pytest.raises(SEException):
            store.place(KIND, "default", build(tmp_path / "new", {"new.txt": "new"}), refuse)
        assert listing(store.folder(KIND, "default")) == ["old.txt"]
        assert (store.folder(KIND, "default") / "old.txt").read_text(encoding="utf-8") == "old"

    def test_place_leaves_no_pack_when_then_raises_on_a_first_install(self, tmp_path: Path) -> None:
        store = PackStore(tmp_path / "project")

        def refuse() -> None:
            raise SEException("The lock failed.", "Try again.")

        with pytest.raises(SEException):
            store.place(KIND, "default", build(tmp_path / "new", {"new.txt": "new"}), refuse)
        assert store.holds(KIND, "default") is False

    def test_place_leaves_no_extra_folder_beside_the_pack_after_a_failure(self, tmp_path: Path) -> None:
        store = PackStore(tmp_path / "project")
        store.place(KIND, "default", build(tmp_path / "old", {"old.txt": "old"}), nothing)

        def refuse() -> None:
            raise SEException("The lock failed.", "Try again.")

        with pytest.raises(SEException):
            store.place(KIND, "default", build(tmp_path / "new", {"new.txt": "new"}), refuse)
        assert [path.name for path in store.folder(KIND, "default").parent.iterdir()] == ["default"]

    def test_place_leaves_no_extra_folder_beside_the_pack_after_a_success(self, tmp_path: Path) -> None:
        store = PackStore(tmp_path / "project")
        store.place(KIND, "default", build(tmp_path / "old", {"old.txt": "old"}), nothing)
        store.place(KIND, "default", build(tmp_path / "new", {"new.txt": "new"}), nothing)
        assert [path.name for path in store.folder(KIND, "default").parent.iterdir()] == ["default"]

    def test_place_refuses_a_kind_folder_that_is_a_file(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        build(project / ".hscaffold" / "packs", {"workflow": "not a folder"})
        with pytest.raises(SEPackSourceWriteError):
            PackStore(project).place(KIND, "default", build(tmp_path / "new", {"new.txt": "new"}), nothing)
        assert (project / ".hscaffold" / "packs" / "workflow").read_text(encoding="utf-8") == "not a folder"

    def test_delete_removes_the_pack_folder(self, tmp_path: Path) -> None:
        store = PackStore(tmp_path / "project")
        store.place(KIND, "default", build(tmp_path / "new", {"new.txt": "new"}), nothing)
        store.delete(KIND, "default")
        assert store.holds(KIND, "default") is False

    def test_delete_of_an_absent_pack_does_nothing(self, tmp_path: Path) -> None:
        PackStore(tmp_path / "project").delete(KIND, "default")
