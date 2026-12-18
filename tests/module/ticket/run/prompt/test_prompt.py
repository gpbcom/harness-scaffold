from __future__ import annotations

import pytest

from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.run.prompt.prompt import WorkerPrompt


def a_task(
    interface: str = "class WorkerPrompt with worker and integrator.", brief: str = "Write the tests of the prompts."
) -> PlanTask:
    return PlanTask(
        id="K03",
        title="Tests of the prompts",
        agent="worker-sonnet",
        depends_on=["K01"],
        files=["tests/a/test_one.py", "tests/a/test_two.py"],
        brief=brief,
        done_when="The collection reports no error.",
        interface=interface,
    )


class TestWorkerPrompt:
    def test_the_worker_prompt_starts_with_the_agent_the_ticket_and_the_task(self) -> None:
        text = WorkerPrompt().worker("T5.07", a_task())

        assert text.splitlines()[:3] == ["Agent: worker-sonnet", "Ticket: T5.07", "Task: K03"]

    def test_the_brief_the_done_when_the_files_and_the_interface_are_in_the_worker_prompt(self) -> None:
        text = WorkerPrompt().worker("T5.07", a_task())

        assert "Write the tests of the prompts." in text
        assert "The collection reports no error." in text
        assert "tests/a/test_one.py" in text
        assert "tests/a/test_two.py" in text
        assert "class WorkerPrompt with worker and integrator." in text

    def test_an_empty_interface_reads_none(self) -> None:
        text = WorkerPrompt().worker("T5.07", a_task(interface=""))

        assert WorkerPrompt.NONE == "none"
        assert WorkerPrompt.NONE in text

    def test_an_empty_instruction_reads_none(self) -> None:
        text = WorkerPrompt().worker("T5.07", a_task(), "")

        assert WorkerPrompt.NONE in text

    def test_an_instruction_is_in_the_worker_prompt(self) -> None:
        text = WorkerPrompt().worker("T5.07", a_task(), "Fix the failing import first.")

        assert "Fix the failing import first." in text

    @pytest.mark.parametrize("action", ["commit", "merge", "rebase", "stash", "reset", "push"])
    def test_the_worker_is_told_not_to_use_git_actions(self, action: str) -> None:
        text = WorkerPrompt().worker("T5.07", a_task()).lower()

        assert action in text

    def test_the_worker_is_told_to_change_only_its_files(self) -> None:
        text = WorkerPrompt().worker("T5.07", a_task()).lower()

        assert "only" in text
        assert "files" in text

    def test_the_worker_is_told_to_answer_blocked_with_blocked_by_for_a_wrong_file(self) -> None:
        text = WorkerPrompt().worker("T5.07", a_task())

        assert "blocked" in text
        assert "blocked-by" in text

    @pytest.mark.parametrize("key", ["status", "blocked-by", "assumptions", "problem"])
    def test_the_worker_prompt_asks_for_the_keys_of_the_json_answer(self, key: str) -> None:
        text = WorkerPrompt().worker("T5.07", a_task())

        assert key in text

    def test_a_brief_that_holds_a_placeholder_is_kept_as_it_is(self) -> None:
        text = WorkerPrompt().worker("T5.07", a_task(brief="Keep {{title}} as it is."))

        assert "Keep {{title}} as it is." in text
        assert "Tests of the prompts as it is" not in text

    def test_the_integrator_prompt_starts_with_the_agent_the_ticket_and_the_task(self) -> None:
        text = WorkerPrompt().integrator("T5.07", a_task(), "/tmp/patch.diff", {"src/a.py": "K01"})

        assert text.splitlines()[:3] == ["Agent: integrator", "Ticket: T5.07", "Task: K03"]

    def test_the_integrator_prompt_names_the_patch_and_each_conflicting_file_with_its_owner(self) -> None:
        owners = {"src/a.py": "K01", "src/b.py": "K02"}

        text = WorkerPrompt().integrator("T5.07", a_task(), "/tmp/patch.diff", owners)

        assert "/tmp/patch.diff" in text
        assert "src/a.py" in text
        assert "K01" in text
        assert "src/b.py" in text
        assert "K02" in text

    @pytest.mark.parametrize("action", ["commit", "merge", "rebase", "stash", "reset", "push"])
    def test_the_integrator_is_told_not_to_use_git_actions(self, action: str) -> None:
        text = WorkerPrompt().integrator("T5.07", a_task(), "/tmp/patch.diff", {"src/a.py": "K01"}).lower()

        assert action in text

    def test_the_integrator_prompt_asks_for_the_keys_of_the_json_answer(self) -> None:
        text = WorkerPrompt().integrator("T5.07", a_task(), "/tmp/patch.diff", {"src/a.py": "K01"})

        for key in ("status", "blocked-by", "assumptions", "problem"):
            assert key in text
