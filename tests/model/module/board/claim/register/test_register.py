from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.claim.record.exception import SEClaimRecordInvalidTicket
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.exception import (
    SEClaimRegisterDuplicateTicket,
    SEClaimRegisterInvalidClaims,
    SEInvalidClaimRegisterException,
)
from hscaffold.model.module.board.claim.register.register import ClaimRegister

FIRST = {
    "ticket": "T6.09",
    "person": "ada",
    "verified": "host-credential",
    "claimed-at": "2026-12-22T10:00:00+00:00",
    "last-activity-at": "2026-12-22T11:00:00+00:00",
}
SECOND = {**FIRST, "ticket": "T6.02", "person": "bob", "verified": "stated"}


class TestClaimRegister:
    def test_defaults(self) -> None:
        assert ClaimRegister().claims == []

    def test_full_valid_construction(self) -> None:
        register = ClaimRegister.model_validate({"claims": [FIRST, SECOND]})
        assert [claim.ticket for claim in register.claims] == ["T6.09", "T6.02"]
        assert all(isinstance(claim, ClaimRecord) for claim in register.claims)

    def test_the_claims_may_be_records(self) -> None:
        record = ClaimRecord.model_validate(FIRST)
        assert ClaimRegister(claims=[record]).claims == [record]

    def test_none_becomes_the_default(self) -> None:
        assert ClaimRegister.model_validate({"claims": None}).claims == []

    @pytest.mark.parametrize(
        ("value", "exception"),
        [
            ("T6.09", SEClaimRegisterInvalidClaims),
            ("", SEClaimRegisterInvalidClaims),
            (3, SEClaimRegisterInvalidClaims),
            (True, SEClaimRegisterInvalidClaims),
            ({"ticket": "T6.09"}, SEClaimRegisterInvalidClaims),
            ([3], SEClaimRegisterInvalidClaims),
            (["T6.09"], SEClaimRegisterInvalidClaims),
            ([{"ticket": "T6.09"}], SEClaimRegisterInvalidClaims),
            ([{**FIRST, "ticket": "X1"}], SEClaimRecordInvalidTicket),
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ClaimRegister.model_validate({"claims": value})
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidClaimRegisterException, ValidationError)):
            ClaimRegister.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        register = ClaimRegister.model_validate({"claims": [FIRST, SECOND]})
        dumped = register.model_dump(mode="json", by_alias=True)
        assert list(dumped) == ["claims"]
        assert dumped["claims"][0]["claimed-at"] == "2026-12-22T10:00:00Z"
        assert dumped["claims"][1]["verified"] == "stated"
        assert ClaimRegister.model_validate(dumped) == register
        assert ClaimRegister.model_validate_json(register.model_dump_json(by_alias=True)) == register

    def test_a_ticket_twice_is_refused(self) -> None:
        with pytest.raises(SEClaimRegisterDuplicateTicket) as raised:
            ClaimRegister.model_validate({"claims": [FIRST, {**FIRST, "person": "bob"}]})
        assert isinstance(raised.value, SEInvalidClaimRegisterException)

    def test_of_returns_the_record_of_the_ticket_or_none(self) -> None:
        register = ClaimRegister.model_validate({"claims": [FIRST, SECOND]})
        found = register.of("T6.02")
        assert found is not None
        assert found.person == "bob"
        assert register.of("T9.99") is None

    def test_with_claim_adds_a_record_sorted_by_ticket_and_leaves_the_original_unchanged(self) -> None:
        original = ClaimRegister.model_validate({"claims": [FIRST]})
        grown = original.with_claim(ClaimRecord.model_validate(SECOND))
        assert grown is not original
        assert [claim.ticket for claim in grown.claims] == ["T6.02", "T6.09"]
        assert [claim.ticket for claim in original.claims] == ["T6.09"]

    def test_with_claim_replaces_the_record_of_the_same_ticket(self) -> None:
        original = ClaimRegister.model_validate({"claims": [SECOND, FIRST]})
        replaced = original.with_claim(ClaimRecord.model_validate({**FIRST, "person": "carol"}))
        assert [claim.ticket for claim in replaced.claims] == ["T6.02", "T6.09"]
        found = replaced.of("T6.09")
        assert found is not None
        assert found.person == "carol"
        original_found = original.of("T6.09")
        assert original_found is not None
        assert original_found.person == "ada"

    def test_without_returns_a_new_register_missing_that_ticket(self) -> None:
        original = ClaimRegister.model_validate({"claims": [FIRST, SECOND]})
        reduced = original.without("T6.09")
        assert reduced is not original
        assert [claim.ticket for claim in reduced.claims] == ["T6.02"]
        assert len(original.claims) == 2

    def test_without_an_absent_ticket_leaves_the_register_unchanged(self) -> None:
        original = ClaimRegister.model_validate({"claims": [FIRST]})
        assert original.without("T9.99") == original

    def test_the_model_is_frozen(self) -> None:
        register = ClaimRegister()
        with pytest.raises(ValidationError):
            register.claims = []  # type: ignore[misc]
