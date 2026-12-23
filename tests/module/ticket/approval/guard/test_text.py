from __future__ import annotations

# Standard library imports
import re
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.module.ticket.approval.guard.helpers import a_config, a_guard, a_record


class TestText:
    @pytest.fixture
    def config(self, root: Path) -> HarnessConfig:
        return a_config(root)

    @pytest.fixture
    def solo_config(self, root: Path) -> HarnessConfig:
        return a_config(root, team=False)

    def test_the_event_names_the_person_the_role_and_the_time(self, root: Path, config: HarnessConfig) -> None:
        assert a_guard(root, "ana", config).event(a_record()) == "Plan approved by ana (lead) at 2026-12-03T10:42:00Z"

    def test_the_line_names_the_person_and_the_role(self, root: Path, config: HarnessConfig) -> None:
        assert a_guard(root, "ana", config).line(a_record()) == "plan approved by ana (lead)"

    def test_the_hash_is_sha256_and_the_same_for_the_same_text(self, root: Path, config: HarnessConfig) -> None:
        guard = a_guard(root, "ana", config)
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", guard.hash_of("plan"))
        assert guard.hash_of("plan") == guard.hash_of("plan")
        assert guard.hash_of("plan") != guard.hash_of("plans")
