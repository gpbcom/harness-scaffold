from __future__ import annotations

# Standard library imports
from typing import Callable, Optional

# Third-party imports
import pytest

# First-party imports
from tests.extension.registry.source.local_source import LocalSource


@pytest.fixture
def pack_of(local_source: Callable[[str], LocalSource]) -> Callable[[str, str, str, Optional[str]], LocalSource]:
    """Build a local Git pack of one unsigned tag, whose manifest may declare ``extends``."""

    def build(kind: str, name: str, version: str, extends: Optional[str] = None) -> LocalSource:
        manifest = f"kind: {kind}\nname: {name}\nengine: '>=0.4,<0.6'\n"
        if extends is not None:
            manifest += f"extends: '{extends}'\n"
        source = local_source(f"{kind}-{name}").with_file(LocalSource.MANIFEST, manifest)
        return source.with_file("rules/one.md", f"{name}\n").tag(version, "none")

    return build
