from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable, Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from tests.contract.ai.content.helpers import ENGINE, RANGE, VERSION
from tests.extension.registry.source.conftest import local_source
from tests.extension.registry.source.local_source import LocalSource

__all__ = ["local_source"]


@pytest.fixture
def packs(tmp_path: Path) -> PackSource:
    return PackSource(tmp_path / "packed", engine_version=ENGINE)


@pytest.fixture
def pack_repository(local_source: Callable[[str], LocalSource]) -> Callable[[str, Dict[str, str]], LocalSource]:
    """Build a local Git repository of one pack of a kind, with a signed tag."""

    def build(kind: str, files: Dict[str, str]) -> LocalSource:
        source = local_source(f"{kind}-pack").with_manifest(kind, "team-pack", RANGE)
        for path, text in files.items():
            source.with_file(path, text)
        return source.tag(VERSION)

    return build


@pytest.fixture
def preview_pack(
    packs: PackSource, pack_repository: Callable[[str, Dict[str, str]], LocalSource]
) -> Callable[[str, Dict[str, str]], PackPreview]:
    def build(kind: str, files: Dict[str, str]) -> PackPreview:
        source = pack_repository(kind, files)
        return run(packs.preview(PackKind(kind), source.url, VERSION))

    return build


@pytest.fixture
def installed_root(packs: PackSource, preview_pack: Callable[[str, Dict[str, str]], PackPreview]) -> Callable:
    """Install one pack of a kind and give the root of the project that pins it."""

    def build(kind: str, files: Dict[str, str]) -> Path:
        packs.install(preview_pack(kind, files))
        return packs.root

    return build


@pytest.fixture
def bare_root(tmp_path: Path) -> Path:
    """A project with no pack, to compare the harness's own files with."""
    return tmp_path / "bare"
