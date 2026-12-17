from __future__ import annotations

from pathlib import Path

import pytest

from tests.module.setup.interview.catalog.catalog.helpers import CatalogFolders


@pytest.fixture
def folders(tmp_path: Path) -> CatalogFolders:
    return CatalogFolders(tmp_path)


@pytest.fixture
def written(folders: CatalogFolders) -> CatalogFolders:
    folders.write_all()
    return folders
