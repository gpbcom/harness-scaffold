from __future__ import annotations

# Standard library imports
from logging import DEBUG

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.plan.wait.wait import PlanWaitCheck
from tests.module.ticket.plan.helpers import a_task


class TestPlanWaitCheck:
    @pytest.mark.parametrize(
        "brief",
        [
            "This file is held by T1.02.",
            "The open ticket T1.02 owns this file.",
            "T1.02 is still open.",
            "Wait for T1.02.",
            "Leave the file alone until T1.02 lands.",
            "Leave the file alone until T1.02 is merged.",
            "T1.02 has not yet been merged.",
        ],
    )
    def test_each_wait_phrase_is_found(self, brief: str) -> None:
        assert PlanWaitCheck().waits(brief) == ["T1.02"]

    @pytest.mark.parametrize(
        "brief",
        [
            "Under the start rule this file is held by T1.02.",
            "The task starts once T1.02 is merged.",
            "This task starts only after T1.02 lands.",
            "The task starts from the branch where T1.02 is still open.",
            "Edit the model as T1.02 leaves it until T1.02 is merged.",
        ],
    )
    def test_a_sentence_that_only_states_an_order_is_no_wait(self, brief: str) -> None:
        assert PlanWaitCheck().waits(brief) == []

    @pytest.mark.parametrize(
        "brief",
        [
            "Wait for T1.02's file to be read.",
            "Use the new field once T1.02 merged its model.",
        ],
    )
    def test_a_mention_of_the_work_of_a_ticket_is_no_wait(self, brief: str) -> None:
        assert PlanWaitCheck().waits(brief) == []

    @pytest.mark.parametrize(
        "brief",
        [
            "Wait for `T1.02`.",
            "This file is held by ticket `T1.02`.",
            "`T1.02` is still open.",
            "wait for\n    t1.02.",
        ],
    )
    def test_backticks_case_and_line_breaks_are_ignored(self, brief: str) -> None:
        assert PlanWaitCheck().waits(brief) == ["T1.02"]

    def test_each_ticket_is_listed_once_in_the_order_first_found(self) -> None:
        brief = "Wait for T2.01. T1.02 is still open. This file is held by T2.01."

        assert PlanWaitCheck().waits(brief) == ["T2.01", "T1.02"]

    def test_an_order_sentence_does_not_hide_a_wait_in_another_sentence(self) -> None:
        brief = "The task starts once T2.01 is merged. Wait for T1.02."

        assert PlanWaitCheck().waits(brief) == ["T1.02"]

    def test_each_task_and_done_ticket_is_flagged_once_in_plan_order(self) -> None:
        tasks = [
            a_task("K02", brief="Wait for T2.01. T1.02 is still open. This file is held by T2.01."),
            a_task("K01", brief="Wait for T1.02."),
        ]

        warnings = PlanWaitCheck().warnings("T9.75", tasks, {"T1.02", "T2.01"})

        assert warnings == [
            "Task K02 waits for T2.01 in its brief, but T2.01 is already done.",
            "Task K02 waits for T1.02 in its brief, but T1.02 is already done.",
            "Task K01 waits for T1.02 in its brief, but T1.02 is already done.",
        ]

    def test_a_ticket_that_is_not_done_is_ignored(self) -> None:
        tasks = [a_task("K01", brief="Wait for T1.02. Wait for T2.01.")]

        warnings = PlanWaitCheck().warnings("T9.75", tasks, {"T2.01"})

        assert warnings == ["Task K01 waits for T2.01 in its brief, but T2.01 is already done."]

    def test_the_plan_s_own_ticket_is_left_out(self) -> None:
        tasks = [a_task("K01", brief="Wait for T9.75. Wait for T1.02.")]

        warnings = PlanWaitCheck().warnings("T9.75", tasks, {"T9.75", "T1.02"})

        assert warnings == ["Task K01 waits for T1.02 in its brief, but T1.02 is already done."]

    def test_no_done_ticket_gives_no_warning(self) -> None:
        tasks = [a_task("K01", brief="Wait for T1.02.")]

        assert PlanWaitCheck().warnings("T9.75", tasks, set()) == []

    def test_the_brief_text_is_never_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(DEBUG)
        tasks = [a_task("K01", brief="Wait for T1.02 before the zebra migration.")]

        PlanWaitCheck().warnings("T9.75", tasks, {"T1.02"})

        assert "zebra" not in caplog.text
