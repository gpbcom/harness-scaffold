from __future__ import annotations

from pathlib import Path

import pytest

from tests.module.spec.freshness.freshness.helpers import FreshnessProject


@pytest.fixture
def project(tmp_path: Path) -> FreshnessProject:
    return FreshnessProject(tmp_path)
