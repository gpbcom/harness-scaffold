from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from hscaffold.model.engine.orchestrator.run.journal.task.exception import (
    SEInvalidJournalTaskException,
    SEJournalTaskInvalidCreditWait,
)
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask


class TestJournalTaskCredit:
    DIGEST: ClassVar[str] = "sha256:" + "a" * 64

    def base_data(self) -> Dict[str, JsonValue]:
        return {"id": "K03", "digest": self.DIGEST}

    def wait_data(self) -> Dict[str, JsonValue]:
        return {"task": "K03", "provider": "anthropic", "reason": "rate-limited", "until": "2026-12-03T09:12:00Z"}

    def test_a_task_waits_for_no_credit_by_default(self) -> None:
        task = JournalTask.model_validate(self.base_data())

        assert task.credit_wait is None

    def test_a_credit_wait_of_none_stays_none(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "credit-wait": None})

        assert task.credit_wait is None

    def test_a_credit_wait_is_kept_as_it_is(self) -> None:
        wait = CreditWait(task="K03", provider="anthropic", reason=CreditWaitReason.TOKENS_SPENT)

        task = JournalTask.model_validate({**self.base_data(), "credit-wait": wait})

        assert task.credit_wait is wait

    def test_a_mapping_of_a_credit_wait_is_validated(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "credit-wait": self.wait_data()})

        assert isinstance(task.credit_wait, CreditWait)
        assert task.credit_wait.task == "K03"
        assert task.credit_wait.provider == "anthropic"
        assert task.credit_wait.reason is CreditWaitReason.RATE_LIMITED
        assert task.credit_wait.until == datetime(2026, 12, 3, 9, 12, tzinfo=UTC)

    @pytest.mark.parametrize(
        ("reason", "until"),
        [
            (CreditWaitReason.RATE_LIMITED, "2026-12-03T09:12:00Z"),
            (CreditWaitReason.REQUESTS_SPENT, None),
            (CreditWaitReason.TOKENS_SPENT, None),
        ],
    )
    def test_each_reason_is_accepted(self, reason: CreditWaitReason, until: JsonValue) -> None:
        wait = {**self.wait_data(), "reason": reason.value, "until": until}

        task = JournalTask.model_validate({**self.base_data(), "credit-wait": wait})

        assert task.credit_wait is not None
        assert task.credit_wait.reason is reason

    def test_a_round_trip_keeps_the_credit_wait_under_its_kebab_case_key(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "credit-wait": self.wait_data()})

        dumped = task.model_dump(mode="json", by_alias=True)

        assert dumped["credit-wait"] == self.wait_data()
        assert "credit_wait" not in dumped
        assert JournalTask.model_validate(dumped) == task

    def test_a_task_waiting_for_no_credit_is_dumped_without_the_key(self) -> None:
        task = JournalTask.model_validate(self.base_data())

        dumped = task.model_dump(mode="json", by_alias=True, exclude_none=True)

        assert "credit-wait" not in dumped

    @pytest.mark.parametrize(
        "value",
        [
            "",
            "rate-limited",
            5,
            True,
            ["K03"],
            {"task": "K03", "provider": "anthropic", "reason": "tokens-spent", "colour": "red"},
            {"task": "K03", "provider": "Not A Provider", "reason": "tokens-spent"},
            {"task": "K03", "provider": "anthropic", "reason": "rate-limited"},
        ],
    )
    def test_a_bad_credit_wait_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEJournalTaskInvalidCreditWait):
            JournalTask.model_validate({**self.base_data(), "credit-wait": value})

    def test_the_refusal_is_an_invalid_journal_task_exception(self) -> None:
        assert issubclass(SEJournalTaskInvalidCreditWait, SEInvalidJournalTaskException)
