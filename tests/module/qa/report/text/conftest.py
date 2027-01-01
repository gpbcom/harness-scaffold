from __future__ import annotations

from typing import Callable, Dict, List, Optional, Union

import pytest
from pydantic import BaseModel, JsonValue

from hscaffold.model.core.entry.group.group import CountGroup
from hscaffold.model.module.qa.bug.filing.entry.entry import FilingEntry
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus, SinkKind
from hscaffold.model.module.qa.bug.filing.summary.summary import FilingSummary
from hscaffold.model.module.qa.enums import (
    ContractName,
    FindingKind,
    PersonaVerdict,
    ReleaseStatus,
    Severity,
)
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts
from hscaffold.model.module.qa.verdict.entry.entry import PersonaVerdictEntry
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.contract.contract import FleetContract

MakeVerdict = Callable[[Dict[str, Union[JsonValue, BaseModel]]], RunVerdict]


def a_fingerprint(prefix: str, number: int) -> str:
    return f"{prefix}-{number:016x}"


@pytest.fixture
def make_verdict() -> MakeVerdict:
    def build(update: Dict[str, Union[JsonValue, BaseModel]]) -> RunVerdict:
        loaded = FleetContract(ContractName.VERDICT).example()
        assert isinstance(loaded, RunVerdict)
        converted: Dict[str, Union[JsonValue, BaseModel, List[PersonaVerdictEntry], List[CountGroup]]] = {**update}
        if "persona_verdicts" in update:
            verdicts = update["persona_verdicts"]
            assert not isinstance(verdicts, BaseModel)
            converted["persona_verdicts"] = loaded.validate_persona_verdicts(verdicts)
        if "counts" in update:
            counts = update["counts"]
            assert isinstance(counts, FindingCounts) or not isinstance(counts, BaseModel)
            converted["counts"] = loaded.validate_counts(counts)
        if "cost" in update:
            cost = update["cost"]
            assert not isinstance(cost, BaseModel)
            converted["cost"] = loaded.validate_cost(cost)
        return loaded.model_copy(update=converted)

    return build


@pytest.fixture
def verdict(make_verdict: MakeVerdict) -> RunVerdict:
    return make_verdict(
        {
            "persona_verdicts": {
                "office-clerk": PersonaVerdict.USABLE_WITH_WORKAROUNDS,
                "field-technician": PersonaVerdict.NOT_USABLE,
            },
            "release_status": ReleaseStatus.BLOCKED,
            "counts": {FindingKind.BUG: {"S1": 1}},
            "cost": {
                "judge": {"model-b": 1500, "model-a": 2500},
                "run": {"model-a": 12000},
            },
        }
    )


@pytest.fixture
def make_entry() -> Callable[..., FilingEntry]:
    def build(
        prefix: str,
        number: int,
        status: FilingStatus,
        kind: FindingKind = FindingKind.BUG,
        severity: Optional[Severity] = Severity.S1,
        spec_ref: Optional[str] = "UC-F1-04",
        title: str = "Quote total is wrong",
        remote: Optional[str] = "#12",
    ) -> FilingEntry:
        fingerprint = a_fingerprint(prefix, number)
        data: Dict[str, JsonValue] = {
            "fingerprint": fingerprint,
            "kind": kind.value,
            "status": status.value,
            "severity": severity.value if severity else None,
            "spec-ref": spec_ref,
            "title": title,
            "remote": remote,
            "replay": f"hscaffold qa replay {fingerprint}",
        }
        return FilingEntry.model_validate(data)

    return build


@pytest.fixture
def make_summary() -> Callable[..., FilingSummary]:
    def build(
        entries: List[FilingEntry],
        cap: int = 50,
        cap_reached: Optional[bool] = None,
        tool: str = "GitHub Issues",
        sink: SinkKind = SinkKind.TOOL,
        dry_run: bool = False,
        interrupted: bool = False,
        unclassified: Optional[List[str]] = None,
    ) -> FilingSummary:
        held = any(entry.status is FilingStatus.HELD for entry in entries)
        refused: List[JsonValue] = [*(unclassified or [])]
        data: Dict[str, JsonValue] = {
            "sink": sink.value,
            "tool": tool,
            "cap": cap,
            "cap-reached": held if cap_reached is None else cap_reached,
            "dry-run": dry_run,
            "interrupted": interrupted,
            "entries": [entry.model_dump(by_alias=True, mode="json") for entry in entries],
            "unclassified": refused,
        }
        return FilingSummary.model_validate(data)

    return build


@pytest.fixture
def filed_bug(make_entry: Callable[..., FilingEntry]) -> FilingEntry:
    return make_entry("bug", 0xAAAA, FilingStatus.FILED)


@pytest.fixture
def filed_usability_issue(make_entry: Callable[..., FilingEntry]) -> FilingEntry:
    return make_entry(
        "ux",
        0xBBBB,
        FilingStatus.FILED,
        kind=FindingKind.USABILITY_ISSUE,
        severity=None,
        spec_ref=None,
        title="The save button hides",
        remote="#13",
    )


@pytest.fixture
def seen_again_bug(make_entry: Callable[..., FilingEntry]) -> FilingEntry:
    return make_entry("bug", 0xCCCC, FilingStatus.SEEN_AGAIN, severity=Severity.S2, title="Totals drift", remote="#7")


@pytest.fixture
def held_bug(make_entry: Callable[..., FilingEntry]) -> FilingEntry:
    return make_entry("bug", 0xEEEE, FilingStatus.HELD, remote=None)


@pytest.fixture
def not_filed_test_defect(make_entry: Callable[..., FilingEntry]) -> FilingEntry:
    return make_entry(
        "td",
        0xDDDD,
        FilingStatus.NOT_FILED,
        kind=FindingKind.TEST_DEFECT,
        severity=None,
        title="Script clicks the wrong id",
        remote=None,
    )


@pytest.fixture
def wont_fix_bug(make_entry: Callable[..., FilingEntry]) -> FilingEntry:
    return make_entry("bug", 0x1111, FilingStatus.WONT_FIX, title="Old rounding")


@pytest.fixture
def duplicate_bug(make_entry: Callable[..., FilingEntry]) -> FilingEntry:
    return make_entry("bug", 0x2222, FilingStatus.DUPLICATE, title="Same as another")


@pytest.fixture
def unclassified() -> List[str]:
    return ["#2: SEJudgeRefusal"]


@pytest.fixture
def summary(
    make_summary: Callable[..., FilingSummary],
    filed_bug: FilingEntry,
    filed_usability_issue: FilingEntry,
    seen_again_bug: FilingEntry,
    not_filed_test_defect: FilingEntry,
) -> FilingSummary:
    return make_summary([filed_bug, filed_usability_issue, seen_again_bug, not_filed_test_defect])
