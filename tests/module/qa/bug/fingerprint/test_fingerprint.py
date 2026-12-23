from __future__ import annotations

import hashlib
import re

import pytest

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.module.qa.bug.exception import SEBugFingerprintUnfiled
from hscaffold.module.qa.bug.fingerprint.fingerprint import BugFingerprint

FILED_KINDS = [
    (FindingKind.BUG, "bug"),
    (FindingKind.USABILITY_ISSUE, "ux"),
    (FindingKind.AMBIGUITY, "amb"),
    (FindingKind.TEST_DEFECT, "td"),
]
SURFACE = "api:POST /orders"
REFERENCE = "br-f2-01"
PERSONA = "accountant"
SYMPTOM = "the order is accepted with a negative quantity"


class TestBugFingerprint:
    @pytest.mark.parametrize(("kind", "prefix"), FILED_KINDS)
    def test_the_form_is_a_prefix_and_sixteen_lower_case_hex_digits(self, kind: FindingKind, prefix: str) -> None:
        value = BugFingerprint().compute(kind, REFERENCE, PERSONA, SURFACE, SYMPTOM)

        assert value.startswith(prefix + "-")
        assert re.fullmatch(r"[a-z]+-[0-9a-f]{16}", value)
        assert re.match(BugReport.FINGERPRINT_PATTERN, value)

    def test_the_value_follows_the_sha_256_recipe(self) -> None:
        parts = [FindingKind.BUG.value, "br-f2-01", "accountant", "api:post /orders", "the order is refused"]
        digest = hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()

        value = BugFingerprint().compute(
            FindingKind.BUG, "br-f2-01", "accountant", "api:POST /orders", "the order is refused"
        )

        assert value == "bug-" + digest[:16]

    def test_two_calls_give_the_same_value(self) -> None:
        first = BugFingerprint().compute(FindingKind.BUG, REFERENCE, PERSONA, SURFACE, SYMPTOM)
        second = BugFingerprint().compute(FindingKind.BUG, REFERENCE, PERSONA, SURFACE, SYMPTOM)

        assert first == second

    @pytest.mark.parametrize(
        ("symptom", "other"),
        [
            ("the order is refused", "THE ORDER IS REFUSED"),
            ("the order is refused", "  the   order is\trefused "),
            ("order 4512 is refused", "order 17 is refused"),
            ("the total 12.50 is wrong", "the total 1,234.5 is wrong"),
            ("refused on 2026-12-01", "refused on 2027-01-02T10:30:00"),
            ("order 3f2a9c1b7d is refused", "order 9a8b7c6d5e4f is refused"),
            (
                "order 123e4567-e89b-12d3-a456-426614174000 is refused",
                "order 223e4567-e89b-12d3-a456-426614174999 is refused",
            ),
        ],
    )
    def test_case_spaces_numbers_dates_and_identifiers_do_not_change_it(self, symptom: str, other: str) -> None:
        fingerprint = BugFingerprint()

        first = fingerprint.compute(FindingKind.BUG, REFERENCE, PERSONA, SURFACE, symptom)
        second = fingerprint.compute(FindingKind.BUG, REFERENCE, PERSONA, SURFACE, other)

        assert first == second

    def test_one_rule_broken_for_two_orders_is_one_fingerprint(self) -> None:
        fingerprint = BugFingerprint()

        first = fingerprint.compute(FindingKind.BUG, REFERENCE, PERSONA, SURFACE, "order 17 of 2026-01-02 is 99.5 off")
        second = fingerprint.compute(FindingKind.BUG, REFERENCE, PERSONA, SURFACE, "Order 4021 of 2026-03-09 is 12 off")

        assert first == second

    def test_the_run_tag_does_not_change_it(self) -> None:
        fingerprint = BugFingerprint()

        first = fingerprint.compute(
            FindingKind.BUG, REFERENCE, PERSONA, SURFACE, "customer QA-Run-abc1 is refused", "qa-run-abc1"
        )
        second = fingerprint.compute(
            FindingKind.BUG, REFERENCE, PERSONA, SURFACE, "customer qa-run-xyz9 is refused", "qa-run-xyz9"
        )

        assert first == second

    def test_a_different_persona_surface_or_symptom_changes_it(self) -> None:
        fingerprint = BugFingerprint()
        base = fingerprint.compute(FindingKind.BUG, REFERENCE, PERSONA, SURFACE, SYMPTOM)

        assert fingerprint.compute(FindingKind.BUG, REFERENCE, "buyer", SURFACE, SYMPTOM) != base
        assert fingerprint.compute(FindingKind.BUG, REFERENCE, PERSONA, "api:GET /orders", SYMPTOM) != base
        assert fingerprint.compute(FindingKind.BUG, REFERENCE, PERSONA, SURFACE, "the order is lost") != base

    def test_a_not_yet_delivered_finding_gets_no_fingerprint(self) -> None:
        with pytest.raises(SEBugFingerprintUnfiled):
            BugFingerprint().compute(FindingKind.NOT_YET_DELIVERED, REFERENCE, PERSONA, SURFACE, SYMPTOM)

    def test_the_replay_command_names_the_fingerprint(self) -> None:
        assert BugFingerprint().replay("bug-0123456789abcdef") == "hscaffold qa replay bug-0123456789abcdef"
