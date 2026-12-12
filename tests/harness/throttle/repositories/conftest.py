from __future__ import annotations

# Standard library imports
import contextlib
import os
import signal
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from tests.harness.throttle.repositories.helpers import holders_in, shared_folder


@pytest.fixture
def shared(tmp_path: Path) -> Iterator[Path]:
    """Give a test the folder both repositories share, and kill the holders it leaves running."""
    folder = shared_folder(tmp_path)
    yield folder
    for pid in holders_in(folder).values():
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)
