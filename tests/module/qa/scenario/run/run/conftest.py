from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from tests.module.qa.scenario.run.run.helpers import sample_project


@pytest.fixture
def project(tmp_path: Path) -> Dict[str, Path]:
    return sample_project(tmp_path)
