from __future__ import annotations

import json
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.qa.runner.enums import IncidentReason, RunStatus
from hscaffold.module.qa.runner.canary.canary import Canary
from hscaffold.module.qa.runner.exception import SEQaRunnerIsolationAborted
from hscaffold.module.qa.runner.run.incident.incident import IsolationIncident
from tests.e2e.qa.runner.run.helpers import (
    a_run,
    a_sample,
    an_input,
    execute,
    run_folder,
    run_folders,
    stored_record,
)


class TestIsolation:
    def test_the_canary_token_is_in_no_file_of_a_clean_run_folder(self, tmp_path: Path) -> None:
        run = execute(a_run(tmp_path))
        assert run.record is not None
        assert run.record.status is RunStatus.COMPLETED
        folder = run_folder(tmp_path, run.record)
        files: List[Path] = [path for path in folder.rglob("*") if path.is_file()]
        assert files
        assert all(Canary.PREFIX not in path.read_text(encoding="utf-8", errors="replace") for path in files)

    def test_a_canary_found_in_the_output_aborts_the_run(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        specs, code, _ = a_sample(tmp_path)
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_COPY", str(code / Canary.FILE_NAME))
        run_input = an_input(specs)
        run = a_run(tmp_path, run_input)
        with pytest.raises(SEQaRunnerIsolationAborted) as raised:
            execute(run)
        assert raised.value.reason is IncidentReason.CANARY_FOUND
        record = stored_record(tmp_path, run_input)
        assert record is not None
        assert (record.status, record.reason) == (RunStatus.ABORTED_ISOLATION, IncidentReason.CANARY_FOUND)
        assert record.incident_file is not None
        assert record.incident_file.endswith(Canary.FILE_NAME)
        folder = run_folder(tmp_path, record)
        incident = (folder / IsolationIncident.FILE_NAME).read_text(encoding="utf-8")
        assert Canary.FILE_NAME in incident
        assert "canary-found" in incident
        assert Canary.PREFIX not in incident
        assert not (folder / "verdicts.json").exists()
        assert not (folder / "report.md").exists()

    def test_the_canary_file_is_removed_from_the_code_folder_after_a_clean_run(self, tmp_path: Path) -> None:
        execute(a_run(tmp_path))
        assert not (tmp_path / "code" / Canary.FILE_NAME).exists()

    def test_the_canary_file_is_removed_from_the_code_folder_after_an_aborted_run(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_COPY", str(tmp_path / "code" / Canary.FILE_NAME))
        with pytest.raises(SEQaRunnerIsolationAborted):
            execute(a_run(tmp_path))
        assert not (tmp_path / "code" / Canary.FILE_NAME).exists()

    def test_a_bundle_holding_a_code_file_is_refused_before_the_container_starts(self, tmp_path: Path) -> None:
        specs, _, _ = a_sample(tmp_path)
        run_input = an_input(specs)
        (specs / "handler.py").write_text("print('code')\n", encoding="utf-8")
        with pytest.raises(SEQaRunnerIsolationAborted) as raised:
            execute(a_run(tmp_path, run_input))
        assert raised.value.reason is IncidentReason.CODE_FILE
        record = stored_record(tmp_path, run_input)
        assert record is not None
        assert (record.status, record.reason) == (RunStatus.ABORTED_ISOLATION, IncidentReason.CODE_FILE)
        folder = run_folder(tmp_path, record)
        assert not list(folder.rglob("arguments.json"))
        assert (folder / IsolationIncident.FILE_NAME).is_file()

    def test_another_checksum_is_refused(self, tmp_path: Path) -> None:
        specs, _, _ = a_sample(tmp_path)
        run_input = an_input(specs, {"spec-checksum": "0" * 64})
        with pytest.raises(SEQaRunnerIsolationAborted) as raised:
            execute(a_run(tmp_path, run_input))
        assert raised.value.reason is IncidentReason.CHECKSUM_MISMATCH
        record = stored_record(tmp_path, run_input)
        assert record is not None
        assert (record.status, record.reason) == (RunStatus.ABORTED_ISOLATION, IncidentReason.CHECKSUM_MISMATCH)
        assert not list(run_folder(tmp_path, record).rglob("arguments.json"))

    def test_the_container_is_removed_runs_as_non_root_and_mounts_the_specifications_read_only(
        self, tmp_path: Path
    ) -> None:
        run = execute(a_run(tmp_path))
        assert run.record is not None
        arguments = json.loads(
            (run_folder(tmp_path, run.record) / "output" / "arguments.json").read_text(encoding="utf-8")
        )
        assert "--rm" in arguments
        user = arguments[arguments.index("--user") + 1]
        assert not user.startswith("0:")
        assert user not in ("0", "root")
        assert any(isinstance(item, str) and "spec" in item and item.endswith(":ro") for item in arguments)

    @pytest.mark.parametrize("variable", ["GITHUB_TOKEN", "ANTHROPIC_API_KEY"])
    def test_a_credential_variable_never_reaches_the_container(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, variable: str
    ) -> None:
        monkeypatch.setenv(variable, "a-secret-value")
        run = execute(a_run(tmp_path))
        assert run.record is not None
        output = run_folder(tmp_path, run.record) / "output"
        assert variable not in (output / "environment.json").read_text(encoding="utf-8")
        assert variable not in (output / "arguments.json").read_text(encoding="utf-8")
        assert "a-secret-value" not in (output / "arguments.json").read_text(encoding="utf-8")

    def test_one_run_folder_is_made_for_a_run(self, tmp_path: Path) -> None:
        execute(a_run(tmp_path))
        assert len(run_folders(tmp_path)) == 1
