from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta, timezone
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.model.module.ticket.approval.record.exception import (
    SEApprovalRecordInvalidAccount,
    SEApprovalRecordInvalidAt,
    SEApprovalRecordInvalidKind,
    SEApprovalRecordInvalidPerson,
    SEApprovalRecordInvalidRole,
    SEApprovalRecordInvalidSubject,
    SEApprovalRecordInvalidSubjectHash,
    SEInvalidApprovalRecordException,
)
from hscaffold.model.module.ticket.approval.record.record import ApprovalRecord

_HASH = "sha256:" + "ab12" * 16


def _record() -> Dict[str, JsonValue]:
    return {
        "kind": "plan",
        "subject": "T6.09",
        "person": "ana",
        "role": "lead",
        "at": "2026-12-03T10:42:00Z",
        "account": "ana-martin",
        "subject-hash": _HASH,
    }


class TestApprovalRecord:
    @pytest.mark.parametrize("field", list(_record()))
    def test_defaults(self, field: str) -> None:
        data = _record()
        del data[field]

        with pytest.raises(ValidationError):
            ApprovalRecord.model_validate(data)

    def test_full_valid_construction(self) -> None:
        record = ApprovalRecord.model_validate(_record())

        assert record.kind is ApprovalKind.PLAN
        assert record.subject == "T6.09"
        assert record.person == "ana"
        assert record.role == "lead"
        assert record.at == datetime(2026, 12, 3, 10, 42, tzinfo=UTC)
        assert record.account == "ana-martin"
        assert record.subject_hash == _HASH

    def test_the_account_may_be_git_config(self) -> None:
        record = ApprovalRecord.model_validate({**_record(), "account": "git config"})

        assert record.account == "git config"

    def test_a_record_is_built_by_field_name(self) -> None:
        data = _record()
        data["subject_hash"] = data.pop("subject-hash")

        assert ApprovalRecord.model_validate(data).subject_hash == _HASH

    @pytest.mark.parametrize("kind", list(ApprovalKind))
    def test_a_kind_is_accepted_as_a_member_or_its_value(self, kind: ApprovalKind) -> None:
        assert ApprovalRecord.model_validate({**_record(), "kind": kind}).kind is kind
        assert ApprovalRecord.model_validate({**_record(), "kind": kind.value}).kind is kind

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SEApprovalRecordInvalidKind),
            ("subject", SEApprovalRecordInvalidSubject),
            ("person", SEApprovalRecordInvalidPerson),
            ("role", SEApprovalRecordInvalidRole),
            ("at", SEApprovalRecordInvalidAt),
            ("account", SEApprovalRecordInvalidAccount),
            ("subject-hash", SEApprovalRecordInvalidSubjectHash),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ApprovalRecord.model_validate({**_record(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "deploy", SEApprovalRecordInvalidKind),
            ("kind", "", SEApprovalRecordInvalidKind),
            ("kind", 5, SEApprovalRecordInvalidKind),
            ("kind", True, SEApprovalRecordInvalidKind),
            ("subject", "", SEApprovalRecordInvalidSubject),
            ("subject", "   ", SEApprovalRecordInvalidSubject),
            ("subject", True, SEApprovalRecordInvalidSubject),
            ("subject", 5, SEApprovalRecordInvalidSubject),
            ("person", "", SEApprovalRecordInvalidPerson),
            ("person", "  ", SEApprovalRecordInvalidPerson),
            ("person", True, SEApprovalRecordInvalidPerson),
            ("role", "", SEApprovalRecordInvalidRole),
            ("role", "\t", SEApprovalRecordInvalidRole),
            ("role", True, SEApprovalRecordInvalidRole),
            ("at", "", SEApprovalRecordInvalidAt),
            ("at", "not a date", SEApprovalRecordInvalidAt),
            ("at", "2026-12-03T10:42:00", SEApprovalRecordInvalidAt),
            ("at", True, SEApprovalRecordInvalidAt),
            ("at", 5, SEApprovalRecordInvalidAt),
            ("account", "", SEApprovalRecordInvalidAccount),
            ("account", "   ", SEApprovalRecordInvalidAccount),
            ("account", True, SEApprovalRecordInvalidAccount),
            ("subject-hash", "", SEApprovalRecordInvalidSubjectHash),
            ("subject-hash", "ab12" * 16, SEApprovalRecordInvalidSubjectHash),
            ("subject-hash", "sha256:" + "ab12" * 15, SEApprovalRecordInvalidSubjectHash),
            ("subject-hash", "sha256:" + "ab12" * 17, SEApprovalRecordInvalidSubjectHash),
            ("subject-hash", "sha256:" + "zz" * 32, SEApprovalRecordInvalidSubjectHash),
            ("subject-hash", "sha1:" + "ab12" * 16, SEApprovalRecordInvalidSubjectHash),
            ("subject-hash", True, SEApprovalRecordInvalidSubjectHash),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ApprovalRecord.model_validate({**_record(), field: value})

    def test_a_naive_datetime_is_refused(self) -> None:
        with pytest.raises(SEApprovalRecordInvalidAt):
            ApprovalRecord.model_validate({**_record(), "at": datetime(2026, 12, 3, 10, 42)})

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        with pytest.raises(SEInvalidApprovalRecordException) as raised:
            ApprovalRecord.model_validate({**_record(), "role": ""})

        assert isinstance(raised.value, SEInvalidModelException)

    def test_strings_are_stripped(self) -> None:
        record = ApprovalRecord.model_validate(
            {**_record(), "subject": " T6.09 ", "person": " ana ", "role": " lead ", "subject-hash": f" {_HASH} "}
        )

        assert (record.subject, record.person, record.role, record.subject_hash) == ("T6.09", "ana", "lead", _HASH)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ApprovalRecord.model_validate({**_record(), "machine": "laptop"})

    def test_a_record_is_never_rewritten(self) -> None:
        record = ApprovalRecord.model_validate(_record())

        with pytest.raises(ValidationError):
            record.person = "bob"

    def test_round_trip(self) -> None:
        record = ApprovalRecord.model_validate(_record())

        dumped = record.model_dump(mode="json", by_alias=True)

        assert set(dumped) == {"kind", "subject", "person", "role", "at", "account", "subject-hash"}
        assert dumped["at"] == "2026-12-03T10:42:00Z"
        assert dumped["subject-hash"] == _HASH
        assert ApprovalRecord.model_validate(dumped) == record

    def test_a_non_utc_time_comes_back_in_utc_without_microseconds(self) -> None:
        zone = timezone(timedelta(hours=2))
        at = datetime(2026, 12, 3, 12, 42, 0, 123456, tzinfo=zone)

        record = ApprovalRecord.model_validate({**_record(), "at": at})

        assert record.at == datetime(2026, 12, 3, 10, 42, tzinfo=UTC)
        assert record.at.microsecond == 0
        assert record.model_dump(mode="json", by_alias=True)["at"] == "2026-12-03T10:42:00Z"

    def test_an_iso_text_with_an_offset_is_normalised_to_utc(self) -> None:
        record = ApprovalRecord.model_validate({**_record(), "at": "2026-12-03T12:42:00.5+02:00"})

        assert record.at == datetime(2026, 12, 3, 10, 42, tzinfo=UTC)
