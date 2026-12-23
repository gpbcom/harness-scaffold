from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.replay.exception import (
    SEReplayArgumentInvalid,
    SEReplayEnvironmentAborted,
    SEReplayFingerprintUnknown,
    SEReplayScriptMissing,
)
from tests.e2e.qa.replay.replay.helpers import (
    SCRIPT,
    UnrestorableRunner,
    a_project,
    a_replay,
    a_report,
    ledger_bytes,
)


class TestUsage:
    @pytest.mark.parametrize(("fingerprint", "item"), [(None, None), ("bug-5c0d2f19a7e3b641", "42")])
    def test_neither_or_both_of_a_fingerprint_and_an_item_is_refused(
        self, tmp_path: Path, fingerprint: Optional[str], item: Optional[str]
    ) -> None:
        project = a_project(tmp_path / "project")
        with pytest.raises(SEReplayArgumentInvalid) as raised:
            a_replay(project, fingerprint=fingerprint, item=item)
        assert raised.value.EXIT_CODE == ExitCode.USAGE

    def test_an_unknown_fingerprint_is_refused_and_the_ledger_is_unchanged(self, tmp_path: Path) -> None:
        project = a_project(tmp_path / "project")
        before = ledger_bytes(project)
        with pytest.raises(SEReplayFingerprintUnknown):
            a_replay(project, fingerprint="bug-0000000000000000")
        assert ledger_bytes(project) == before

    def test_a_missing_script_is_refused_and_its_path_is_named(self, tmp_path: Path) -> None:
        project = a_project(tmp_path / "project")
        (project / SCRIPT).unlink()
        with pytest.raises(SEReplayScriptMissing) as raised:
            a_replay(project, fingerprint=a_report().fingerprint)
        assert SCRIPT in raised.value.cause

    def test_without_local_the_script_is_not_played_and_the_ledger_is_unchanged(self, tmp_path: Path) -> None:
        project = a_project(tmp_path / "project")
        before = ledger_bytes(project)
        with pytest.raises(SEReplayArgumentInvalid) as raised:
            a_replay(project, fingerprint=a_report().fingerprint, local=False)
        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert "isolated runner" in raised.value.cause
        assert not (project / "qa" / "runs").exists()
        assert ledger_bytes(project) == before

    def test_an_environment_that_cannot_be_restored_aborts_and_the_ledger_is_unchanged(self, tmp_path: Path) -> None:
        project = a_project(tmp_path / "project")
        before = ledger_bytes(project)
        with pytest.raises(SEReplayEnvironmentAborted):
            a_replay(project, fingerprint=a_report().fingerprint, runner=UnrestorableRunner(), environment=True)
        assert ledger_bytes(project) == before
