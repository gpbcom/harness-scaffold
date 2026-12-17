from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.exception import SEGenerationPackClash
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.claim.claim import PackClaim
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.pack.ownership.ownership import PackOwnership

BACKEND = "fixture-backend"
FRONTEND = "fixture-frontend"


def a_file(path: str, tool: str, content: bytes = b"x\n") -> Tuple[ManagedFile, bytes]:
    return (
        ManagedFile(path=path, tool=tool, kind=ManagedFileKind.SKELETON, template=f"skeleton/{path}.j2"),
        content,
    )


def two_owners() -> List[PackOwnership]:
    return [PackOwnership(pack=BACKEND, folders=["backend"]), PackOwnership(pack=FRONTEND, folders=["frontend"])]


def a_batch() -> List[Tuple[ManagedFile, bytes]]:
    return [
        a_file("frontend/src/main.ts", FRONTEND, b"main\n"),
        a_file("backend/app.py", BACKEND, b"app\n"),
        a_file("frontend/package.json", FRONTEND, b"{}\n"),
        a_file("backend/pyproject.toml", BACKEND, b"[project]\n"),
    ]


def generation(root: Path) -> Generation:
    return Generation(root, AiToolScope.PROJECT, "0.0.0")


def tree(root: Path) -> List[str]:
    return sorted(str(p.relative_to(root)) for p in root.rglob("*"))


def contents(root: Path) -> Dict[str, bytes]:
    return {name: (root / name).read_bytes() for name in tree(root) if (root / name).is_file()}


class TestPackClash:
    @pytest.mark.parametrize("other_path", ["backend/app.py", "Backend/App.py", "BACKEND/APP.PY"])
    def test_a_pack_claiming_a_file_of_another_is_refused_with_both_names(
        self, tmp_path: Path, other_path: str
    ) -> None:
        batch = [*a_batch(), a_file(other_path, FRONTEND)]
        with pytest.raises(SEGenerationPackClash) as caught:
            PackClaim().generate(generation(tmp_path), two_owners(), batch)
        assert BACKEND in caught.value.cause
        assert FRONTEND in caught.value.cause
        assert "backend/app.py" in caught.value.cause.casefold()
        assert caught.value.exit_code == ExitCode.USAGE == 2

    @pytest.mark.parametrize("other_path", ["backend/app.py", "Backend/APP.py"])
    def test_a_refused_clash_writes_no_file_and_no_manifest(self, tmp_path: Path, other_path: str) -> None:
        batch = [*a_batch(), a_file(other_path, FRONTEND)]
        with pytest.raises(SEGenerationPackClash):
            PackClaim().generate(generation(tmp_path), two_owners(), batch)
        assert tree(tmp_path) == []
        assert not ManifestFile().location(tmp_path).exists()
        assert ManifestFile().read(tmp_path) is None

    def test_a_clash_is_found_by_check_as_well(self) -> None:
        batch = [*a_batch(), a_file("backend/app.py", FRONTEND)]
        with pytest.raises(SEGenerationPackClash):
            PackClaim().check(two_owners(), batch)

    def test_the_manifest_lists_every_generated_path_exactly_once(self, tmp_path: Path) -> None:
        batch = a_batch()
        PackClaim().generate(generation(tmp_path), two_owners(), batch)
        manifest = ManifestFile().read(tmp_path)
        assert manifest is not None
        paths = [entry.path for entry in manifest.files]
        assert sorted(paths) == sorted(file.path for file, _ in batch)
        assert len(paths) == len(set(paths))

    def test_each_entry_names_the_pack_that_owns_it(self, tmp_path: Path) -> None:
        PackClaim().generate(generation(tmp_path), two_owners(), a_batch())
        manifest = ManifestFile().read(tmp_path)
        assert manifest is not None
        for entry in manifest.files:
            expected = BACKEND if entry.path.startswith("backend/") else FRONTEND
            assert entry.tool == expected

    def test_the_entries_are_sorted_by_path(self, tmp_path: Path) -> None:
        PackClaim().generate(generation(tmp_path), two_owners(), a_batch())
        manifest = ManifestFile().read(tmp_path)
        assert manifest is not None
        paths = [entry.path for entry in manifest.files]
        assert paths == sorted(paths)

    @pytest.mark.parametrize(("pack", "folder"), [(BACKEND, "backend/"), (FRONTEND, "frontend/")])
    def test_every_path_of_a_pack_starts_with_its_folder(self, tmp_path: Path, pack: str, folder: str) -> None:
        PackClaim().generate(generation(tmp_path), two_owners(), a_batch())
        manifest = ManifestFile().read(tmp_path)
        assert manifest is not None
        owned = [entry for entry in manifest.files if entry.tool == pack]
        assert owned
        assert all(entry.path.startswith(folder) for entry in owned)

    @pytest.mark.parametrize("folder", ["backend", "frontend"])
    def test_the_files_of_every_pack_are_written_under_its_folder(self, tmp_path: Path, folder: str) -> None:
        PackClaim().generate(generation(tmp_path), two_owners(), a_batch())
        assert (tmp_path / folder).is_dir()
        assert any((tmp_path / folder).iterdir())

    def test_a_project_with_one_pack_gives_the_same_bytes_as_a_plain_generation(self, tmp_path: Path) -> None:
        batch = [a_file("README.md", BACKEND, b"readme\n"), a_file("src/app.py", BACKEND, b"app\n")]
        claimed_root = tmp_path / "claimed"
        plain_root = tmp_path / "plain"
        claimed_root.mkdir()
        plain_root.mkdir()
        owners = [PackOwnership(pack=BACKEND)]
        assert owners[0].folders == ["."]
        PackClaim().generate(generation(claimed_root), owners, batch)
        generation(plain_root).generate(batch)
        assert tree(claimed_root) == tree(plain_root)
        assert ManifestFile().location(claimed_root).read_bytes() == ManifestFile().location(plain_root).read_bytes()
        for file, content in batch:
            assert (claimed_root / file.path).read_bytes() == (plain_root / file.path).read_bytes() == content

    def test_a_second_run_changes_nothing(self, tmp_path: Path) -> None:
        batch = [a_file("README.md", BACKEND, b"readme\n"), a_file("src/app.py", BACKEND, b"app\n")]
        owners = [PackOwnership(pack=BACKEND)]
        PackClaim().generate(generation(tmp_path), owners, batch)
        before = contents(tmp_path)
        PackClaim().generate(generation(tmp_path), owners, batch)
        assert contents(tmp_path) == before

    def test_check_returns_the_pairs_unchanged_and_sorted_by_path(self) -> None:
        batch = a_batch()
        checked = PackClaim().check(two_owners(), batch)
        assert [file.path for file, _ in checked] == sorted(file.path for file, _ in batch)
        assert sorted(checked, key=lambda pair: pair[0].path) == sorted(batch, key=lambda pair: pair[0].path)
