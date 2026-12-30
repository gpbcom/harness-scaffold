from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.fix.claim.exception import SEBlockerClaimInvalidTask
from hscaffold.model.engine.orchestrator.fix.proof.enums import ClaimOutcome
from hscaffold.model.engine.orchestrator.fix.proof.exception import (
    SEClaimProofInvalidClaim,
    SEClaimProofInvalidOutcome,
    SEClaimProofInvalidOutput,
    SEClaimProofInvalidTarget,
    SEInvalidClaimProofException,
)
from hscaffold.model.engine.orchestrator.fix.proof.proof import ClaimProof


def valid_fields() -> Dict[str, JsonValue]:
    return {
        "claim": {"task": "K02", "file": "src/a.py", "change": "Accept an empty list.", "check": None},
        "outcome": "proved-with-change",
        "target": "tests/test_a.py::test_it",
        "output": "1 failed",
    }


class TestClaimProof:
    def test_defaults(self) -> None:
        proof = ClaimProof.model_validate({"claim": {"task": "K02", "file": "a.py"}, "outcome": "unchecked"})

        assert proof.target is None
        assert proof.output == ""

    def test_full_valid_construction(self) -> None:
        claim = BlockerClaim(task="K02", file="src/a.py")

        proof = ClaimProof(
            claim=claim,
            outcome=ClaimOutcome.PROVED_ON_TREE,
            target="  tests/test_a.py  ",
            output="  1 failed  ",
        )

        assert proof.claim == claim
        assert proof.outcome is ClaimOutcome.PROVED_ON_TREE
        assert proof.target == "tests/test_a.py"
        assert proof.output == "1 failed"

    @pytest.mark.parametrize(("field", "default"), [("target", None), ("output", "")])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        proof = ClaimProof.model_validate({**valid_fields(), field: None})

        assert getattr(proof, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("claim", None, SEClaimProofInvalidClaim),
            ("claim", "a.py", SEClaimProofInvalidClaim),
            ("claim", {}, SEClaimProofInvalidClaim),
            ("claim", {"task": "K02", "file": "/abs.py"}, SEClaimProofInvalidClaim),
            ("outcome", None, SEClaimProofInvalidOutcome),
            ("outcome", "proved", SEClaimProofInvalidOutcome),
            ("outcome", True, SEClaimProofInvalidOutcome),
            ("target", 5, SEClaimProofInvalidTarget),
            ("target", True, SEClaimProofInvalidTarget),
            ("target", "/abs/test_a.py", SEClaimProofInvalidTarget),
            ("target", "../test_a.py::test_it", SEClaimProofInvalidTarget),
            ("output", 5, SEClaimProofInvalidOutput),
            ("output", True, SEClaimProofInvalidOutput),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidClaimProofException]
    ) -> None:
        with pytest.raises(exception):
            ClaimProof.model_validate({**valid_fields(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            ClaimProof.model_validate({**valid_fields(), "colour": "red"})

    def test_round_trip(self) -> None:
        proof = ClaimProof.model_validate(valid_fields())

        assert json.loads(proof.model_dump_json()) == valid_fields()
        assert ClaimProof.model_validate(proof.model_dump()) == proof
        assert ClaimProof.model_validate_json(proof.model_dump_json()) == proof

    def test_a_refused_claim_keeps_the_nested_cause(self) -> None:
        with pytest.raises(SEClaimProofInvalidClaim) as raised:
            ClaimProof.model_validate({**valid_fields(), "claim": {"task": "-K", "file": "a.py"}})

        assert isinstance(raised.value.__cause__, SEBlockerClaimInvalidTask)

    @pytest.mark.parametrize("target", ["", "   "])
    def test_an_empty_target_becomes_none(self, target: str) -> None:
        assert ClaimProof.model_validate({**valid_fields(), "target": target}).target is None

    @pytest.mark.parametrize(
        ("outcome", "proved"),
        [
            (ClaimOutcome.NOT_PROVED, False),
            (ClaimOutcome.PROVED_ON_TREE, True),
            (ClaimOutcome.PROVED_WITH_CHANGE, True),
            (ClaimOutcome.UNCHECKED, False),
        ],
    )
    def test_a_claim_is_proved_on_the_tree_or_with_its_change(self, outcome: ClaimOutcome, proved: bool) -> None:
        assert ClaimProof.model_validate({**valid_fields(), "outcome": outcome}).proved is proved

    def test_a_proof_is_frozen(self) -> None:
        proof = ClaimProof.model_validate(valid_fields())

        with pytest.raises(ValidationError):
            proof.output = "Another."

    def test_every_proof_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidClaimProofException, SEInvalidModelException)
        for exception in (
            SEClaimProofInvalidClaim,
            SEClaimProofInvalidOutcome,
            SEClaimProofInvalidOutput,
            SEClaimProofInvalidTarget,
        ):
            assert issubclass(exception, SEInvalidClaimProofException)
