from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.run.exception import SETicketRunPathMissing
from hscaffold.module.ticket.run.gate.gate import TicketRunGate
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.run.helpers import TICKET, a_task, git, write_approved_plan


class TestTicketRunGateCitedPaths:
    def _page(self, root: Path, relative: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("page\n", encoding="utf-8")

    def _missing(self, root: Path, tasks: List[PlanTask]) -> List[str]:
        return TicketRunGate(root).missing_paths(TICKET, tasks)

    def _ignoring_build(self, root: Path) -> None:
        git(root, "init")
        (root / ".gitignore").write_text("build/\n", encoding="utf-8")

    def _a_test_task(self, brief: str, interface: str = "No interface.") -> PlanTask:
        return a_task("K01", agent="test-writer", files=["tests/x/test_y.py"], brief=brief, interface=interface)

    @pytest.mark.parametrize("path", ["src/base/builder.py", ".github/workflows/ci.yml", "docs/tickets/T1.01/"])
    def test_a_code_span_that_reads_as_a_path_is_cited(self, tmp_path: Path, path: str) -> None:
        assert TicketRunGate(tmp_path).cited_paths(f"Read `{path}` first.") == [path]

    @pytest.mark.parametrize(
        "span",
        [
            "feature/tickets",
            "origin/develop",
            "uv run pytest tests/x",
            "src/**/*.py",
            "https://x.org/a.py",
            "tasks[].definition",
            "src/module/...",
        ],
    )
    def test_a_code_span_that_reads_as_no_path_is_left_out(self, tmp_path: Path, span: str) -> None:
        brief = f"Read `{span}` and `src/base/builder.py`."
        assert TicketRunGate(tmp_path).cited_paths(brief) == ["src/base/builder.py"]

    def test_each_cited_path_is_kept_once_in_the_order_of_the_brief(self, tmp_path: Path) -> None:
        brief = "Read `src/z.py`, then `docs/a.md`, then `src/z.py` again and `docs/a.md`."
        assert TicketRunGate(tmp_path).cited_paths(brief) == ["src/z.py", "docs/a.md"]

    def test_a_cited_path_that_is_not_in_the_tree_is_named_with_its_task(self, tmp_path: Path) -> None:
        tasks = [a_task("K01", brief="Extend `src/base/builder.py`.")]
        assert self._missing(tmp_path, tasks) == ["K01: src/base/builder.py"]

    @pytest.mark.parametrize("existing", ["src/base/builder.py", f"docs/tickets/{TICKET}/src/base/builder.py"])
    def test_a_cited_path_found_from_the_root_or_the_folder_of_the_ticket_is_left_out(
        self, tmp_path: Path, existing: str
    ) -> None:
        self._page(tmp_path, existing)
        tasks = [a_task("K01", brief="Extend `src/base/builder.py`, not `src/base/other.py`.")]
        assert self._missing(tmp_path, tasks) == ["K01: src/base/other.py"]

    @pytest.mark.parametrize("created", ["src/base/builder.py", "src/base/"])
    def test_a_cited_path_that_a_task_creates_is_left_out(self, tmp_path: Path, created: str) -> None:
        tasks = [
            a_task("K01", files=[created]),
            a_task("K02", depends_on=["K01"], brief="Use `src/base/builder.py`, not `src/other/gone.py`."),
        ]
        assert self._missing(tmp_path, tasks) == ["K02: src/other/gone.py"]

    def test_the_links_of_a_task_come_before_its_cited_paths_and_no_path_is_named_twice(self, tmp_path: Path) -> None:
        tasks = [a_task("K01", brief="Extend `src/z.py`, read [the page](docs/a.md) and `docs/a.md`.")]
        assert self._missing(tmp_path, tasks) == ["K01: docs/a.md", "K01: src/z.py"]

    def test_a_cited_folder_under_which_a_task_builds_a_file_is_left_out(self, tmp_path: Path) -> None:
        tasks = [
            a_task("K01", files=["src/pkg/new/thing.py"]),
            a_task("K02", depends_on=["K01"], brief="Fill `src/pkg/new/`, not `src/pkg/gone/`."),
        ]
        assert self._missing(tmp_path, tasks) == ["K02: src/pkg/gone/"]

    @pytest.mark.parametrize("built", ["src/pkg/new/README.md", "src/pkg/new/.graphify/graph.svg"])
    def test_a_cited_folder_that_only_gets_a_readme_or_a_graph_is_named(self, tmp_path: Path, built: str) -> None:
        tasks = [a_task("K01", files=[built]), a_task("K02", depends_on=["K01"], brief="Fill `src/pkg/new/`.")]
        assert self._missing(tmp_path, tasks) == ["K02: src/pkg/new/"]

    @pytest.mark.parametrize(
        ("built", "cited"),
        [
            ("src/pkg/tests/x/test_y.py", "tests/x/test_y.py"),
            ("src/a/fixtures", "a/fixtures/one.txt"),
        ],
    )
    def test_a_cited_path_relative_to_a_package_that_a_task_builds_is_left_out(
        self, tmp_path: Path, built: str, cited: str
    ) -> None:
        tasks = [a_task("K01", files=[built]), a_task("K02", depends_on=["K01"], brief=f"Run `{cited}`.")]
        assert self._missing(tmp_path, tasks) == []

    def test_a_cited_path_that_is_no_whole_trailing_part_of_a_task_file_is_named(self, tmp_path: Path) -> None:
        tasks = [
            a_task("K01", files=["src/pkg/tests/x/test_y.py"]),
            a_task("K02", depends_on=["K01"], brief="Run `sts/x/test_y.py`."),
        ]
        assert self._missing(tmp_path, tasks) == ["K02: sts/x/test_y.py"]

    @pytest.mark.parametrize(
        ("brief", "interface"),
        [
            ("Write `data/one.yaml` under tmp_path.", "No interface."),
            ("Write `data/one.yaml` first.", "Every file is made under tmp_path."),
        ],
    )
    def test_a_fixture_that_a_test_task_makes_in_tmp_path_is_left_out(
        self, tmp_path: Path, brief: str, interface: str
    ) -> None:
        self._page(tmp_path, "data/other.yaml")
        assert self._missing(tmp_path, [self._a_test_task(brief, interface)]) == []

    def test_a_link_of_a_test_task_that_names_tmp_path_is_named(self, tmp_path: Path) -> None:
        tasks = [self._a_test_task("Write [one](data/one.yaml) under tmp_path.")]
        assert self._missing(tmp_path, tasks) == ["K01: data/one.yaml"]

    def test_a_task_with_a_file_outside_tests_is_no_test_task_and_its_path_is_named(self, tmp_path: Path) -> None:
        tasks = [a_task("K01", files=["tests/x/test_y.py", "src/a.py"], brief="Write `data/one.yaml` in tmp_path.")]
        assert self._missing(tmp_path, tasks) == ["K01: data/one.yaml"]

    def test_a_path_of_a_folder_that_is_nowhere_cited_by_a_test_task_is_left_out(self, tmp_path: Path) -> None:
        tasks = [self._a_test_task("Read `sample/data/one.yaml`.")]
        assert self._missing(tmp_path, tasks) == []

    def test_a_path_of_a_folder_in_the_tree_cited_by_a_test_task_is_named(self, tmp_path: Path) -> None:
        self._page(tmp_path, "sample/data/other.yaml")
        tasks = [self._a_test_task("Read `sample/data/one.yaml`.")]
        assert self._missing(tmp_path, tasks) == ["K01: sample/data/one.yaml"]

    def test_a_path_of_a_folder_a_task_builds_in_cited_by_a_test_task_is_named(self, tmp_path: Path) -> None:
        tasks = [
            self._a_test_task("Read `sample/data/one.yaml`."),
            a_task("K02", depends_on=["K01"], files=["sample/data/two.yaml"]),
        ]
        assert self._missing(tmp_path, tasks) == ["K01: sample/data/one.yaml"]

    def test_the_paths_that_git_ignores_are_returned_in_their_order(self, tmp_path: Path) -> None:
        self._ignoring_build(tmp_path)
        paths = ["build/out.txt", "src/a.py", "build/also.txt"]
        assert asyncio.run(TicketRunGate(tmp_path).ignored(paths)) == ["build/out.txt", "build/also.txt"]

    def test_the_check_passes_a_brief_that_cites_only_a_path_git_ignores(self, tmp_path: Path) -> None:
        write_approved_plan(tmp_path, [a_task("K01", brief="Read `build/out.txt`.")])
        self._ignoring_build(tmp_path)
        adapter = StandInAiToolAdapter()
        assert asyncio.run(TicketRunGate(tmp_path, adapter=adapter).check(TICKET)) is adapter

    def test_the_check_names_the_missing_path_and_not_the_one_git_ignores(self, tmp_path: Path) -> None:
        write_approved_plan(tmp_path, [a_task("K01", brief="Read `build/out.txt` and `src/gone.py`.")])
        self._ignoring_build(tmp_path)
        gate = TicketRunGate(tmp_path, adapter=StandInAiToolAdapter())
        with pytest.raises(SETicketRunPathMissing) as caught:
            asyncio.run(gate.check(TICKET))
        assert "K01: src/gone.py" in str(caught.value)
        assert "build/out.txt" not in str(caught.value)
