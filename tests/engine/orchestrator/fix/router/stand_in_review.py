from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class StandInReview:
    def task(self, task_id: str, files: List[str]) -> PlanTask:
        return PlanTask(
            id=task_id,
            title=f"Task {task_id}",
            agent="worker",
            depends_on=[],
            files=files,
            brief="Does the work.",
            done_when="It passes.",
        )

    def tasks(self) -> List[PlanTask]:
        return [
            self.task("K01", ["src/pkg/a.py", "tests/pkg/test_a.py"]),
            self.task("K02", ["pyproject.toml", "docs/guide.md"]),
            self.task("K03", ["src/brace/{x,y}.py"]),
        ]

    def unnamed(self) -> FixBlocker:
        return FixBlocker(source="lint", check="lint", text="The lint check fails.")

    def by_check(self) -> FixBlocker:
        return FixBlocker(
            source="checks", check="lint", text="Lint fails in `src/pkg/a.py:12:3`, and in pyproject.toml."
        )

    def by_file(self) -> FixBlocker:
        return FixBlocker(source="review", file="tests/pkg/test_a.py", line=4, text="The test is wrong.")

    def unowned(self) -> FixBlocker:
        return FixBlocker(source="review", file="elsewhere/zzz/other.py", text="This file is wrong.")

    def near(self) -> FixBlocker:
        return FixBlocker(source="review", file="src/pkg/new.py", text="This file is wrong.")

    def blockers(self) -> List[FixBlocker]:
        return [self.by_check(), self.by_file(), self.unowned()]
