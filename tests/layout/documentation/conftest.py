from __future__ import annotations

# Standard library imports
import subprocess
import sys
from pathlib import Path
from typing import Tuple

# Third-party imports
import pytest

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture(scope="session")
def built_site(tmp_path_factory: pytest.TempPathFactory) -> Tuple[subprocess.CompletedProcess[str], Path]:
    site = tmp_path_factory.mktemp("documentation") / "site"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "mkdocs",
            "build",
            "--strict",
            "--config-file",
            str(ROOT / "mkdocs.yml"),
            "--site-dir",
            str(site),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=240,
        check=False,
    )
    return result, site
