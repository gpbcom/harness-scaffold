from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.extension.pack.importer.importer import NameImporters
from hscaffold.module.ticket.plan.importer.exception import SEPlanImporterUnownedError
from hscaffold.module.ticket.plan.importer.importer import PlanImporters


class TestPlanImporters:
    AREAS = ["src/pkg/"]
    NAME = "pkg.mod.Name"

    def _write(self, root: Path, path: str, text: str) -> None:
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def _tree(self, root: Path) -> None:
        self._write(root, "src/pkg/mod.py", "class Name:\n    pass\n")
        self._write(root, "src/pkg/user.py", "from pkg.mod import Name\n")
        self._write(root, "src/other/user.py", "from pkg.mod import Name\n")

    def _task(self, task_id: str, files: List[str], changes: Optional[List[str]] = None) -> PlanTask:
        return PlanTask(
            id=task_id,
            title=f"Task {task_id}",
            agent="doc-writer",
            depends_on=[],
            files=files,
            brief=f"Do the work of {task_id}.",
            done_when=f"The work of {task_id} is done.",
            changes=changes if changes else [],
        )

    def _problem(self, path: str, name: str, task_id: str) -> str:
        return PlanImporters.PROBLEM_LINE.format(path=path, name=name, task=task_id)

    def _warning(self, path: str, name: str, task_id: str) -> str:
        return PlanImporters.WARNING_LINE.format(path=path, name=name, task=task_id)

    def test_an_unowned_importer_inside_the_areas_is_a_problem(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        tasks = [self._task("K01", ["src/pkg/mod.py"], [self.NAME])]
        problems = PlanImporters(tmp_path, ["python"]).problems(tasks, self.AREAS)
        assert problems == [self._problem("src/pkg/user.py", self.NAME, "K01")]

    def test_check_refuses_an_unowned_importer_and_names_the_changing_tasks(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        self._write(tmp_path, "src/pkg/second.py", "class Second:\n    pass\n")
        self._write(tmp_path, "src/pkg/second_user.py", "from pkg.second import Second\n")
        tasks = [
            self._task("K01", ["src/pkg/mod.py"], [self.NAME]),
            self._task("K02", ["docs/page.md"]),
            self._task("K03", ["src/pkg/second.py"], ["pkg.second.Second"]),
        ]
        with pytest.raises(SEPlanImporterUnownedError) as raised:
            PlanImporters(tmp_path, ["python"]).check(tasks, self.AREAS)
        assert isinstance(raised.value, SEGraphError)
        assert raised.value.field == "changes"
        assert raised.value.task_ids == ["K01", "K03"]
        for expected in (self.NAME, "src/pkg/user.py", "pkg.second.Second", "src/pkg/second_user.py"):
            assert expected in str(raised.value)
        assert PlanImporters.ACTION in str(raised.value)

    @pytest.mark.parametrize("entry", ["src/pkg/user.py", "src/pkg/"])
    def test_an_importer_owned_by_a_task_or_a_folder_entry_gives_nothing(self, tmp_path: Path, entry: str) -> None:
        self._tree(tmp_path)
        tasks = [self._task("K01", ["src/pkg/mod.py"], [self.NAME]), self._task("K02", [entry, "src/other/user.py"])]
        importers = PlanImporters(tmp_path, ["python"])
        assert importers.problems(tasks, self.AREAS) == []
        assert importers.warnings(tasks, self.AREAS) == []
        importers.check(tasks, self.AREAS)

    def test_an_importer_outside_the_areas_is_a_warning_and_never_a_problem(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        tasks = [self._task("K01", ["src/pkg/mod.py", "src/pkg/user.py"], [self.NAME])]
        importers = PlanImporters(tmp_path, ["python"])
        assert importers.problems(tasks, self.AREAS) == []
        assert importers.warnings(tasks, self.AREAS) == [self._warning("src/other/user.py", self.NAME, "K01")]
        importers.check(tasks, self.AREAS)

    def test_a_name_two_tasks_change_is_said_once_for_the_first(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        tasks = [
            self._task("K01", ["src/pkg/mod.py"], [self.NAME]),
            self._task("K02", ["docs/page.md"], [self.NAME]),
        ]
        problems = PlanImporters(tmp_path, ["python"]).problems(tasks, self.AREAS)
        assert problems == [self._problem("src/pkg/user.py", self.NAME, "K01")]

    def test_a_method_change_counts_only_the_importers_that_write_the_method(self, tmp_path: Path) -> None:
        self._write(tmp_path, "src/pkg/mod.py", "class Thing:\n    def go(self) -> None:\n        pass\n")
        self._write(tmp_path, "src/pkg/caller.py", "from pkg.mod import Thing\n\nThing().go()\n")
        override = "from pkg.mod import Thing\n\n\nclass _Sub(Thing):\n    def go(self) -> None:\n        pass\n"
        self._write(tmp_path, "src/pkg/override.py", override)
        self._write(tmp_path, "src/pkg/plain.py", "from pkg.mod import Thing\n\nThing().gone()\n")
        tasks = [self._task("K01", ["src/pkg/mod.py"], ["pkg.mod.Thing.go"])]
        problems = PlanImporters(tmp_path, ["python"]).problems(tasks, self.AREAS)
        assert len(problems) == 2
        assert problems[0].startswith("src/pkg/caller.py ")
        assert problems[1].startswith("src/pkg/override.py ")

    def test_a_name_no_scanner_lists_gives_a_warning_and_no_problem(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        tasks = [self._task("K01", ["src/pkg/mod.py"], ["pkg.mod.Missing"])]
        importers = PlanImporters(tmp_path, ["python"])
        assert importers.problems(tasks, self.AREAS) == []
        assert importers.warnings(tasks, self.AREAS) == [
            PlanImporters.UNKNOWN_LINE.format(task="K01", name="pkg.mod.Missing")
        ]
        importers.check(tasks, self.AREAS)

    def test_a_pack_with_no_scanner_is_unlisted_and_warned_about(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        tasks = [self._task("K01", ["src/pkg/mod.py"], [self.NAME])]
        importers = PlanImporters(tmp_path, ["python", "typescript"])
        assert importers.unlisted() == ["typescript"]
        assert importers.warnings(tasks, self.AREAS)[0] == PlanImporters.UNLISTED_LINE.format(pack="typescript")

    def test_a_pack_with_no_scanner_refuses_nothing(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        tasks = [self._task("K01", ["src/pkg/mod.py"], [self.NAME])]
        importers = PlanImporters(tmp_path, ["typescript"])
        assert importers.problems(tasks, self.AREAS) == []
        importers.check(tasks, self.AREAS)

    @pytest.mark.parametrize(
        ("pack_ids", "unlisted"),
        [(["python"], []), (["python", "typescript"], ["typescript"])],
    )
    def test_a_plan_with_no_changes_gives_no_problem(
        self, tmp_path: Path, pack_ids: List[str], unlisted: List[str]
    ) -> None:
        self._tree(tmp_path)
        tasks = [self._task("K01", ["src/pkg/mod.py"])]
        importers = PlanImporters(tmp_path, pack_ids)
        assert importers.problems(tasks, self.AREAS) == []
        assert importers.warnings(tasks, self.AREAS) == [
            PlanImporters.UNLISTED_LINE.format(pack=pack) for pack in unlisted
        ]
        importers.check(tasks, self.AREAS)

    def test_the_listing_gives_the_names_of_the_areas(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        self._write(tmp_path, "src/other/thing.py", "class Elsewhere:\n    pass\n")
        listing = PlanImporters(tmp_path, ["python"]).listing(self.AREAS)
        assert listing == [
            NameImporters(name=self.NAME, file="src/pkg/mod.py", importers=["src/other/user.py", "src/pkg/user.py"])
        ]
