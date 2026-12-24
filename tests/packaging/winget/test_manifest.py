from __future__ import annotations

import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional

import pytest
import yaml
from pydantic import JsonValue


class TestWingetManifest:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging" / "winget" / "manifest.py"
    NAME = "hscaffold-1.2.3-windows-x86_64.zip"
    BASE_URL = "http://127.0.0.1:8765/archive"
    VERSION_FILE = "Gpbcom.HarnessScaffold.yaml"
    INSTALLER_FILE = "Gpbcom.HarnessScaffold.installer.yaml"
    LOCALE_FILE = "Gpbcom.HarnessScaffold.locale.en-US.yaml"
    SCHEMA = "# yaml-language-server: $schema=https://aka.ms/winget-manifest."

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("manifest", self.ROOT / "packaging" / "winget" / "manifest.py")
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _archive(self, folder: Path, name: str = NAME, payload: bytes = b"MZ") -> Path:
        """Write a small test release zip in the folder."""
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        stem = name[: -len(".zip")]
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr(f"{stem}/hscaffold.exe", payload)
        return path

    def _manifest(self, archive: Path, base_url: str = BASE_URL, version: Optional[str] = None) -> ModuleType:
        """Build the generator on an archive."""
        return self._module().WingetManifest(archive, base_url, version)

    def _texts(self, manifest: ModuleType) -> Dict[str, str]:
        """Give the text of each manifest file by its name."""
        return {file.name: file.text for file in manifest.files()}

    def _load(self, manifest: ModuleType, name: str) -> Dict[str, JsonValue]:
        """Parse one written manifest text."""
        loaded = yaml.safe_load(self._texts(manifest)[name])
        assert isinstance(loaded, dict)
        return loaded

    def _run(self, folder: Path, tmp_path: Path, extra: Dict[str, str]) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process with the variables of its interface."""
        env = {key: value for key, value in os.environ.items() if not key.startswith(("HSCAFFOLD_", "GITHUB_"))}
        env["HSCAFFOLD_ARCHIVE_FOLDER"] = str(folder)
        env["HSCAFFOLD_ARCHIVE_BASE_URL"] = self.BASE_URL
        env["HSCAFFOLD_WINGET_FOLDER"] = str(tmp_path / "winget")
        env["GITHUB_OUTPUT"] = str(tmp_path / "output.txt")
        env.update(extra)
        return subprocess.run(
            [sys.executable, str(self.SCRIPT)],
            env=env,
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )

    def test_the_version_is_read_from_the_archive_name(self, tmp_path: Path) -> None:
        archive = self._archive(tmp_path)
        assert self._manifest(archive).package_version() == "1.2.3"

    def test_a_given_version_wins_over_the_archive_name(self, tmp_path: Path) -> None:
        archive = self._archive(tmp_path)
        assert self._manifest(archive, version="9.9.9").package_version() == "9.9.9"

    @pytest.mark.parametrize(
        "name",
        [
            "hscaffold-1.2.3-windows-x86_64.tar.gz",
            "hscaffold-1.2.3-linux-x86_64.zip",
            "hscaffold-1.2.3-windows-arm64.zip",
        ],
    )
    def test_an_archive_name_that_does_not_match_gives_no_version(self, tmp_path: Path, name: str) -> None:
        manifest = self._manifest(tmp_path / name)
        with pytest.raises(ValueError, match=r"\S"):
            manifest.package_version()

    @pytest.mark.parametrize("base_url", [BASE_URL, BASE_URL + "/"])
    def test_the_url_joins_the_base_and_the_archive_name_with_one_slash(self, tmp_path: Path, base_url: str) -> None:
        manifest = self._manifest(self._archive(tmp_path), base_url)
        assert manifest.url() == f"{self.BASE_URL}/{self.NAME}"

    @pytest.mark.parametrize("base_url", ["ftp://host/archive", "host/archive", "file:///archive", ""])
    def test_a_base_url_that_is_not_http_is_refused(self, tmp_path: Path, base_url: str) -> None:
        manifest = self._manifest(self._archive(tmp_path), base_url)
        with pytest.raises(ValueError, match=r"\S"):
            manifest.url()

    def test_the_hash_is_the_upper_case_digest_of_the_archive(self, tmp_path: Path) -> None:
        archive = self._archive(tmp_path)
        digest = self._manifest(archive).sha256()
        assert digest == hashlib.sha256(archive.read_bytes()).hexdigest().upper()
        assert len(digest) == 64

    def test_a_missing_archive_has_no_hash(self, tmp_path: Path) -> None:
        manifest = self._manifest(tmp_path / self.NAME)
        with pytest.raises(FileNotFoundError):
            manifest.sha256()

    def test_one_changed_byte_changes_the_hash(self, tmp_path: Path) -> None:
        first = self._manifest(self._archive(tmp_path / "a", payload=b"MZ")).sha256()
        second = self._manifest(self._archive(tmp_path / "b", payload=b"MY")).sha256()
        assert first != second

    def test_the_manifest_has_exactly_its_three_files(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path))
        names = [file.name for file in manifest.files()]
        assert names == [self.VERSION_FILE, self.INSTALLER_FILE, self.LOCALE_FILE]

    def test_each_file_is_a_winget_file_model(self, tmp_path: Path) -> None:
        files = self._manifest(self._archive(tmp_path)).files()
        assert isinstance(files, list)
        assert [type(file).__name__ for file in files] == ["WingetFile"] * 3

    @pytest.mark.parametrize(
        ("name", "kind"),
        [
            ("VERSION_FILE", "version"),
            ("INSTALLER_FILE", "installer"),
            ("LOCALE_FILE", "defaultLocale"),
        ],
    )
    def test_each_file_starts_with_its_schema_comment(self, tmp_path: Path, name: str, kind: str) -> None:
        text = self._texts(self._manifest(self._archive(tmp_path)))[getattr(self, name)]
        assert text.startswith(f"{self.SCHEMA}{kind}.1.6.0.schema.json\n")
        assert text.endswith("\n")

    @pytest.mark.parametrize("version", ["1.2.3", "0.1.0.dev0", "1.0"])
    def test_the_version_manifest_loads_to_its_dictionary(self, tmp_path: Path, version: str) -> None:
        manifest = self._manifest(self._archive(tmp_path), version=version)
        assert self._load(manifest, self.VERSION_FILE) == {
            "PackageIdentifier": "Gpbcom.HarnessScaffold",
            "PackageVersion": version,
            "DefaultLocale": "en-US",
            "ManifestType": "version",
            "ManifestVersion": "1.6.0",
        }

    def test_the_installer_manifest_loads_to_its_dictionary(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path))
        stem = self.NAME[: -len(".zip")]
        assert self._load(manifest, self.INSTALLER_FILE) == {
            "PackageIdentifier": "Gpbcom.HarnessScaffold",
            "PackageVersion": "1.2.3",
            "InstallerType": "zip",
            "NestedInstallerType": "portable",
            "ArchiveBinariesDependOnPath": True,
            "NestedInstallerFiles": [
                {"RelativeFilePath": f"{stem}\\hscaffold.exe", "PortableCommandAlias": "hscaffold"}
            ],
            "Commands": ["hscaffold"],
            "Installers": [
                {"Architecture": "x64", "InstallerUrl": manifest.url(), "InstallerSha256": manifest.sha256()}
            ],
            "ManifestType": "installer",
            "ManifestVersion": "1.6.0",
        }

    def test_the_locale_manifest_loads_to_its_dictionary(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path))
        assert self._load(manifest, self.LOCALE_FILE) == {
            "PackageIdentifier": "Gpbcom.HarnessScaffold",
            "PackageVersion": "1.2.3",
            "PackageLocale": "en-US",
            "Publisher": "gpbcom",
            "PackageName": "Harness-Scaffold",
            "PackageUrl": "https://github.com/gpbcom/harness-scaffold",
            "License": "Apache-2.0",
            "ShortDescription": "Battle-tested AI-agent harness and full SDLC for spec-driven development.",
            "Moniker": "hscaffold",
            "ManifestType": "defaultLocale",
            "ManifestVersion": "1.6.0",
        }

    def test_the_installer_names_the_url_the_hash_and_the_program(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path))
        installer = self._load(manifest, self.INSTALLER_FILE)
        installers = installer["Installers"]
        nested = installer["NestedInstallerFiles"]
        assert isinstance(installers, list)
        assert isinstance(nested, list)
        assert isinstance(installers[0], dict)
        assert isinstance(nested[0], dict)
        assert installers[0]["InstallerUrl"] == manifest.url()
        assert installers[0]["InstallerSha256"] == manifest.sha256()
        assert nested[0]["RelativeFilePath"] == "hscaffold-1.2.3-windows-x86_64\\hscaffold.exe"

    def test_writing_creates_the_folder_and_returns_the_sorted_paths(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path / "archive"))
        folder = tmp_path / "deep" / "winget"
        written: List[Path] = manifest.write(folder)
        assert written == sorted(folder / name for name in (self.VERSION_FILE, self.INSTALLER_FILE, self.LOCALE_FILE))
        assert all(path.is_file() for path in written)
        assert {path.name: path.read_bytes().decode("utf-8") for path in written} == self._texts(manifest)

    def test_writing_twice_gives_the_same_bytes(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path / "archive"))
        folder = tmp_path / "winget"
        first = [path.read_bytes() for path in manifest.write(folder)]
        second = [path.read_bytes() for path in manifest.write(folder)]
        assert first == second

    def test_the_script_writes_the_manifests_and_the_version_output(self, tmp_path: Path) -> None:
        folder = tmp_path / "archive"
        self._archive(folder)
        result = self._run(folder, tmp_path, {})
        assert result.returncode == 0
        assert sorted(path.name for path in (tmp_path / "winget").iterdir()) == sorted(
            [self.VERSION_FILE, self.INSTALLER_FILE, self.LOCALE_FILE]
        )
        assert (tmp_path / "output.txt").read_text(encoding="utf-8") == "version=1.2.3\n"
        assert len(result.stdout.strip().splitlines()) == 1

    @pytest.mark.parametrize("case", ["no-base-url", "no-zip", "two-zips", "no-version"])
    def test_the_script_refuses_with_status_two_and_writes_nothing(self, tmp_path: Path, case: str) -> None:
        folder = tmp_path / "archive"
        extra: Dict[str, str] = {}
        if case == "no-base-url":
            self._archive(folder)
            extra["HSCAFFOLD_ARCHIVE_BASE_URL"] = ""
        elif case == "no-zip":
            folder.mkdir()
        elif case == "two-zips":
            self._archive(folder)
            self._archive(folder, "hscaffold-1.2.4-windows-x86_64.zip")
        else:
            self._archive(folder, "release.zip")
        result = self._run(folder, tmp_path, extra)
        assert result.returncode == 2
        assert not (tmp_path / "winget").exists()
        assert not (tmp_path / "output.txt").exists()
        assert result.stdout.strip()

    def test_the_release_version_overrides_the_archive_name(self, tmp_path: Path) -> None:
        folder = tmp_path / "archive"
        self._archive(folder)
        result = self._run(folder, tmp_path, {"HSCAFFOLD_RELEASE_VERSION": "4.5.6"})
        assert result.returncode == 0
        assert (tmp_path / "output.txt").read_text(encoding="utf-8") == "version=4.5.6\n"
        text = (tmp_path / "winget" / self.VERSION_FILE).read_text(encoding="utf-8")
        assert yaml.safe_load(text)["PackageVersion"] == "4.5.6"

    @pytest.mark.skipif(shutil.which("winget") is None, reason="winget is installed on Windows only")
    def test_winget_validates_the_written_folder(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path / "archive"))
        folder = tmp_path / "winget"
        manifest.write(folder)
        result = subprocess.run(
            ["winget", "validate", "--manifest", str(folder)], capture_output=True, text=True, check=False, timeout=120
        )
        assert result.returncode == 0
