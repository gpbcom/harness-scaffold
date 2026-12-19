from __future__ import annotations

import importlib.util
import sys
import tarfile
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Dict

import pytest


class TestBuildArchive:
    ROOT = Path(__file__).resolve().parents[4]
    FILES = {
        "hscaffold": b"#!fake\n",
        "lib/x.txt": b"library\n",
        "LICENSE": b"Apache\n",
        "licences/a/LICENSE": b"Licence of a\n",
    }

    def _module(self) -> ModuleType:
        spec = importlib.util.spec_from_file_location(
            "build_archive_under_test", self.ROOT / "packaging" / "freeze" / "build_archive.py"
        )
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _project(self, tmp_path: Path, files: Dict[str, bytes]) -> Path:
        for relative, content in files.items():
            path = tmp_path / "build" / "freeze" / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        (tmp_path / "build" / "freeze" / "hscaffold").chmod(0o755)
        return tmp_path

    @pytest.mark.parametrize(("system", "label"), [("win32", "windows"), ("darwin", "macos"), ("linux", "linux")])
    @pytest.mark.parametrize(
        ("machine", "arch"),
        [("x86_64", "x86_64"), ("AMD64", "x86_64"), ("arm64", "arm64"), ("aarch64", "arm64")],
    )
    def test_the_name_holds_the_version_the_system_and_the_architecture(
        self, tmp_path: Path, system: str, label: str, machine: str, arch: str
    ) -> None:
        assert (
            self._module().BuildArchive(root=tmp_path, version="1.2.3", system=system, machine=machine).name()
            == f"hscaffold-1.2.3-{label}-{arch}"
        )

    @pytest.mark.parametrize(("system", "machine"), [("sunos5", "x86_64"), ("linux", "riscv64")])
    def test_an_unknown_system_or_machine_is_refused(self, tmp_path: Path, system: str, machine: str) -> None:
        with pytest.raises(ValueError, match=r".+"):
            self._module().BuildArchive(root=tmp_path, version="1.2.3", system=system, machine=machine).name()

    @pytest.mark.parametrize(("system", "suffix"), [("win32", ".zip"), ("darwin", ".tar.gz"), ("linux", ".tar.gz")])
    def test_the_suffix_is_zip_on_windows_and_tar_gz_elsewhere(self, tmp_path: Path, system: str, suffix: str) -> None:
        assert self._module().BuildArchive(root=tmp_path, version="1.2.3", system=system).suffix() == suffix

    def test_a_tar_holds_the_build_below_one_top_folder_with_its_modes(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, self.FILES)
        builder = self._module().BuildArchive(root=root, version="1.2.3", system="linux", machine="x86_64")

        path = builder.write()

        assert path == root / "build" / "archive" / "hscaffold-1.2.3-linux-x86_64.tar.gz"
        with tarfile.TarFile.gzopen(path) as archive:
            members = {m.name: m for m in archive.getmembers() if m.isfile()}
            top = "hscaffold-1.2.3-linux-x86_64"
            assert sorted(members) == sorted(f"{top}/{name}" for name in self.FILES)
            for name, content in self.FILES.items():
                extracted = archive.extractfile(members[f"{top}/{name}"])
                assert extracted is not None
                assert extracted.read() == content
            if sys.platform != "win32":
                assert members[f"{top}/hscaffold"].mode & 0o111

    def test_a_zip_holds_the_build_below_one_top_folder(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, self.FILES)

        path = self._module().BuildArchive(root=root, version="1.2.3", system="win32", machine="AMD64").write()

        assert path == root / "build" / "archive" / "hscaffold-1.2.3-windows-x86_64.zip"
        with zipfile.ZipFile(path) as archive:
            top = "hscaffold-1.2.3-windows-x86_64"
            names = [n for n in archive.namelist() if not n.endswith("/")]
            assert sorted(names) == sorted(f"{top}/{name}" for name in self.FILES)
            for name, content in self.FILES.items():
                assert archive.read(f"{top}/{name}") == content

    def test_writing_twice_replaces_the_archive(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, self.FILES)
        builder = self._module().BuildArchive(root=root, version="1.2.3")

        builder.write()
        path = builder.write()

        assert list((root / "build" / "archive").iterdir()) == [path]

    def test_a_missing_build_folder_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            self._module().BuildArchive(root=tmp_path, version="1.2.3").write()

    def test_a_build_without_a_licence_is_refused(self, tmp_path: Path) -> None:
        files = {name: content for name, content in self.FILES.items() if name != "LICENSE"}
        root = self._project(tmp_path, files)

        with pytest.raises(FileNotFoundError):
            self._module().BuildArchive(root=root, version="1.2.3").write()
