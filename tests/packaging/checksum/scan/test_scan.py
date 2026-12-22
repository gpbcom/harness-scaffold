from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Callable, Dict, Optional

import pytest


class TestSecretScan:
    ROOT = Path(__file__).resolve().parents[4]
    SCRIPT = ROOT / "packaging" / "checksums" / "scan.py"
    KINDS = ("private-key", "github-token", "gitlab-token", "aws-key", "api-key", "pypi-token")
    FILES = (
        ("hscaffold-1.2.3-windows-x86_64.zip", "hscaffold-1.2.3-windows-x86_64.zip!planted/config.txt"),
        ("harness_scaffold-1.2.3-py3-none-any.whl", "harness_scaffold-1.2.3-py3-none-any.whl!planted/config.txt"),
        ("hscaffold-1.2.3-linux-x86_64.tar.gz", "hscaffold-1.2.3-linux-x86_64.tar.gz!planted/config.txt"),
        ("harness_scaffold-1.2.3.tar.gz", "harness_scaffold-1.2.3.tar.gz!planted/config.txt"),
        ("SHA256SUMS", "SHA256SUMS"),
    )

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("scan", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _run(self, folder: Path) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process on a release folder."""
        env = {key: value for key, value in os.environ.items() if not key.startswith("HSCAFFOLD_")}
        env["HSCAFFOLD_RELEASE_FOLDER"] = str(folder)
        return subprocess.run(
            [sys.executable, str(self.SCRIPT)], env=env, capture_output=True, text=True, check=False, timeout=60
        )

    def test_a_clean_release_has_no_finding(self, clean_release: Path) -> None:
        assert self._module().SecretScan(clean_release).findings() == []

    @pytest.mark.parametrize("kind", KINDS)
    @pytest.mark.parametrize(("file_name", "location"), FILES)
    def test_each_kind_is_found_in_each_file_with_its_location(
        self,
        clean_release: Path,
        plant: Callable[[str, str], None],
        values: Dict[str, str],
        kind: str,
        file_name: str,
        location: str,
    ) -> None:
        plant(file_name, values[kind])
        assert self._module().SecretScan(clean_release).findings() == [(location, kind)]

    def test_a_pem_header_alone_is_no_finding(self, clean_release: Path, plant: Callable[[str, str], None]) -> None:
        plant("hscaffold-1.2.3-windows-x86_64.zip", "-----BEGIN " + "RSA PRIVATE" + " KEY-----")
        assert self._module().SecretScan(clean_release).findings() == []

    def test_a_pattern_written_in_a_catalogue_is_no_finding(
        self, clean_release: Path, plant: Callable[[str, str], None]
    ) -> None:
        plant("harness_scaffold-1.2.3.tar.gz", "-----BEGIN " + "[A-Z ]*PRIVATE" + " KEY-----")
        assert self._module().SecretScan(clean_release).findings() == []

    def test_a_kind_matching_twice_is_one_finding(self, values: Dict[str, str]) -> None:
        data = (values["github-token"] + " and " + values["github-token"]).encode("utf-8")
        assert self._module().SecretScan(Path(".")).scan_bytes("file", data) == [("file", "github-token")]

    def test_a_missing_folder_raises_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            self._module().SecretScan(tmp_path / "absent").findings()

    def test_main_returns_0_and_counts_the_files_of_a_clean_release(self, clean_release: Path) -> None:
        result = self._run(clean_release)
        assert result.returncode == 0
        assert result.stdout.strip() == f"No credential in 5 files of {clean_release}."

    @pytest.mark.parametrize("kind", KINDS)
    def test_main_returns_1_and_never_prints_the_value(
        self,
        clean_release: Path,
        plant: Callable[[str, str], None],
        values: Dict[str, str],
        kind: str,
    ) -> None:
        plant("SHA256SUMS", values[kind])
        result = self._run(clean_release)
        assert result.returncode == 1
        assert f"SHA256SUMS: {kind}" in result.stdout.splitlines()
        secret: Optional[str] = values[kind].strip().splitlines()[-1]
        assert secret is not None
        assert secret not in result.stdout
        assert secret not in result.stderr

    def test_main_returns_2_for_a_missing_folder(self, tmp_path: Path) -> None:
        result = self._run(tmp_path / "absent")
        assert result.returncode == 2
        assert result.stdout.strip() == f"Missing release folder: {tmp_path / 'absent'}."
