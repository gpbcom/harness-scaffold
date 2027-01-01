from __future__ import annotations

# Standard library imports
import os
from pathlib import Path
from typing import ClassVar

# Third-party imports
import pytest

# First-party imports
from tests.ci.release.link.check import PublishedLinks
from tests.ci.release.probe.probe import UrlProbe


@pytest.mark.skipif(
    os.environ.get("HSCAFFOLD_RELEASE_PUBLISHED") != "true",
    reason="Only release.yml runs this gate, after publication, with HSCAFFOLD_RELEASE_PUBLISHED=true.",
)
class TestPublishedLinks:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]

    def test_every_published_link_of_the_readme_answers(self) -> None:
        failures = PublishedLinks(self.ROOT / "README.md").failures(UrlProbe())

        assert failures == [], "\n".join(failures)
