from __future__ import annotations

from pathlib import Path
from typing import Callable

import pytest

from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject


@pytest.fixture
def pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]:
    return RulePackProject.trust(tmp_path, monkeypatch)
