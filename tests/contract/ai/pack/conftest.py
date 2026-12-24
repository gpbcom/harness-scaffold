from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.ai.pack.fake.tool import PackStandInTool


@pytest.fixture(params=Registry().names(RegistryKind.AI_TOOL))
def adapter_name(request: pytest.FixtureRequest) -> str:
    name: str = request.param
    return name


@pytest.fixture
def adapter_names() -> List[str]:
    return Registry().names(RegistryKind.AI_TOOL)


@pytest.fixture
def record_path(tmp_path: Path) -> Path:
    return tmp_path / "record.jsonl"


@pytest.fixture
def worktree_folder(tmp_path: Path) -> Path:
    folder = tmp_path / "worktree"
    folder.mkdir()
    return folder


@pytest.fixture
def stand_in_adapter(
    tmp_path: Path, record_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Callable[[str], AiToolAdapter]:
    monkeypatch.setenv("PYTHONPATH", str(Path(__file__).resolve().parents[4]))
    monkeypatch.setenv(PackStandInTool.RECORD_VARIABLE, str(record_path))

    def build(name: str) -> AiToolAdapter:
        adapter_type = Registry().get(RegistryKind.AI_TOOL, name)
        assert issubclass(adapter_type, AiToolAdapter)
        code = (
            "import sys; from tests.contract.ai.pack.fake.tool import PackStandInTool; "
            "PackStandInTool().main(sys.argv[1:])"
        )
        folder = tmp_path / "bin" / name
        folder.mkdir(parents=True)
        if sys.platform == "win32":
            launcher = folder / f"{adapter_type.EXECUTABLE}.cmd"
            launcher.write_text(f'@echo off\r\n"{sys.executable}" -c "{code}" %*\r\n', encoding="utf-8")
        else:
            launcher = folder / adapter_type.EXECUTABLE
            launcher.write_text(f'#!/bin/sh\nexec "{sys.executable}" -c "{code}" "$@"\n', encoding="utf-8")
            launcher.chmod(0o755)
        monkeypatch.setenv(PackStandInTool.TOOL_VARIABLE, name)
        adapter: AiToolAdapter = adapter_type(executable=str(launcher))
        return adapter

    return build
