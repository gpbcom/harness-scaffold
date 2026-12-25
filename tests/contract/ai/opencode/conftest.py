from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Callable, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from tests.contract.ai.opencode.stand_in import OpenCodeStandIn


@pytest.fixture
def opencode_record(tmp_path: Path) -> Path:
    return tmp_path / "record.jsonl"


@pytest.fixture
def opencode_worktree(tmp_path: Path) -> Path:
    folder = tmp_path / "worktree"
    folder.mkdir()
    return folder


@pytest.fixture
def opencode_executable(tmp_path: Path, opencode_record: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    monkeypatch.setenv("PYTHONPATH", str(Path(__file__).resolve().parents[4]))
    monkeypatch.setenv(OpenCodeStandIn.RECORD_VARIABLE, str(opencode_record))
    monkeypatch.setenv(OpenCodeStandIn.MODE_VARIABLE, "answer")
    code = (
        "import sys; from tests.contract.ai.opencode.stand_in import OpenCodeStandIn; "
        "OpenCodeStandIn().main(sys.argv[1:])"
    )
    folder = tmp_path / "bin"
    folder.mkdir()
    if sys.platform == "win32":
        launcher = folder / "opencode.cmd"
        launcher.write_text(f'@echo off\r\n"{sys.executable}" -c "{code}" %*\r\n', encoding="utf-8")
    else:
        launcher = folder / "opencode"
        launcher.write_text(f'#!/bin/sh\nexec "{sys.executable}" -c "{code}" "$@"\n', encoding="utf-8")
        launcher.chmod(0o755)
    return str(launcher)


@pytest.fixture
def opencode_adapter(opencode_executable: str) -> Callable[[Optional[str]], OpenCodeAdapter]:
    def build(provider: Optional[str]) -> OpenCodeAdapter:
        return OpenCodeAdapter(executable=opencode_executable, provider=provider)

    return build
