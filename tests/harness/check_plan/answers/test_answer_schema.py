from __future__ import annotations

# Standard library imports
import copy
import json
import re
import subprocess
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.plans.answers.planner_answer import PlannerAnswer


class TestAnswerSchema:
    WORKFLOW = Path(__file__).resolve().parents[4] / ".claude" / "workflows" / "ticket-plan.js"

    def good_answer(self) -> Dict[str, JsonValue]:
        return {
            "summary": "Build the planner answer check.",
            "tasks": [
                {
                    "id": "K01",
                    "title": "Write the tests",
                    "agent": "test-writer",
                    "depends_on": [],
                    "files": ["tests/harness/check_plan/answers/test_answer_schema.py"],
                    "brief": "Write the tests first.",
                    "done_when": "The tests load.",
                    "interface": "",
                    "changes": [],
                },
                {
                    "id": "K02",
                    "title": "Write the check",
                    "agent": "implementer",
                    "depends_on": ["K01"],
                    "files": [".claude/scripts/bootstrap_harness/plans/answers/planner_answer.py"],
                    "brief": "Write the check.",
                    "done_when": "The tests pass.",
                    "interface": "class PlannerAnswer",
                    "changes": [],
                },
            ],
            "assumptions": ["Python 3.13."],
        }

    def with_value(self, path: str, value: JsonValue) -> Dict[str, JsonValue]:
        answer = copy.deepcopy(self.good_answer())
        match = re.fullmatch(r"(\w+)(?:\[(\d+)\](?:\.(\w+)(?:\[(\d+)\])?)?)?", path)
        assert match is not None
        top, first, key, second = match.groups()
        if first is None:
            answer[top] = value
        elif key is None:
            target = answer[top]
            assert isinstance(target, list)
            target[int(first)] = value
        else:
            parent = answer[top]
            assert isinstance(parent, list)
            task = parent[int(first)]
            assert isinstance(task, dict)
            if second is None:
                task[key] = value
            else:
                inner = task[key]
                assert isinstance(inner, list)
                inner[int(second)] = value
        return answer

    def without_key(self, path: str) -> Dict[str, JsonValue]:
        answer = copy.deepcopy(self.good_answer())
        if "." in path:
            tasks = answer["tasks"]
            assert isinstance(tasks, list)
            task = tasks[0]
            assert isinstance(task, dict)
            del task[path.split(".")[1]]
        else:
            del answer[path]
        return answer

    def test_a_well_formed_answer_has_no_problems(self) -> None:
        assert PlannerAnswer().problems(self.good_answer()) == []

    @pytest.mark.parametrize("blank", ["", "   "])
    @pytest.mark.parametrize(
        "path",
        [
            "summary",
            "tasks[0].title",
            "tasks[0].brief",
            "tasks[0].done_when",
            "tasks[0].files[0]",
            "assumptions[0]",
        ],
    )
    def test_a_blank_field_is_refused_with_its_path(self, path: str, blank: str) -> None:
        problems = PlannerAnswer().problems(self.with_value(path, blank))
        assert problems
        assert any(problem.startswith(f"{path}: ") for problem in problems)

    def test_an_empty_task_list_is_refused(self) -> None:
        problems = PlannerAnswer().problems(self.with_value("tasks", []))
        assert any(problem.startswith("tasks: ") for problem in problems)

    def test_a_task_without_files_is_refused(self) -> None:
        problems = PlannerAnswer().problems(self.with_value("tasks[0].files", []))
        assert any(problem.startswith("tasks[0].files: ") for problem in problems)

    @pytest.mark.parametrize("path", ["tasks[0].brief", "tasks[0].interface", "summary"])
    def test_a_missing_required_key_is_refused_naming_its_path(self, path: str) -> None:
        problems = PlannerAnswer().problems(self.without_key(path))
        assert any(path in problem for problem in problems)

    @pytest.mark.parametrize("task_id", ["T01", "K1", "K", "k01", "K100x"])
    def test_a_bad_task_id_is_refused(self, task_id: str) -> None:
        problems = PlannerAnswer().problems(self.with_value("tasks[0].id", task_id))
        assert any(problem.startswith("tasks[0].id: ") for problem in problems)

    @pytest.mark.parametrize("task_id", ["K01", "K99", "K100", "K115"])
    def test_a_task_id_of_two_or_more_digits_is_accepted(self, task_id: str) -> None:
        answer = self.with_value("tasks[0].id", task_id)
        answer = {**answer, "tasks": [answer["tasks"][0]]}
        assert PlannerAnswer().problems(answer) == []

    def test_a_dependency_past_k99_is_accepted(self) -> None:
        assert PlannerAnswer().problems(self.with_value("tasks[1].depends_on", ["K100"])) == []

    def test_an_unknown_agent_is_refused(self) -> None:
        problems = PlannerAnswer().problems(self.with_value("tasks[0].agent", "wizard"))
        assert any(problem.startswith("tasks[0].agent: ") for problem in problems)

    def test_a_dependency_that_is_not_a_task_id_is_refused(self) -> None:
        problems = PlannerAnswer().problems(self.with_value("tasks[0].depends_on", ["first"]))
        assert any(problem.startswith("tasks[0].depends_on[0]: ") for problem in problems)

    def test_a_task_that_answers_no_changes_field_is_refused(self) -> None:
        answer = self.good_answer()
        tasks = answer["tasks"]
        assert isinstance(tasks, list)
        first = tasks[0]
        assert isinstance(first, dict)
        del first["changes"]
        assert any("changes" in problem for problem in PlannerAnswer().problems(answer))

    def test_an_empty_interface_is_accepted(self) -> None:
        assert PlannerAnswer().problems(self.with_value("tasks[0].interface", "")) == []

    def test_an_empty_dependency_list_is_accepted(self) -> None:
        assert PlannerAnswer().problems(self.with_value("tasks[0].depends_on", [])) == []

    @pytest.mark.parametrize("answer", [[], "text"])
    def test_an_answer_that_is_not_an_object_is_refused(self, answer: JsonValue) -> None:
        assert len(PlannerAnswer().problems(answer)) >= 1

    def test_the_workflow_schema_is_the_engine_schema(self) -> None:
        text = self.WORKFLOW.read_text(encoding="utf-8")
        lines: List[str] = []
        for name in ("WORKERS", "TASK_ID_PATTERN", "NOT_BLANK"):
            found = re.search(rf"^const {name} = .*$", text, re.MULTILINE)
            assert found is not None
            lines.append(found.group(0))
        block = re.search(r"^const PLAN_SCHEMA = \{\n.*?^\}", text, re.MULTILINE | re.DOTALL)
        assert block is not None
        script = "\n".join([*lines, block.group(0), "process.stdout.write(JSON.stringify(PLAN_SCHEMA))"])
        result = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
        assert json.loads(result.stdout) == PlannerAnswer.SCHEMA
