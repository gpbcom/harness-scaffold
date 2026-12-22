from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.claim.enums import ClaimReleaseReason, ClaimVerification


class TestEnums:
    def test_the_claim_release_reasons_have_their_values(self) -> None:
        expected: Dict[str, str] = {
            "DONE": "done",
            "HANDED_OVER": "handed-over",
            "IDLE": "idle",
            "MANUAL": "manual",
        }

        assert {reason.name: reason.value for reason in ClaimReleaseReason} == expected

    def test_the_claim_verifications_have_their_values(self) -> None:
        expected: Dict[str, str] = {"HOST_CREDENTIAL": "host-credential", "STATED": "stated"}

        assert {verification.name: verification.value for verification in ClaimVerification} == expected

    def test_a_claim_verification_is_built_from_its_value(self) -> None:
        assert ClaimVerification("host-credential") is ClaimVerification.HOST_CREDENTIAL

    def test_an_unknown_claim_release_reason_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid ClaimReleaseReason"):
            ClaimReleaseReason("handed_over")

    @pytest.mark.parametrize("member", [*ClaimReleaseReason, *ClaimVerification])
    def test_every_value_is_kebab_case(self, member: StrEnum) -> None:
        assert "_" not in member.value
        assert member.value == member.value.lower()
