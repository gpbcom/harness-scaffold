from __future__ import annotations

# Standard library imports
import asyncio
import logging
from datetime import UTC, datetime
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.ticket.approval.exception import SEApprovalByAgent, SEApprovalNotNamed
from hscaffold.module.ticket.approval.file.file import ApprovalFile
from tests.module.ticket.approval.guard.helpers import EMAIL, HASH, LOGINS, TOKEN, a_config, a_guard, a_host


class TestApprove:
    @pytest.fixture
    def config(self, root: Path) -> HarnessConfig:
        return a_config(root)

    @pytest.fixture
    def solo_config(self, root: Path) -> HarnessConfig:
        return a_config(root, team=False)

    def test_a_person_who_holds_no_named_role_is_refused(self, root: Path, folder: Path, config: HarnessConfig) -> None:
        guard = a_guard(root, "ben", config)
        with pytest.raises(SEApprovalNotNamed) as raised:
            asyncio.run(guard.approve(ApprovalKind.PLAN, "T6.11", HASH, folder))
        assert "ben" in raised.value.cause
        assert "plan" in raised.value.cause
        assert "lead" in raised.value.cause
        assert "ana (lead)" in raised.value.action
        assert not (folder / "approvals.json").exists()

    def test_a_person_named_for_the_kind_gives_a_record(self, root: Path, folder: Path, config: HarnessConfig) -> None:
        before = datetime.now(UTC).replace(microsecond=0)
        record = asyncio.run(a_guard(root, "ana", config).approve(ApprovalKind.PLAN, "T6.11", HASH, folder))
        after = datetime.now(UTC)
        assert record is not None
        assert record.person == "ana"
        assert record.role == "lead"
        assert record.account == "ana-martin"
        assert record.subject_hash == HASH
        assert record.at.utcoffset() == UTC.utcoffset(None)
        assert before <= record.at <= after
        assert (folder / "approvals.json").is_file()
        assert "ana-martin" in (folder / "approvals.json").read_text(encoding="utf-8")

    def test_a_release_is_approved_by_its_own_role_and_refused_to_the_others(
        self, root: Path, folder: Path, config: HarnessConfig
    ) -> None:
        record = asyncio.run(a_guard(root, "rita", config).approve(ApprovalKind.RELEASE, "1.2.0", HASH, folder))
        assert record is not None
        assert record.role == "release-manager"
        with pytest.raises(SEApprovalNotNamed):
            asyncio.run(a_guard(root, "ben", config).approve(ApprovalKind.RELEASE, "1.2.0", HASH, folder))

    def test_the_lead_is_not_named_for_a_release(self, root: Path, folder: Path, config: HarnessConfig) -> None:
        with pytest.raises(SEApprovalNotNamed):
            asyncio.run(a_guard(root, "ana", config).approve(ApprovalKind.RELEASE, "1.2.0", HASH, folder))

    def test_a_second_approval_adds_a_record_and_keeps_the_first(
        self, root: Path, folder: Path, config: HarnessConfig
    ) -> None:
        guard = a_guard(root, "ana", config)
        first = asyncio.run(guard.approve(ApprovalKind.PLAN, "T6.11", HASH, folder))
        second = asyncio.run(guard.approve(ApprovalKind.PUSH, "T6.11", HASH, folder))
        records = ApprovalFile(folder).read()
        assert len(records) == 2
        assert records[0] == first
        assert records[1] == second

    @pytest.mark.parametrize("team", [True, False])
    def test_an_agent_is_refused_before_any_host_call(self, root: Path, folder: Path, team: bool) -> None:
        host = a_host("ana")
        guard = a_guard(root, "ana", a_config(root, team=team), agent=True, host=host)
        with pytest.raises(SEApprovalByAgent):
            asyncio.run(guard.approve(ApprovalKind.PLAN, "T6.11", HASH, folder))
        assert host.calls == []
        assert not (folder / "approvals.json").exists()

    def test_without_a_team_nothing_is_checked_and_nothing_is_written(
        self, root: Path, folder: Path, solo_config: HarnessConfig
    ) -> None:
        guard = a_guard(root, "ben", solo_config)
        assert asyncio.run(guard.approve(ApprovalKind.PLAN, "T6.11", HASH, folder)) is None
        assert not (folder / "approvals.json").exists()

    def test_the_refusal_and_the_logs_hold_no_token_email_or_login(
        self, root: Path, folder: Path, config: HarnessConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        with pytest.raises(SEApprovalNotNamed) as raised:
            asyncio.run(a_guard(root, "ben", config).approve(ApprovalKind.PLAN, "T6.11", HASH, folder))
        text = f"{raised.value.cause}\n{raised.value.action}\n{raised.value}\n{caplog.text}"
        for secret in (TOKEN, EMAIL, LOGINS["ben"], LOGINS["ana"]):
            assert secret not in text
