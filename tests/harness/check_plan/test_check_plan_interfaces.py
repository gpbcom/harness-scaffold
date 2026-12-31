from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from tests.harness.check_plan.helpers import APPROVED, AWAITING, TICKET_ID, a_task, run_script, write_plan

INTERFACE = "Interface: erp_demo.thing.Thing with def make(self, count: int) -> str; raises SEThingInvalidCount."
MODULE = "backend/shared/demo/src/erp_demo/thing.py"
TEST = "backend/shared/demo/tests/test_thing.py"


class TestCheckPlanInterfaces:
    def pinned(self, task: Dict[str, JsonValue], interface: str = INTERFACE) -> Dict[str, JsonValue]:
        task["interface"] = interface
        task["brief"] = f"{task['brief']}\n\n{interface}" if interface else task["brief"]
        return task

    def tasks(self, writer: str = INTERFACE, coder: str = INTERFACE) -> List[Dict[str, JsonValue]]:
        return [
            self.pinned(a_task("K01", "test-writer", 1, files=[TEST]), writer),
            self.pinned(a_task("K02", "implementer", 2, ["K01"], [MODULE]), coder),
            self.pinned(a_task("K03", "doc-writer", 1, files=["backend/shared/demo/README.md"]), ""),
        ]

    def check(self, tmp_path: Path, tasks: List[Dict[str, JsonValue]], status: str = AWAITING) -> List[str]:
        write_plan(tmp_path, status, tasks)
        result = run_script(TICKET_ID, "--root", str(tmp_path))
        return [line for line in result.stdout.splitlines() if line]

    def test_a_plan_whose_tests_and_code_pin_the_same_interface_passes(self, tmp_path: Path) -> None:
        assert self.check(tmp_path, self.tasks()) == []

    def test_a_test_writer_that_pins_no_interface_is_refused(self, tmp_path: Path) -> None:
        problems = self.check(tmp_path, self.tasks(writer=""))
        assert len(problems) == 1
        assert "task K01: test-writer writes the tests of K02" in problems[0]
        assert "LV-P0-03" in problems[0]

    def test_an_implementer_that_pins_no_interface_is_refused(self, tmp_path: Path) -> None:
        problems = self.check(tmp_path, self.tasks(coder=""))
        assert len(problems) == 1
        assert f"task K02: implementer creates {MODULE} but pins no interface" in problems[0]

    def test_an_interface_missing_from_the_brief_does_not_count(self, tmp_path: Path) -> None:
        tasks = self.tasks()
        tasks[0]["brief"] = "Write the tests."
        problems = self.check(tmp_path, tasks)
        assert any(problem.startswith("docs/tickets/T9.99/PLAN.md: task K01:") for problem in problems)

    @pytest.mark.parametrize(
        "files",
        [
            ["backend/shared/demo/tests/helpers.py"],
            ["frontend/backoffice/e2e/pipeline.spec.ts"],
            ["frontend/packages/ui/src/button.test.ts"],
            ["infra/helm/runners/values.yaml"],
        ],
    )
    def test_an_implementer_that_creates_no_module_needs_no_interface(self, tmp_path: Path, files: List[str]) -> None:
        tasks = self.tasks(writer="", coder="")
        tasks[1]["files"] = files
        assert self.check(tmp_path, tasks) == []

    @pytest.mark.parametrize("module", ["frontend/packages/ui/src/button.ts", "frontend/backoffice/src/App.vue"])
    def test_a_typescript_module_needs_an_interface_too(self, tmp_path: Path, module: str) -> None:
        tasks = self.tasks(writer="")
        tasks[1]["agent"] = "frontend-implementer"
        tasks[1]["files"] = [module]
        assert len(self.check(tmp_path, tasks)) == 1

    def test_a_plan_written_before_the_interface_field_is_left_as_approved(self, tmp_path: Path) -> None:
        tasks = self.tasks(writer="", coder="")
        for task in tasks:
            del task["interface"]
        assert self.check(tmp_path, tasks, APPROVED) == []

    @pytest.mark.parametrize(
        "deferral",
        [
            "Same text as K01, MODELS / API. This step delivers API.",
            "Same interface text as T01 (sections A to E), copied verbatim by the workflow.",
            "Same interface as task K01.",
            "See the interface of K01.",
            "Same text as K100.",
            "Same interface text as T100, copied verbatim by the workflow.",
        ],
    )
    def test_an_interface_that_points_to_another_task_s_text_is_refused(self, tmp_path: Path, deferral: str) -> None:
        problems = self.check(tmp_path, self.tasks(coder=deferral))
        assert len(problems) == 1
        assert "task K02: its interface points to another task's" in problems[0]

    def test_an_interface_that_names_another_task_s_module_beside_its_own_text_passes(self, tmp_path: Path) -> None:
        assert self.check(tmp_path, self.tasks(coder=f"{INTERFACE} Uses the models created by K01.")) == []

    def test_a_module_adopt_gave_the_task_needs_no_interface(self, tmp_path: Path) -> None:
        tasks = self.tasks(coder="")
        tasks[1]["adopted"] = [MODULE]
        tasks[0] = self.pinned(a_task("K01", "test-writer", 1, files=[TEST]), INTERFACE)
        assert self.check(tmp_path, tasks) == []
