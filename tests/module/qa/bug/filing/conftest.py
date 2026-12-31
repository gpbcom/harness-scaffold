from __future__ import annotations

import copy
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Mapping, Optional, Sequence

import pytest
from pydantic import JsonValue

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.enums import BugState
from hscaffold.model.module.qa.bug.filing.enums import SinkKind
from hscaffold.model.module.qa.enums import ContractName, FindingKind, Impact, Severity
from hscaffold.module.qa.bug.body.body import BugBody
from hscaffold.module.qa.bug.filing.filing import BugFiling
from hscaffold.module.qa.bug.fingerprint.fingerprint import BugFingerprint
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.bug.sink.sink import BugSink
from hscaffold.module.qa.contract.contract import FleetContract


class ForeignSink(BugSink):
    """A sink that is neither a tool sink nor a file sink, and records every call it receives."""

    KIND: ClassVar[SinkKind] = SinkKind.TOOL

    def __init__(self, calls: List[str]) -> None:
        self.calls = calls

    def describe(self) -> str:
        self.calls.append("describe")
        return "foreign sink"

    async def check(self) -> None:
        self.calls.append("check")

    async def closed(self, remote: str) -> bool:
        self.calls.append("closed")
        return False

    async def file(
        self, report: BugReport, title: str, body: str, labels: List[str], attachments: Mapping[str, str]
    ) -> Optional[str]:
        self.calls.append("file")
        return "FOREIGN-1"


@pytest.fixture
def run_folder(tmp_path: Path) -> Path:
    folder = tmp_path / "run"
    (folder / "evidence").mkdir(parents=True)
    (folder / "evidence" / "response.txt").write_text("HTTP 200 and a plain body\n", encoding="utf-8")
    return folder


@pytest.fixture
def ledger_folder(tmp_path: Path) -> Path:
    return tmp_path / "ledger"


@pytest.fixture
def foreign_calls() -> List[str]:
    return []


@pytest.fixture
def foreign_sink(foreign_calls: List[str]) -> BugSink:
    return ForeignSink(foreign_calls)


@pytest.fixture
def make_finding() -> Callable[..., Dict[str, JsonValue]]:
    def make(
        symptom: str,
        kind: FindingKind = FindingKind.BUG,
        severity: Optional[Severity] = Severity.S2,
        impact: Optional[Impact] = None,
        run: str = "run-1",
        spec_refs: Sequence[str] = ("UC-A1-04",),
        evidence: Sequence[str] = ("evidence/response.txt",),
    ) -> Dict[str, JsonValue]:
        finding = copy.deepcopy(
            FleetContract(ContractName.BUG_REPORT).example().model_dump(mode="json", exclude_unset=True)
        )
        hashed = FindingKind.BUG if kind == FindingKind.NOT_YET_DELIVERED else kind
        fingerprint = BugFingerprint().compute(hashed, "UC-A1-04", "field-technician", "api:GET /orders/{id}", symptom)
        finding["fingerprint"] = fingerprint
        finding["kind"] = kind.value
        finding["severity"] = severity.value if severity and kind == FindingKind.BUG else None
        finding["impact"] = impact.value if impact else None
        finding["spec-refs"] = list(spec_refs)
        finding["evidence"] = list(evidence)
        finding["occurrences"] = [{"run": run, "build": "build-1.4.0-rc1", "date": "2027-03-02"}]
        finding["replay"] = BugFingerprint().replay(fingerprint)
        finding["state"] = BugState.NEW.value
        finding.pop("remote", None)
        return finding

    return make


@pytest.fixture
def filing(run_folder: Path, ledger_folder: Path) -> Callable[..., BugFiling]:
    def build(
        sink: BugSink,
        new_items_max: Optional[int] = None,
        known_ids: Optional[Sequence[str]] = None,
        dry_run: bool = False,
    ) -> BugFiling:
        return BugFiling(
            sink,
            BugLedger(ledger_folder),
            run_folder,
            new_items_max=new_items_max,
            known_ids=known_ids,
            dry_run=dry_run,
        )

    return build


@pytest.fixture
def ledger(ledger_folder: Path) -> BugLedger:
    return BugLedger(ledger_folder)


@pytest.fixture
def seed(ledger: BugLedger) -> Callable[..., BugReport]:
    def write(finding: Mapping[str, JsonValue], state: BugState, remote: Optional[str] = None) -> BugReport:
        data = dict(finding)
        data["state"] = state.value
        if remote:
            data["remote"] = remote
        report = BugReport.model_validate(data)
        ledger.write(report)
        return report

    return write


@pytest.fixture
def body() -> BugBody:
    return BugBody()
