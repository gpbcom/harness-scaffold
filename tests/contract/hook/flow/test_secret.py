from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from tests.contract.hook.contract import HookContract


class TestSecret:
    def test_a_credential_planted_in_the_environment_and_the_event_is_in_no_output_and_no_log(
        self,
        mapping: HookMapping,
        contract: HookContract,
        folder: Path,
        caplog: pytest.LogCaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        contract.check_no_secret(mapping, folder, caplog, monkeypatch)
