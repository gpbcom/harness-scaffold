from __future__ import annotations

from pathlib import Path

import pytest

from tests.e2e.qa.replay.run.run.helpers import build_project


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return build_project(tmp_path / "project")
