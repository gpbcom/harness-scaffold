from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.ticket.exception import (
    SECarryAgentConfirmationError,
    SECarryLiveRunError,
    SECarryPlanChangedError,
    SECarryUnreadableError,
)
from tests.module.adoption.ticket.carry.carry.helpers import (
    AWAITING,
    STOPPED,
    a_carry,
    a_repository,
    a_task,
    age,
    put_file,
    run,
    said,
    snapshot,
    state_file,
    write_plan,
)


class TestTicketCarryRefusal:
    @pytest.fixture(autouse=True)
    def a_person(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("HSCAFFOLD_AGENT", raising=False)

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return a_repository(tmp_path)

    def test_a_live_run_is_named_with_its_ticket_and_left_alone(self, root: Path) -> None:
        age(state_file(root, STOPPED), 60)
        before = snapshot(root)
        carry, _ = a_carry(root)

        with pytest.raises(SECarryLiveRunError) as raised:
            run(carry)

        assert STOPPED in raised.value.cause
        assert (root.resolve() / ".git" / "erp" / STOPPED).as_posix() in raised.value.cause
        assert raised.value.EXIT_CODE == ExitCode.FAILURE
        assert snapshot(root) == before

    def test_an_unreadable_ticket_is_named_with_its_file_and_line_and_none_changes(self, root: Path) -> None:
        put_file(state_file(root, STOPPED), '{\n  "integrated": [],\n  oops\n}\n')
        age(state_file(root, STOPPED), 3600)
        before = snapshot(root)
        carry, _ = a_carry(root)

        with pytest.raises(SECarryUnreadableError) as raised:
            run(carry)

        assert STOPPED in raised.value.cause
        assert "state.json" in raised.value.cause
        assert re.search(r"(line |:)3\b", raised.value.cause)
        assert snapshot(root) == before

    def test_a_plan_that_would_change_is_refused_with_its_ticket_and_field(self, root: Path) -> None:
        write_plan(root, AWAITING, approved=False, tasks=[{**a_task(1, [], "test-writer"), "changes": "the parser"}])
        before = snapshot(root)
        carry, _ = a_carry(root)

        with pytest.raises(SECarryPlanChangedError) as raised:
            run(carry)

        assert AWAITING in raised.value.cause
        assert "changes" in raised.value.cause
        assert snapshot(root) == before

    def test_an_agent_cannot_confirm_with_yes(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        before = snapshot(root)
        carry, _ = a_carry(root)
        monkeypatch.setenv(carry.AGENT_VARIABLE, "1")

        with pytest.raises(SECarryAgentConfirmationError):
            run(carry)

        assert snapshot(root) == before

    def test_with_no_other_harness_there_is_nothing_to_carry_over(self, root: Path) -> None:
        shutil.rmtree(root / ".claude")
        before = snapshot(root)
        carry, probe = a_carry(root)

        run(carry)

        assert carry.exit_code == ExitCode.FAILURE
        assert carry.preview is None
        assert carry.report is None
        assert " ".join(carry.NO_HARNESS_LINE.split()) in said(probe)
        assert snapshot(root) == before
