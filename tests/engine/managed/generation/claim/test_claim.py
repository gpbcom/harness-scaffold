from __future__ import annotations

from pathlib import Path
from typing import List, Tuple, Type

import pytest

from hscaffold.core.exception.base_exceptions import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.exception import (
    SEGenerationPackClash,
    SEGenerationPackFolderClash,
    SEGenerationPackOutsideFolders,
)
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.claim.claim import PackClaim
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.pack.ownership.ownership import PackOwnership

VERSION = "1.2.3"


def a_file(path: str, tool: str, content: bytes = b"x\n") -> Tuple[ManagedFile, bytes]:
    file = ManagedFile(path=path, tool=tool, kind=ManagedFileKind.SKELETON, template=f"skeleton/{path}.j2")
    return (file, content)


def owner(pack: str, folders: List[str]) -> PackOwnership:
    return PackOwnership(pack=pack, folders=folders)


def two_owners() -> List[PackOwnership]:
    return [owner("alpha", ["backend"]), owner("beta", ["frontend"])]


def disk(root: Path) -> List[str]:
    return sorted(str(p.relative_to(root)) for p in root.rglob("*"))


class TestPackClaim:
    def test_files_in_their_own_folders_come_back_unchanged_and_sorted_by_path(self) -> None:
        files = [a_file("frontend/b.ts", "beta"), a_file("backend/a.py", "alpha")]

        checked = PackClaim().check(two_owners(), files)

        assert checked == [files[1], files[0]]

    @pytest.mark.parametrize(
        ("first", "second"),
        [(["backend"], ["backend/api"]), (["."], ["frontend"]), (["backend/api"], ["backend"])],
    )
    def test_owners_with_overlapping_folders_are_refused(self, first: List[str], second: List[str]) -> None:
        owners = [owner("alpha", first), owner("beta", second)]

        with pytest.raises(SEGenerationPackFolderClash) as raised:
            PackClaim().check(owners, [])

        assert "alpha" in raised.value.cause
        assert "beta" in raised.value.cause
        assert raised.value.exit_code == ExitCode.USAGE

    def test_one_pack_listed_twice_is_refused(self) -> None:
        owners = [owner("alpha", ["backend"]), owner("alpha", ["frontend"])]

        with pytest.raises(SEGenerationPackFolderClash) as raised:
            PackClaim().check(owners, [])

        assert "alpha" in raised.value.cause

    @pytest.mark.parametrize(
        ("first", "second"),
        [("backend/README.md", "backend/README.md"), ("README.md", "readme.md")],
    )
    def test_two_packs_claiming_one_file_are_refused(self, first: str, second: str) -> None:
        files = [a_file(first, "alpha"), a_file(second, "beta")]

        with pytest.raises(SEGenerationPackClash) as raised:
            PackClaim().check(two_owners(), files)

        assert "alpha" in raised.value.cause
        assert "beta" in raised.value.cause
        assert first in raised.value.cause or second in raised.value.cause
        assert raised.value.exit_code == 2

    def test_the_clash_is_reported_before_a_file_outside_the_folders(self) -> None:
        files = [a_file("docs/README.md", "alpha"), a_file("docs/README.md", "beta")]

        with pytest.raises(SEGenerationPackClash):
            PackClaim().check(two_owners(), files)

    def test_a_pack_file_outside_its_folders_is_refused(self) -> None:
        files = [a_file("docs/guide.md", "alpha")]

        with pytest.raises(SEGenerationPackOutsideFolders) as raised:
            PackClaim().check(two_owners(), files)

        assert "alpha" in raised.value.cause
        assert "docs/guide.md" in raised.value.cause
        assert raised.value.exit_code == 1

    def test_a_file_of_no_owner_is_not_folder_checked(self) -> None:
        files = [a_file("CLAUDE.md", "claude-code")]

        assert PackClaim().check(two_owners(), files) == files

    def test_a_file_of_no_owner_is_still_clash_checked(self) -> None:
        files = [a_file("CLAUDE.md", "claude-code"), a_file("claude.md", "claude-code")]

        with pytest.raises(SEGenerationPackClash) as raised:
            PackClaim().check(two_owners(), files)

        assert "claude-code" in raised.value.cause

    def test_no_owners_at_all_is_allowed(self) -> None:
        files = [a_file("b.md", "claude-code"), a_file("a.md", "claude-code")]

        assert PackClaim().check([], files) == [files[1], files[0]]

    @pytest.mark.parametrize(
        ("owners", "files", "error"),
        [
            ([owner("alpha", ["backend"]), owner("beta", ["backend"])], [], SEGenerationPackFolderClash),
            (
                [owner("alpha", ["backend"]), owner("beta", ["frontend"])],
                [a_file("a.md", "alpha"), a_file("A.md", "beta")],
                SEGenerationPackClash,
            ),
            ([owner("alpha", ["backend"])], [a_file("docs/a.md", "alpha")], SEGenerationPackOutsideFolders),
        ],
    )
    def test_generate_writes_nothing_when_the_check_fails(
        self,
        tmp_path: Path,
        owners: List[PackOwnership],
        files: List[Tuple[ManagedFile, bytes]],
        error: Type[SEError],
    ) -> None:
        generation = Generation(tmp_path, AiToolScope.PROJECT, VERSION)

        with pytest.raises(error):
            PackClaim().generate(generation, owners, files)

        assert disk(tmp_path) == []

    def test_generate_returns_the_manifest_of_the_generation(self, tmp_path: Path) -> None:
        files = [a_file("frontend/b.ts", "beta", b"b\n"), a_file("backend/a.py", "alpha", b"a\n")]
        generation = Generation(tmp_path, AiToolScope.PROJECT, VERSION)

        manifest = PackClaim().generate(generation, two_owners(), files)

        assert isinstance(manifest, Manifest)
        assert manifest.is_managed("backend/a.py")
        assert manifest.is_managed("frontend/b.ts")
        assert (tmp_path / "backend" / "a.py").read_bytes() == b"a\n"
        assert ManifestFile().read(tmp_path) == manifest

    def test_a_single_default_owner_behaves_as_the_generation_alone(self, tmp_path: Path) -> None:
        files = [a_file("src/a.py", "alpha", b"a\n"), a_file("README.md", "alpha", b"r\n")]
        direct_root = tmp_path / "direct"
        claimed_root = tmp_path / "claimed"
        direct_root.mkdir()
        claimed_root.mkdir()

        direct = Generation(direct_root, AiToolScope.PROJECT, VERSION).generate(files)
        claimed = PackClaim().generate(
            Generation(claimed_root, AiToolScope.PROJECT, VERSION), [PackOwnership(pack="alpha")], files
        )

        assert claimed == direct
        assert disk(claimed_root) == disk(direct_root)
        for relative in ("src/a.py", "README.md"):
            assert (claimed_root / relative).read_bytes() == (direct_root / relative).read_bytes()
        assert ManifestFile().location(claimed_root).read_bytes() == ManifestFile().location(direct_root).read_bytes()
