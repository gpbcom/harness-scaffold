from __future__ import annotations

# Standard library imports
import datetime
import os
from pathlib import Path
from typing import ClassVar

# Third-party imports
import pytest

# First-party imports
from tests.ci.release.benchmark.check import ReleaseBenchmarkCheck
from tests.ci.release.probe.probe import UrlProbe


@pytest.mark.skipif(
    not os.environ.get("HSCAFFOLD_RELEASE_VERSION", "").strip(),
    reason="Only release.yml runs this gate, with HSCAFFOLD_RELEASE_VERSION set.",
)
class TestReleaseBenchmark:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]

    def test_the_published_benchmark_may_be_released(self) -> None:
        version = os.environ["HSCAFFOLD_RELEASE_VERSION"].strip()
        date = os.environ.get("HSCAFFOLD_RELEASE_DATE", "").strip()
        released = datetime.date.fromisoformat(date) if date else datetime.datetime.now(datetime.UTC).date()

        problems = ReleaseBenchmarkCheck(self.ROOT, version, released, UrlProbe()).problems()

        assert problems == [], "\n".join(problems)
