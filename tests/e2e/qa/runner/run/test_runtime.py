from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.qa.runner.exception import SEQaRunnerRuntimeMissing
from tests.e2e.qa.runner.run.helpers import a_run, a_sample, execute


class TestMissingRuntime:
    def test_a_missing_runtime_stops_the_run_before_any_record_is_written(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        a_sample(tmp_path)
        empty = tmp_path / "empty-path"
        empty.mkdir()
        monkeypatch.setenv("PATH", str(empty))
        with pytest.raises(SEQaRunnerRuntimeMissing) as raised:
            execute(a_run(tmp_path, use_stand_in=False))
        assert "docker" in f"{raised.value.cause} {raised.value.action}"
        assert not list((tmp_path / "runs").rglob("run.json"))
