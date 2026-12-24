from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue


class TestScoopManifest:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging" / "scoop" / "manifest.py"
    NAME = "hscaffold-1.2.3-windows-x86_64.zip"
    BASE_URL = "http://127.0.0.1:8765/archive"

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("manifest", self.ROOT / "packaging" / "scoop" / "manifest.py")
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
        return self._module().ScoopManifest(archive, base_url, version)

    def _dump(self, manifest: ModuleType) -> Dict[str, JsonValue]:
        """Dump the document of the manifest, by the keys Scoop reads."""
        return manifest.data().model_dump(mode="json", by_alias=True)

    def _run(self, folder: Path, tmp_path: Path, extra: Dict[str, str]) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process with the variables of its interface."""
        env = {key: value for key, value in os.environ.items() if not key.startswith(("HSCAFFOLD_", "GITHUB_"))}
        env["HSCAFFOLD_ARCHIVE_FOLDER"] = str(folder)
        env["HSCAFFOLD_SCOOP_BUCKET"] = str(tmp_path / "bucket")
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
    def test_the_url_joins_the_base_and_the_name_with_one_slash(self, tmp_path: Path, base_url: str) -> None:
        manifest = self._manifest(self._archive(tmp_path), base_url)
        assert manifest.url() == f"{self.BASE_URL}/{self.NAME}"

    @pytest.mark.parametrize("base_url", ["ftp://example.org/archive", "example.org/archive", "", "/archive"])
    def test_a_base_url_that_is_not_http_is_refused(self, tmp_path: Path, base_url: str) -> None:
        manifest = self._manifest(self._archive(tmp_path), base_url)
        with pytest.raises(ValueError, match=r"\S"):
            manifest.url()

    def test_the_sha256_is_the_lower_case_hex_digest_of_the_archive(self, tmp_path: Path) -> None:
        archive = self._archive(tmp_path)
        digest = self._manifest(archive).sha256()
        assert digest == hashlib.sha256(archive.read_bytes()).hexdigest()
        assert len(digest) == 64
        assert digest == digest.lower()

    def test_a_missing_archive_has_no_sha256(self, tmp_path: Path) -> None:
        manifest = self._manifest(tmp_path / self.NAME)
        with pytest.raises(FileNotFoundError):
            manifest.sha256()

    def test_one_changed_byte_changes_the_sha256(self, tmp_path: Path) -> None:
        archive = self._archive(tmp_path)
        before = self._manifest(archive).sha256()
        content = bytearray(archive.read_bytes())
        content[0] = content[0] ^ 0xFF
        archive.write_bytes(bytes(content))
        assert self._manifest(archive).sha256() != before

    def test_the_dumped_document_is_the_pinned_dictionary_in_its_order(self, tmp_path: Path) -> None:
        archive = self._archive(tmp_path)
        data = self._dump(self._manifest(archive))
        expected = {
            "version": "1.2.3",
            "description": "Battle-tested AI-agent harness and full SDLC for spec-driven development.",
            "homepage": "https://github.com/gpbcom/harness-scaffold",
            "license": "Apache-2.0",
            "architecture": {
                "64bit": {
                    "url": f"{self.BASE_URL}/{self.NAME}",
                    "hash": hashlib.sha256(archive.read_bytes()).hexdigest(),
                    "extract_dir": "hscaffold-1.2.3-windows-x86_64",
                }
            },
            "bin": "hscaffold.exe",
        }
        assert json.dumps(data) == json.dumps(expected)

    def test_the_text_is_indented_json_with_a_final_newline(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path))
        assert manifest.text() == json.dumps(self._dump(manifest), indent=4) + "\n"
        assert json.loads(manifest.text()) == self._dump(manifest)

    def test_write_creates_the_folder_and_returns_the_path(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path))
        path = manifest.write(tmp_path / "deep" / "bucket")
        assert path == tmp_path / "deep" / "bucket" / "hscaffold.json"
        assert json.loads(path.read_text(encoding="utf-8")) == self._dump(manifest)

    def test_writing_twice_gives_the_same_bytes(self, tmp_path: Path) -> None:
        manifest = self._manifest(self._archive(tmp_path))
        first = manifest.write(tmp_path / "bucket").read_bytes()
        second = manifest.write(tmp_path / "bucket").read_bytes()
        assert first == second

    def test_main_writes_the_manifest_and_reports_the_version(self, tmp_path: Path) -> None:
        folder = tmp_path / "archive"
        self._archive(folder)
        result = self._run(folder, tmp_path, {"HSCAFFOLD_ARCHIVE_BASE_URL": self.BASE_URL})
        assert result.returncode == 0, result.stderr
        written = json.loads((tmp_path / "bucket" / "hscaffold.json").read_text(encoding="utf-8"))
        assert written["version"] == "1.2.3"
        assert (tmp_path / "output.txt").read_text(encoding="utf-8") == "version=1.2.3\n"
        assert len(result.stdout.strip().splitlines()) == 1

    def test_main_reads_the_default_bucket_folder_from_the_working_folder(self, tmp_path: Path) -> None:
        folder = tmp_path / "archive"
        self._archive(folder)
        env = {key: value for key, value in os.environ.items() if not key.startswith(("HSCAFFOLD_", "GITHUB_"))}
        env["HSCAFFOLD_ARCHIVE_FOLDER"] = "archive"
        env["HSCAFFOLD_ARCHIVE_BASE_URL"] = self.BASE_URL
        result = subprocess.run(
            [sys.executable, str(self.SCRIPT)],
            env=env,
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
        assert result.returncode == 0, result.stderr
        assert (tmp_path / "build" / "scoop" / "bucket" / "hscaffold.json").is_file()

    @pytest.mark.parametrize("case", ["no-base-url", "no-zip", "two-zips", "no-version"])
    def test_main_refuses_with_exit_2_and_writes_nothing(self, tmp_path: Path, case: str) -> None:
        folder = tmp_path / "archive"
        extra: Dict[str, str] = {"HSCAFFOLD_ARCHIVE_BASE_URL": self.BASE_URL}
        names: List[str] = [self.NAME]
        match case:
            case "no-base-url":
                extra = {}
            case "no-zip":
                names = []
                folder.mkdir()
            case "two-zips":
                names = [self.NAME, "hscaffold-1.2.4-windows-x86_64.zip"]
            case "no-version":
                names = ["release.zip"]
        for name in names:
            self._archive(folder, name)
        result = self._run(folder, tmp_path, extra)
        assert result.returncode == 2
        assert result.stdout.strip() != ""
        assert not (tmp_path / "bucket" / "hscaffold.json").exists()

    def test_the_release_version_overrides_the_archive_name(self, tmp_path: Path) -> None:
        folder = tmp_path / "archive"
        self._archive(folder)
        extra = {"HSCAFFOLD_ARCHIVE_BASE_URL": self.BASE_URL, "HSCAFFOLD_RELEASE_VERSION": "4.5.6"}
        result = self._run(folder, tmp_path, extra)
        assert result.returncode == 0, result.stderr
        written = json.loads((tmp_path / "bucket" / "hscaffold.json").read_text(encoding="utf-8"))
        assert written["version"] == "4.5.6"
        assert (tmp_path / "output.txt").read_text(encoding="utf-8") == "version=4.5.6\n"
