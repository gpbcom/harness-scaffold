from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.module.qa.enums import FindingKind, PersonaVerdict, ReleaseStatus
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts
from hscaffold.model.module.qa.verdict.entry.entry import PersonaVerdictEntry
from hscaffold.model.module.qa.verdict.exception import (
    SEInvalidVerdictException,
    SEVerdictInvalidCounts,
    SEVerdictInvalidPersonaVerdicts,
    SEVerdictInvalidReleaseStatus,
    SEVerdictInvalidRunId,
    SEVerdictStatusMismatch,
)
from hscaffold.model.module.qa.verdict.model import VerdictModel

RUN_ID = "1.4-7c21e0a94b1f-a1"


def a_model(changes: Optional[Dict[str, JsonValue]] = None) -> VerdictModel:
    data: Dict[str, JsonValue] = {
        "run-id": RUN_ID,
        "persona-verdicts": {"buyer": "usable"},
        "release-status": "pass",
        "counts": {},
    }
    data.update(changes or {})
    return VerdictModel.model_validate(data)


class TestVerdictModel:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            VerdictModel.model_validate({})

    @pytest.mark.parametrize("field", ["run-id", "persona-verdicts", "release-status", "counts"])
    def test_a_missing_key_is_located_at_the_kebab_case_key(self, field: str) -> None:
        data: Dict[str, JsonValue] = {
            "run-id": RUN_ID,
            "persona-verdicts": {},
            "release-status": "pass",
            "counts": {},
        }
        del data[field]
        with pytest.raises(ValidationError) as caught:
            VerdictModel.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_the_unrated_marker_is_unrated(self) -> None:
        assert VerdictModel.UNRATED == "unrated"

    def test_full_valid_construction(self) -> None:
        model = VerdictModel(
            run_id=RUN_ID,
            persona_verdicts=[
                PersonaVerdictEntry(persona_id="buyer", verdict=PersonaVerdict.USABLE_WITH_WORKAROUNDS),
                PersonaVerdictEntry(persona_id="clerk", verdict=PersonaVerdict.USABLE),
            ],
            release_status=ReleaseStatus.PASS_WITH_FINDINGS,
            counts=FindingCounts(bug=[CountEntry(key="S2", count=1)], ambiguity=[CountEntry(key="unrated", count=2)]),
        )
        assert model.run_id == RUN_ID
        assert model.persona_verdicts == [
            PersonaVerdictEntry(persona_id="buyer", verdict=PersonaVerdict.USABLE_WITH_WORKAROUNDS),
            PersonaVerdictEntry(persona_id="clerk", verdict=PersonaVerdict.USABLE),
        ]
        assert model.release_status is ReleaseStatus.PASS_WITH_FINDINGS
        assert model.counts.counts_for(FindingKind.BUG) == [CountEntry(key="S2", count=1)]
        assert model.counts.counts_for(FindingKind.AMBIGUITY) == [CountEntry(key="unrated", count=2)]
        assert model.counts.counts_for(FindingKind.TEST_DEFECT) == []

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEVerdictInvalidCounts):
            a_model({"counts": None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("run-id", "", SEVerdictInvalidRunId),
            ("run-id", None, SEVerdictInvalidRunId),
            ("run-id", 3, SEVerdictInvalidRunId),
            ("run-id", "1.4-7c21e0a94b1f", SEVerdictInvalidRunId),
            ("run-id", "1.4-7C21E0A94B1F-a1", SEVerdictInvalidRunId),
            ("run-id", "1.4-7c21e0a94b1-a1", SEVerdictInvalidRunId),
            ("run-id", "1.4-7c21e0a94b1f-a0", SEVerdictInvalidRunId),
            ("run-id", "1.4-7c21e0a94b1f-a01", SEVerdictInvalidRunId),
            ("run-id", "1.4 -7c21e0a94b1f-a1", SEVerdictInvalidRunId),
            ("persona-verdicts", None, SEVerdictInvalidPersonaVerdicts),
            ("persona-verdicts", ["buyer"], SEVerdictInvalidPersonaVerdicts),
            ("persona-verdicts", [{"persona-id": "buyer"}], SEVerdictInvalidPersonaVerdicts),
            ("persona-verdicts", [{"persona-id": "Buyer", "verdict": "usable"}], SEVerdictInvalidPersonaVerdicts),
            (
                "persona-verdicts",
                [{"persona-id": "buyer", "verdict": "usable"}, {"persona-id": "buyer", "verdict": "not-usable"}],
                SEVerdictInvalidPersonaVerdicts,
            ),
            ("persona-verdicts", {"Buyer": "usable"}, SEVerdictInvalidPersonaVerdicts),
            ("persona-verdicts", {"": "usable"}, SEVerdictInvalidPersonaVerdicts),
            ("persona-verdicts", {"buyer": "great"}, SEVerdictInvalidPersonaVerdicts),
            ("persona-verdicts", {"buyer": 3}, SEVerdictInvalidPersonaVerdicts),
            ("release-status", None, SEVerdictInvalidReleaseStatus),
            ("release-status", "unknown", SEVerdictInvalidReleaseStatus),
            ("release-status", "", SEVerdictInvalidReleaseStatus),
            ("release-status", 3, SEVerdictInvalidReleaseStatus),
            ("counts", [], SEVerdictInvalidCounts),
            ("counts", {"unknown": {"S1": 1}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"low": 1}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"unrated": 1}}, SEVerdictInvalidCounts),
            ("counts", {"usability-issue": {"S1": 1}}, SEVerdictInvalidCounts),
            ("counts", {"ambiguity": {"S1": 1}}, SEVerdictInvalidCounts),
            ("counts", {"test-defect": {"high": 1}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"S2": -1}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"S2": True}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"S2": "1"}}, SEVerdictInvalidCounts),
            ("counts", {"bug": 1}, SEVerdictInvalidCounts),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_model({field: bad})

    @pytest.mark.parametrize(
        "personas",
        [
            {"buyer": "usable"},
            [PersonaVerdictEntry(persona_id="buyer", verdict=PersonaVerdict.USABLE)],
            [{"persona-id": "buyer", "verdict": "usable"}],
        ],
    )
    def test_persona_verdicts_are_read_from_a_mapping_or_from_entries(self, personas: JsonValue) -> None:
        model = VerdictModel.model_validate(
            {"run-id": RUN_ID, "persona-verdicts": personas, "release-status": "pass", "counts": {}}
        )
        assert model.persona_verdicts == [PersonaVerdictEntry(persona_id="buyer", verdict=PersonaVerdict.USABLE)]

    @pytest.mark.parametrize(
        "counts", [{"bug": {"S2": 1}}, FindingCounts(bug=[CountEntry(key="S2", count=1)])], ids=["mapping", "model"]
    )
    def test_counts_are_read_from_a_mapping_or_from_the_model(self, counts: JsonValue) -> None:
        model = VerdictModel.model_validate(
            {"run-id": RUN_ID, "persona-verdicts": {}, "release-status": "pass", "counts": counts}
        )
        assert model.counts == FindingCounts(bug=[CountEntry(key="S2", count=1)])

    def test_the_maps_are_dumped_as_mappings_with_absent_kinds_left_out(self) -> None:
        model = a_model({"persona-verdicts": {"clerk": "usable", "buyer": "usable"}, "counts": {"bug": {"S3": 1}}})
        dumped = model.model_dump(mode="json", by_alias=True)
        assert list(dumped["persona-verdicts"].items()) == [("clerk", "usable"), ("buyer", "usable")]
        assert dumped["counts"] == {"bug": {"S3": 1}}

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_model({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_model().run_id = "x"

    def test_the_fields_are_also_read_by_name(self) -> None:
        model = VerdictModel.model_validate(
            {"run_id": RUN_ID, "persona_verdicts": {}, "release_status": "pass", "counts": {}}
        )
        assert model.run_id == RUN_ID

    @pytest.mark.parametrize(
        ("kind", "inner"),
        [
            ("bug", "S1"),
            ("bug", "S4"),
            ("usability-issue", "low"),
            ("usability-issue", "high"),
            ("ambiguity", "unrated"),
            ("test-defect", "unrated"),
            ("not-yet-delivered", "unrated"),
        ],
    )
    def test_counts_accept_the_inner_keys_of_their_kind(self, kind: str, inner: str) -> None:
        counts = a_model({"counts": {kind: {inner: 0}}}).counts
        assert counts.counts_for(FindingKind(kind)) == [CountEntry(key=inner, count=0)]

    @pytest.mark.parametrize(
        ("status", "personas", "counts", "accepted"),
        [
            ("pass", {"buyer": "usable"}, {}, True),
            ("pass", {"buyer": "usable", "clerk": "not-applicable"}, {}, True),
            ("pass", {}, {}, True),
            ("pass", {"buyer": "usable"}, {"bug": {"S2": 3}}, True),
            ("pass", {"buyer": "usable"}, {"bug": {"S1": 1}}, False),
            ("pass", {"buyer": "usable"}, {"bug": {"S1": 0}}, True),
            ("pass", {"buyer": "not-usable"}, {}, False),
            ("pass", {"buyer": "usable-with-workarounds"}, {}, False),
            ("pass-with-findings", {"buyer": "usable-with-workarounds"}, {}, True),
            ("pass-with-findings", {"buyer": "usable"}, {}, True),
            ("pass-with-findings", {"buyer": "usable-with-workarounds"}, {"bug": {"S1": 1}}, False),
            ("pass-with-findings", {"buyer": "not-usable"}, {}, False),
            ("blocked", {"buyer": "usable"}, {"bug": {"S1": 2}}, True),
            ("blocked", {"buyer": "not-usable"}, {}, True),
            ("blocked", {"buyer": "usable"}, {}, False),
            ("blocked", {"buyer": "usable-with-workarounds"}, {"bug": {"S2": 1}}, False),
            ("blocked", {"buyer": "not-applicable"}, {"bug": {"S1": 0}}, False),
            ("aborted", {"buyer": "usable"}, {}, True),
            ("aborted", {"buyer": "not-usable"}, {"bug": {"S1": 1}}, True),
            ("aborted", {}, {}, True),
        ],
    )
    def test_the_status_agrees_with_the_findings(
        self, status: str, personas: JsonValue, counts: JsonValue, accepted: bool
    ) -> None:
        changes: Dict[str, JsonValue] = {"release-status": status, "persona-verdicts": personas, "counts": counts}
        if accepted:
            assert a_model(changes).release_status == ReleaseStatus(status)
        else:
            with pytest.raises(SEVerdictStatusMismatch):
                a_model(changes)

    def test_the_mismatch_message_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEVerdictStatusMismatch) as caught:
            a_model({"release-status": "blocked"})
        assert "release-status" in str(caught.value)

    @pytest.mark.parametrize(
        "exception",
        [
            SEVerdictInvalidCounts,
            SEVerdictInvalidPersonaVerdicts,
            SEVerdictInvalidReleaseStatus,
            SEVerdictInvalidRunId,
            SEVerdictStatusMismatch,
        ],
    )
    def test_each_verdict_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidVerdictException)
        assert issubclass(SEInvalidVerdictException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        model = a_model(
            {
                "persona-verdicts": {"buyer": "usable-with-workarounds"},
                "release-status": "pass-with-findings",
                "counts": {"bug": {"S2": 1}, "usability-issue": {"low": 2}},
            }
        )
        dumped = model.model_dump(by_alias=True)
        assert "run-id" in dumped
        assert VerdictModel.model_validate(dumped) == model
        assert VerdictModel.model_validate_json(model.model_dump_json(by_alias=True)) == model
