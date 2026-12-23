from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.bug.filing.entry.entry import FilingEntry
from hscaffold.model.module.qa.bug.filing.entry.exception import (
    SEFilingEntryInvalidFingerprint,
    SEFilingEntryInvalidKind,
    SEFilingEntryInvalidRemote,
    SEFilingEntryInvalidReplay,
    SEFilingEntryInvalidSeverity,
    SEFilingEntryInvalidSpecRef,
    SEFilingEntryInvalidStatus,
    SEFilingEntryInvalidTitle,
    SEFilingEntryReplayMismatch,
    SEInvalidFilingEntryException,
)
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus
from hscaffold.model.module.qa.enums import FindingKind, Severity

FINGERPRINT = "bug-5c0d2f19a7e3b641"


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "fingerprint": FINGERPRINT,
        "kind": "bug",
        "status": "filed",
        "title": "The page stays blank",
        "replay": f"hscaffold qa replay {FINGERPRINT}",
    }
    data.update(changes)
    return data


def an_entry(**changes: JsonValue) -> FilingEntry:
    return FilingEntry.model_validate(a_data(**changes))


class TestFilingEntry:
    def test_defaults(self) -> None:
        entry = an_entry()
        assert entry.severity is None
        assert entry.spec_ref is None
        assert entry.remote is None
        assert FilingEntry.FINGERPRINT_PATTERN == r"^(bug|ux|amb|td)-[0-9a-f]{16}$"

    def test_full_valid_construction(self) -> None:
        entry = FilingEntry(
            fingerprint=FINGERPRINT,
            kind=FindingKind.BUG,
            status=FilingStatus.HELD,
            severity=Severity.S2,
            spec_ref="UC-F8-05",
            title="  The page stays blank  ",
            remote="PROJ-132",
            replay=f"hscaffold qa replay {FINGERPRINT}",
        )
        assert entry.kind is FindingKind.BUG
        assert entry.status is FilingStatus.HELD
        assert entry.severity is Severity.S2
        assert entry.spec_ref == "UC-F8-05"
        assert entry.title == "The page stays blank"
        assert entry.remote == "PROJ-132"

    @pytest.mark.parametrize(
        ("field", "default"),
        [("severity", None), ("spec-ref", None), ("remote", None)],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        entry = an_entry(**{field: None})
        assert getattr(entry, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("fingerprint", "", SEFilingEntryInvalidFingerprint),
            ("fingerprint", "bug-xyz", SEFilingEntryInvalidFingerprint),
            ("fingerprint", "BUG-5C0D2F19A7E3B641", SEFilingEntryInvalidFingerprint),
            ("fingerprint", 3, SEFilingEntryInvalidFingerprint),
            ("fingerprint", True, SEFilingEntryInvalidFingerprint),
            ("fingerprint", None, SEFilingEntryInvalidFingerprint),
            ("kind", "unknown", SEFilingEntryInvalidKind),
            ("kind", 3, SEFilingEntryInvalidKind),
            ("kind", True, SEFilingEntryInvalidKind),
            ("kind", None, SEFilingEntryInvalidKind),
            ("status", "archived", SEFilingEntryInvalidStatus),
            ("status", 3, SEFilingEntryInvalidStatus),
            ("status", True, SEFilingEntryInvalidStatus),
            ("status", None, SEFilingEntryInvalidStatus),
            ("severity", "S5", SEFilingEntryInvalidSeverity),
            ("severity", 1, SEFilingEntryInvalidSeverity),
            ("severity", True, SEFilingEntryInvalidSeverity),
            ("spec-ref", "not an id", SEFilingEntryInvalidSpecRef),
            ("spec-ref", "", SEFilingEntryInvalidSpecRef),
            ("spec-ref", 3, SEFilingEntryInvalidSpecRef),
            ("title", "", SEFilingEntryInvalidTitle),
            ("title", "   ", SEFilingEntryInvalidTitle),
            ("title", 3, SEFilingEntryInvalidTitle),
            ("title", True, SEFilingEntryInvalidTitle),
            ("title", None, SEFilingEntryInvalidTitle),
            ("remote", "", SEFilingEntryInvalidRemote),
            ("remote", "   ", SEFilingEntryInvalidRemote),
            ("remote", 3, SEFilingEntryInvalidRemote),
            ("remote", True, SEFilingEntryInvalidRemote),
            ("replay", "", SEFilingEntryInvalidReplay),
            ("replay", "   ", SEFilingEntryInvalidReplay),
            ("replay", 3, SEFilingEntryInvalidReplay),
            ("replay", True, SEFilingEntryInvalidReplay),
            ("replay", None, SEFilingEntryInvalidReplay),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_entry(**{field: bad})

    def test_a_replay_without_the_fingerprint_is_refused(self) -> None:
        with pytest.raises(SEFilingEntryReplayMismatch):
            an_entry(replay="hscaffold qa replay bug-0000000000000000")

    def test_strings_are_stripped(self) -> None:
        entry = an_entry(remote="  PROJ-1  ", fingerprint=f"  {FINGERPRINT}  ")
        assert entry.remote == "PROJ-1"
        assert entry.fingerprint == FINGERPRINT

    @pytest.mark.parametrize("status", [status.value for status in FilingStatus])
    def test_a_status_is_accepted_as_its_value(self, status: str) -> None:
        assert an_entry(status=status).status == FilingStatus(status)

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_entry().status = FilingStatus.HELD

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_entry(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        bases: List[type] = [SEFilingEntryInvalidTitle, SEFilingEntryReplayMismatch]
        for exception in bases:
            assert issubclass(exception, SEInvalidFilingEntryException)
        assert issubclass(SEInvalidFilingEntryException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        entry = an_entry(severity="S1", **{"spec-ref": "UC-F8-05", "remote": "PROJ-2"})
        dumped = entry.model_dump(by_alias=True)
        assert dumped["spec-ref"] == "UC-F8-05"
        assert FilingEntry.model_validate(dumped) == entry
        assert FilingEntry.model_validate_json(entry.model_dump_json(by_alias=True)) == entry
