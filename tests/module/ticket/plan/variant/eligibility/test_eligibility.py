from __future__ import annotations

from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import ClassVar, Dict, Optional, Type

import pytest

from hscaffold.core.config.people.settings.exception import SEPersonalSettingsInvalid, SEPersonalSettingsUnreadable
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.model.module.board.claim.enums import ClaimReleaseReason, ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.plan.variant.eligibility.eligibility import PersonalVariantEligibility


class TestPersonalVariantEligibility:
    TICKET: ClassVar[str] = "T9.49"
    ME_ANA: ClassVar[str] = "team:\n  me: ana\n"
    UNREADABLE: ClassVar[str] = "team: [unclosed\n"

    @staticmethod
    def a_claim(
        root: Path,
        ticket: str = "T9.49",
        person: str = "ana",
        verified: ClaimVerification = ClaimVerification.HOST_CREDENTIAL,
        release_reason: Optional[ClaimReleaseReason] = None,
    ) -> None:
        moment = datetime(2026, 12, 1, 9, 30, tzinfo=UTC)
        record = ClaimRecord(
            ticket=ticket,
            person=person,
            verified=verified,
            claimed_at=moment,
            last_activity_at=moment,
            release_reason=release_reason,
        )
        (root / ".git").mkdir(parents=True, exist_ok=True)
        ClaimFile(root).write(ClaimFile(root).read().with_claim(record))

    @staticmethod
    def an_eligibility(
        folder: Path, environment: Dict[str, str], settings: Optional[str] = ME_ANA
    ) -> PersonalVariantEligibility:
        settings_file = PersonalSettingsFile(home=folder / "home", environment={}, platform="linux")
        if settings is not None:
            settings_file.path().parent.mkdir(parents=True, exist_ok=True)
            settings_file.path().write_text(settings, encoding="utf-8")
        return PersonalVariantEligibility(folder / "project", settings=settings_file, environment=environment)

    def test_a_ticket_claimed_from_the_verified_account_of_the_person_applies(self, tmp_path: Path) -> None:
        self.a_claim(tmp_path / "project")
        eligibility = self.an_eligibility(tmp_path, {})
        assert eligibility.reason(self.TICKET) is None
        assert eligibility.applies(self.TICKET) is True

    @pytest.mark.parametrize("variable", ["CI", "HSCAFFOLD_SCHEDULED"])
    @pytest.mark.parametrize("value", ["", "0", "false", "no", "FALSE", " No "])
    def test_an_off_value_of_a_run_variable_is_ignored(self, tmp_path: Path, variable: str, value: str) -> None:
        self.a_claim(tmp_path / "project")
        eligibility = self.an_eligibility(tmp_path, {variable: value})
        assert eligibility.reason(self.TICKET) is None
        assert eligibility.applies(self.TICKET) is True

    @pytest.mark.parametrize("variable", ["CI", "HSCAFFOLD_SCHEDULED"])
    @pytest.mark.parametrize("value", ["true", "1", "yes"])
    def test_a_run_in_ci_or_a_scheduled_run_gets_no_variant(self, tmp_path: Path, variable: str, value: str) -> None:
        self.a_claim(tmp_path / "project")
        eligibility = self.an_eligibility(tmp_path, {variable: value})
        reason = eligibility.reason(self.TICKET)
        assert reason is not None
        assert reason.strip().endswith(".")
        assert eligibility.applies(self.TICKET) is False

    @pytest.mark.parametrize(
        "claim",
        [
            None,
            partial(a_claim, ticket="T9.50"),
            partial(a_claim, release_reason=ClaimReleaseReason.MANUAL),
            partial(a_claim, release_reason=ClaimReleaseReason.HANDED_OVER),
            partial(a_claim, person="bea"),
            partial(a_claim, verified=ClaimVerification.STATED),
        ],
        ids=["no-claims-file", "no-claim-of-the-ticket", "released", "handed-over", "another-person", "stated"],
    )
    def test_a_claim_that_is_not_the_persons_verified_one_gets_no_variant(
        self,
        tmp_path: Path,
        claim: Optional[partial[None]],
    ) -> None:
        if claim is not None:
            claim(tmp_path / "project")
        eligibility = self.an_eligibility(tmp_path, {})
        reason = eligibility.reason(self.TICKET)
        assert reason is not None
        assert reason.strip().endswith(".")
        assert eligibility.applies(self.TICKET) is False

    @pytest.mark.parametrize("settings", [None, "", "team: {}\n"], ids=["no-file", "empty-file", "no-me"])
    def test_a_machine_that_records_nobody_gets_no_variant(self, tmp_path: Path, settings: Optional[str]) -> None:
        self.a_claim(tmp_path / "project")
        eligibility = self.an_eligibility(tmp_path, {}, settings)
        reason = eligibility.reason(self.TICKET)
        assert reason is not None
        assert reason.strip().endswith(".")
        assert eligibility.applies(self.TICKET) is False

    def test_a_run_in_ci_is_reported_before_a_scheduled_run(self, tmp_path: Path) -> None:
        self.a_claim(tmp_path / "project")
        in_ci = self.an_eligibility(tmp_path, {"CI": "true"}).reason(self.TICKET)
        scheduled = self.an_eligibility(tmp_path, {"HSCAFFOLD_SCHEDULED": "1"}).reason(self.TICKET)
        both = self.an_eligibility(tmp_path, {"CI": "true", "HSCAFFOLD_SCHEDULED": "1"}).reason(self.TICKET)
        assert both == in_ci
        assert both != scheduled

    @pytest.mark.parametrize(
        "environment",
        [{"CI": "true"}, {"HSCAFFOLD_SCHEDULED": "1"}],
        ids=["ci", "scheduled"],
    )
    def test_a_run_in_ci_or_scheduled_does_not_read_the_personal_settings(
        self, tmp_path: Path, environment: Dict[str, str]
    ) -> None:
        self.a_claim(tmp_path / "project")
        eligibility = self.an_eligibility(tmp_path, environment, self.UNREADABLE)
        assert eligibility.reason(self.TICKET) is not None
        assert eligibility.applies(self.TICKET) is False

    @pytest.mark.parametrize(
        "claim",
        [
            None,
            partial(a_claim, release_reason=ClaimReleaseReason.MANUAL),
            partial(a_claim, verified=ClaimVerification.STATED),
        ],
        ids=["no-claim", "released", "stated"],
    )
    def test_a_claim_that_cannot_apply_does_not_read_the_personal_settings(
        self,
        tmp_path: Path,
        claim: Optional[partial[None]],
    ) -> None:
        if claim is not None:
            claim(tmp_path / "project")
        eligibility = self.an_eligibility(tmp_path, {}, self.UNREADABLE)
        assert eligibility.reason(self.TICKET) is not None
        assert eligibility.applies(self.TICKET) is False

    @pytest.mark.parametrize(
        ("settings", "error"),
        [(UNREADABLE, SEPersonalSettingsUnreadable), ("nope: 1\n", SEPersonalSettingsInvalid)],
        ids=["unreadable", "invalid"],
    )
    def test_refused_personal_settings_are_raised_for_a_verified_claim(
        self, tmp_path: Path, settings: str, error: Type[Exception]
    ) -> None:
        self.a_claim(tmp_path / "project")
        eligibility = self.an_eligibility(tmp_path, {}, settings)
        with pytest.raises(error):
            eligibility.reason(self.TICKET)
