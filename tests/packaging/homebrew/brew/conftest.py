from __future__ import annotations

import hashlib
import importlib.metadata
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Iterator, List, Tuple

import pytest

ROOT = Path(__file__).resolve().parents[4]
TIMEOUT_S = 900


def run_brew(arguments: List[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["brew", *arguments],
        capture_output=True,
        text=True,
        check=False,
        stdin=subprocess.DEVNULL,
        timeout=TIMEOUT_S,
    )


@pytest.fixture(scope="module")
def homebrew() -> str:
    if not os.environ.get("HSCAFFOLD_FROZEN_ARCHIVE"):
        pytest.skip("HSCAFFOLD_FROZEN_ARCHIVE is not set.")
    tap = os.environ.get("HSCAFFOLD_BREW_TAP")
    if not tap:
        pytest.skip("HSCAFFOLD_BREW_TAP is not set.")
    if shutil.which("brew") is None:
        pytest.skip("brew is not on PATH.")
    if sys.platform == "win32":
        pytest.skip("Homebrew does not run on Windows.")
    return tap


@pytest.fixture(scope="module")
def release(homebrew: str, tmp_path_factory: pytest.TempPathFactory) -> Tuple[Path, str]:
    version = importlib.metadata.version("harness-scaffold")
    source = ROOT / os.environ["HSCAFFOLD_FROZEN_ARCHIVE"]
    found = sorted(path for path in source.iterdir() if path.name.endswith(".tar.gz"))
    assert len(found) == 1
    archive = found[0]
    assert archive.name.startswith(f"hscaffold-{version}-")
    folder = tmp_path_factory.mktemp("release") / f"v{version}"
    folder.mkdir()
    shutil.copy2(archive, folder / archive.name)
    digest = hashlib.sha256((folder / archive.name).read_bytes()).hexdigest()
    (folder / "SHA256SUMS").write_text(f"{digest}  {archive.name}\n", encoding="utf-8", newline="\n")
    return folder, version


@pytest.fixture(scope="module")
def tap(homebrew: str, release: Tuple[Path, str]) -> Iterator[str]:
    created = run_brew(["tap-new", "--no-git", homebrew])
    try:
        assert created.returncode == 0, created.stdout + created.stderr
        located = run_brew(["--repository", homebrew])
        assert located.returncode == 0, located.stdout + located.stderr
        yield homebrew
    finally:
        run_brew(["uninstall", "--force", "hscaffold"])
        run_brew(["untap", "--force", homebrew])


@pytest.fixture(scope="module")
def write_formula(tap: str, release: Tuple[Path, str]) -> Callable[[Path], Path]:
    folder, version = release
    spec = importlib.util.spec_from_file_location("hscaffold_homebrew_formula", ROOT / "packaging/homebrew/formula.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    located = run_brew(["--repository", tap])
    formula_folder = Path(located.stdout.strip()) / "Formula"

    def write(archive_folder: Path) -> Path:
        return module.HomebrewFormula(version, folder / "SHA256SUMS", base_url=archive_folder.as_uri()).write(
            formula_folder
        )

    write(folder)
    return write
