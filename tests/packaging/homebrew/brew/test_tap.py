from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path
from typing import Callable, Tuple

from tests.packaging.homebrew.brew.conftest import run_brew


class TestHomebrewTap:
    def _install(self, tap: str) -> None:
        if run_brew(["list", "--versions", "hscaffold"]).stdout.strip():
            return
        installed = run_brew(["install", f"{tap}/hscaffold"])
        assert installed.returncode == 0, installed.stdout + installed.stderr

    def test_the_formula_installs_and_prints_its_version(
        self, tap: str, release: Tuple[Path, str], write_formula: Callable[[Path], Path]
    ) -> None:
        _, version = release
        self._install(tap)
        prefix = run_brew(["--prefix"]).stdout.strip()

        shown = subprocess.run(
            [f"{prefix}/bin/hscaffold", "--version"],
            capture_output=True,
            text=True,
            check=False,
            stdin=subprocess.DEVNULL,
            timeout=900,
        )
        assert shown.returncode == 0
        assert f"hscaffold {version}" in shown.stdout

    def test_brew_test_passes(self, tap: str, write_formula: Callable[[Path], Path]) -> None:
        self._install(tap)
        tested = run_brew(["test", f"{tap}/hscaffold"])
        assert tested.returncode == 0, tested.stdout + tested.stderr

    def test_brew_audit_strict_reports_nothing(self, tap: str, write_formula: Callable[[Path], Path]) -> None:
        audited = run_brew(["audit", "--strict", "--formula", f"{tap}/hscaffold"])
        assert audited.returncode == 0, audited.stdout + audited.stderr
        assert audited.stdout.strip() == ""

    def test_a_changed_archive_is_refused(
        self, tap: str, release: Tuple[Path, str], write_formula: Callable[[Path], Path], tmp_path: Path
    ) -> None:
        folder, version = release
        tampered = tmp_path / "tampered" / f"v{version}"
        tampered.mkdir(parents=True)
        for item in folder.iterdir():
            shutil.copy2(item, tampered / item.name)
        archive = next(path for path in tampered.iterdir() if path.name.endswith(".tar.gz"))
        content = bytearray(archive.read_bytes())
        content[len(content) // 2] ^= 0xFF
        archive.write_bytes(bytes(content))
        try:
            write_formula(tampered)
            run_brew(["uninstall", "--force", "hscaffold"])
            cached = run_brew(["--cache", f"{tap}/hscaffold"]).stdout.strip()
            if cached and Path(cached).exists():
                Path(cached).unlink()
            refused = run_brew(["install", f"{tap}/hscaffold"])
            assert refused.returncode != 0
            assert re.search(r"SHA-?256 mismatch|reports different checksum", refused.stdout + refused.stderr)
            assert run_brew(["list", "--versions", "hscaffold"]).stdout.strip() == ""
        finally:
            write_formula(folder)
