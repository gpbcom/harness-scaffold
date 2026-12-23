from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.model.module.qa.enums import ContractName, ReleaseStatus
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.verdict.store.store import VerdictStore


@pytest.fixture
def verdict() -> RunVerdict:
    loaded = FleetContract(ContractName.VERDICT).load(FleetContract(ContractName.VERDICT).example(), "seed")
    assert isinstance(loaded, RunVerdict)
    return loaded


@pytest.fixture
def folder(tmp_path: Path, verdict: RunVerdict) -> Path:
    run_folder = tmp_path / "run-folder"
    VerdictStore().write(run_folder, verdict)
    return run_folder


@pytest.fixture
def aborted_folder(tmp_path: Path, verdict: RunVerdict) -> Path:
    run_folder = tmp_path / "aborted-folder"
    aborted = verdict.model_copy(update={"release_status": ReleaseStatus.ABORTED})
    VerdictStore().write(run_folder, aborted)
    return run_folder


@pytest.fixture
def ledger_folder(tmp_path: Path) -> Path:
    return tmp_path / "ledger"


@pytest.fixture
def findings() -> List[Dict[str, JsonValue]]:
    built: List[Dict[str, JsonValue]] = []
    for symptom in ("the new line is added", "the total is wrong"):
        finding = FleetContract(ContractName.BUG_REPORT).example()
        fingerprint = "bug-" + sha256(symptom.encode("utf-8")).hexdigest()[:16]
        finding["fingerprint"] = fingerprint
        finding["replay"] = "hscaffold qa replay " + fingerprint
        finding["state"] = "new"
        del finding["remote"]
        built.append(finding)
    return built
