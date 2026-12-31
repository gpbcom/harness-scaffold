from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.update.update.helpers import offer_workflow, pinned_workflow


@pytest.fixture
def offered_base(local_source: Callable[[str], LocalSource], root: Path) -> LocalSource:
    """A workflow base pack pinned at its first version, with a newer one offered by its local source."""
    source = pinned_workflow(local_source, root)
    offer_workflow(source)
    return source
