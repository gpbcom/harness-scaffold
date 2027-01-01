from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision
from hscaffold.model.engine.orchestrator.fix.judgement.exception import (
    SEClaimJudgementInvalidDecision,
    SEClaimJudgementInvalidOwner,
    SEClaimJudgementInvalidProof,
    SEClaimJudgementInvalidReason,
    SEClaimJudgementOwnerMismatch,
    SEInvalidClaimJudgementException,
)
from hscaffold.model.engine.orchestrator.fix.judgement.judgement import ClaimJudgement
from hscaffold.model.engine.orchestrator.fix.proof.proof import ClaimProof


def proof_fields() -> Dict[str, JsonValue]:
    return {
        "claim": {"task": "K02", "file": "src/a.py", "change": "", "check": None},
        "outcome": "proved-on-tree",
        "target": "tests/test_a.py",
        "output": "1 failed",
    }


def valid_fields() -> Dict[str, JsonValue]:
    return {"proof": proof_fields(), "decision": "fix", "owner": "K01", "reason": "The file is wrong."}


class TestClaimJudgement:
    def test_defaults(self) -> None:
        judgement = ClaimJudgement.model_validate({"proof": proof_fields(), "decision": "needless"})

        assert judgement.owner is None
        assert judgement.reason == ""
        assert ClaimJudgement.OWNED == (ClaimDecision.FIX, ClaimDecision.GIVE)

    def test_full_valid_construction(self) -> None:
        proof = ClaimProof.model_validate(proof_fields())

        judgement = ClaimJudgement(proof=proof, decision=ClaimDecision.GIVE, owner="  K01 ", reason="  Its file.  ")

        assert judgement.proof == proof
        assert judgement.decision is ClaimDecision.GIVE
        assert judgement.owner == "K01"
        assert judgement.reason == "Its file."

    @pytest.mark.parametrize(("field", "default"), [("owner", None), ("reason", "")])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        fields = {**valid_fields(), "decision": "return", "owner": None, field: None}

        judgement = ClaimJudgement.model_validate(fields)

        assert getattr(judgement, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("proof", None, SEClaimJudgementInvalidProof),
            ("proof", "a.py", SEClaimJudgementInvalidProof),
            ("proof", {}, SEClaimJudgementInvalidProof),
            ("decision", None, SEClaimJudgementInvalidDecision),
            ("decision", "stop", SEClaimJudgementInvalidDecision),
            ("decision", True, SEClaimJudgementInvalidDecision),
            ("owner", "", SEClaimJudgementInvalidOwner),
            ("owner", "-K", SEClaimJudgementInvalidOwner),
            ("owner", 1, SEClaimJudgementInvalidOwner),
            ("owner", True, SEClaimJudgementInvalidOwner),
            ("reason", 5, SEClaimJudgementInvalidReason),
            ("reason", True, SEClaimJudgementInvalidReason),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidClaimJudgementException]
    ) -> None:
        with pytest.raises(exception):
            ClaimJudgement.model_validate({**valid_fields(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            ClaimJudgement.model_validate({**valid_fields(), "colour": "red"})

    def test_round_trip(self) -> None:
        judgement = ClaimJudgement.model_validate(valid_fields())

        assert json.loads(judgement.model_dump_json()) == valid_fields()
        assert ClaimJudgement.model_validate(judgement.model_dump()) == judgement
        assert ClaimJudgement.model_validate_json(judgement.model_dump_json()) == judgement

    @pytest.mark.parametrize("decision", [ClaimDecision.FIX, ClaimDecision.GIVE])
    def test_an_owned_decision_without_an_owner_is_refused(self, decision: ClaimDecision) -> None:
        with pytest.raises(SEClaimJudgementOwnerMismatch):
            ClaimJudgement.model_validate({"proof": proof_fields(), "decision": decision})

    @pytest.mark.parametrize(
        "decision",
        [
            ClaimDecision.NEEDLESS,
            ClaimDecision.RETURN,
            ClaimDecision.STOP_PLAN,
            ClaimDecision.STOP_REBUILD,
            ClaimDecision.STOP_UNOWNED,
        ],
    )
    def test_an_owner_on_a_decision_that_gives_no_file_is_refused(self, decision: ClaimDecision) -> None:
        with pytest.raises(SEClaimJudgementOwnerMismatch):
            ClaimJudgement.model_validate({"proof": proof_fields(), "decision": decision, "owner": "K01"})

    @pytest.mark.parametrize(
        ("decision", "owner", "stops"),
        [
            (ClaimDecision.FIX, "K01", False),
            (ClaimDecision.GIVE, "K01", False),
            (ClaimDecision.NEEDLESS, None, False),
            (ClaimDecision.RETURN, None, False),
            (ClaimDecision.STOP_PLAN, None, True),
            (ClaimDecision.STOP_REBUILD, None, True),
            (ClaimDecision.STOP_UNOWNED, None, True),
        ],
    )
    def test_only_a_stop_decision_stops_the_run(self, decision: ClaimDecision, owner: JsonValue, stops: bool) -> None:
        fields = {"proof": proof_fields(), "decision": decision, "owner": owner}

        assert ClaimJudgement.model_validate(fields).stops is stops

    def test_a_stop_outside_judgement_stops_the_run_and_takes_no_owner(self) -> None:
        fields = {"proof": proof_fields(), "decision": ClaimDecision.STOP_OUTSIDE.value}

        judgement = ClaimJudgement.model_validate(fields)

        assert judgement.stops is True
        assert judgement.owner is None

    def test_an_owner_on_a_stop_outside_judgement_is_refused(self) -> None:
        fields = {"proof": proof_fields(), "decision": ClaimDecision.STOP_OUTSIDE.value, "owner": "K01"}

        with pytest.raises(SEClaimJudgementOwnerMismatch):
            ClaimJudgement.model_validate(fields)

    def test_a_judgement_is_frozen(self) -> None:
        judgement = ClaimJudgement.model_validate(valid_fields())

        with pytest.raises(ValidationError):
            judgement.reason = "Another."

    def test_every_judgement_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidClaimJudgementException, SEInvalidModelException)
        for exception in (
            SEClaimJudgementInvalidDecision,
            SEClaimJudgementInvalidOwner,
            SEClaimJudgementInvalidProof,
            SEClaimJudgementInvalidReason,
            SEClaimJudgementOwnerMismatch,
        ):
            assert issubclass(exception, SEInvalidClaimJudgementException)
