from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from tests.module.adoption.capture.run.run.helpers import a_shot


@pytest.fixture
def shots() -> List[ApplicationShot]:
    return [a_shot("orders"), a_shot("settings", account="auditor"), a_shot("users", account=None), a_shot("about")]
