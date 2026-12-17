from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from tests.module.ticket.run.load.stand_in_pack_set import StandInPackSet

INTERFACE = "Module missing_quotes_module: class QuoteService"
PASSING = "def test_it() -> None:\n    assert True\n"


class TestTicketTestLoad:
    def _config(self, languages: List[str]) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": languages,
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _task(self, files: List[str], interface: str = INTERFACE) -> PlanTask:
        return PlanTask(
            id="K01",
            title="Tests",
            agent="test-writer",
            depends_on=[],
            files=files,
            brief="Write the tests.",
            done_when="They load.",
            interface=interface,
        )

    def _loader(self, languages: List[str], command: Tuple[str, ...] = ()) -> TicketTestLoad:
        packs = StandInPackSet(command) if command else StandInPackSet()
        return TicketTestLoad(self._config(languages), packs)

    def _check(self, folder: Path, files: List[str], interface: str = INTERFACE) -> str:
        return asyncio.run(self._loader(["python"]).check(folder, self._task(files, interface)))

    def test_a_test_file_that_loads_gives_an_empty_text(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text(PASSING, encoding="utf-8")
        assert self._check(tmp_path, ["test_a.py"]) == ""

    def test_an_import_of_a_module_the_interface_names_is_accepted(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text("import missing_quotes_module\n" + PASSING, encoding="utf-8")
        assert self._check(tmp_path, ["test_a.py"]) == ""

    def test_an_import_of_a_module_the_interface_does_not_name_is_reported(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text("import unnamed_other_module\n" + PASSING, encoding="utf-8")
        assert "unnamed_other_module" in self._check(tmp_path, ["test_a.py"])

    def test_a_syntax_error_gives_a_text(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text("def test_it(:\n", encoding="utf-8")
        assert self._check(tmp_path, ["test_a.py"]) != ""

    def test_a_file_that_holds_no_test_is_accepted(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text("VALUE = 1\n", encoding="utf-8")
        assert self._check(tmp_path, ["test_a.py"]) == ""

    def test_only_the_files_of_the_task_are_loaded(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text(PASSING, encoding="utf-8")
        (tmp_path / "test_other.py").write_text("def test_it(:\n", encoding="utf-8")
        assert self._check(tmp_path, ["test_a.py"]) == ""

    def test_a_file_of_the_task_that_does_not_exist_is_not_loaded(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text(PASSING, encoding="utf-8")
        assert self._check(tmp_path, ["test_a.py", "test_missing.py"]) == ""

    def test_with_no_language_nothing_runs_and_nothing_is_reported(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text("def test_it(:\n", encoding="utf-8")
        loader = self._loader([])
        assert asyncio.run(loader.check(tmp_path, self._task(["test_a.py"]))) == ""
        assert loader.skipped == {}

    def test_a_pack_with_no_loading_command_is_skipped(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.go").write_text("package a\n", encoding="utf-8")
        loader = self._loader(["go"])
        assert asyncio.run(loader.check(tmp_path, self._task(["test_a.go"]))) == ""
        assert list(loader.skipped) == ["K01"]

    def test_a_command_that_cannot_start_is_skipped(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text(PASSING, encoding="utf-8")
        loader = self._loader(["python"], (str(tmp_path / "no-such-program"),))
        assert asyncio.run(loader.check(tmp_path, self._task(["test_a.py"]))) == ""
        assert list(loader.skipped) == ["K01"]

    def test_the_skipped_reason_is_a_sentence(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text(PASSING, encoding="utf-8")
        loader = self._loader(["python"], (str(tmp_path / "no-such-program"),))
        asyncio.run(loader.check(tmp_path, self._task(["test_a.py"])))
        assert loader.skipped["K01"].endswith(".")

    def test_nothing_is_skipped_at_first(self) -> None:
        assert self._loader(["python"]).skipped == {}

    @pytest.mark.parametrize(
        ("output", "interface"),
        [
            (
                "E   ModuleNotFoundError: No module named 'erp_sales.service.quotes'\n",
                "Module erp_sales.service.quotes",
            ),
            (
                "E   ModuleNotFoundError: No module named 'erp_sales.service.quotes'\n",
                "Path erp_sales/service/quotes.py",
            ),
            (
                "E   ImportError: cannot import name 'QuoteService' from 'erp_sales.service.quotes' (/x/quotes.py)\n",
                "class QuoteService in erp_sales.service.quotes",
            ),
        ],
    )
    def test_python_errors_that_are_all_imports_the_interface_names_give_an_empty_text(
        self, output: str, interface: str
    ) -> None:
        loader = self._loader(["python"])
        assert loader.problem("python", output, ["tests/test_a.py"], interface) == ""

    def test_python_with_an_import_the_interface_does_not_name_gives_a_text_that_quotes_it(self) -> None:
        output = (
            "E   ModuleNotFoundError: No module named 'erp_sales.service.quotes'\n"
            "E   ModuleNotFoundError: No module named 'erp_other.thing'\n"
        )
        text = self._loader(["python"]).problem("python", output, ["t.py"], "Module erp_sales.service.quotes")
        assert "erp_other.thing" in text

    def test_python_with_an_unknown_name_from_a_known_module_gives_a_text(self) -> None:
        output = "E   ImportError: cannot import name 'Surprise' from 'erp_sales.service.quotes' (/x/quotes.py)\n"
        text = self._loader(["python"]).problem("python", output, ["t.py"], "erp_sales.service.quotes: QuoteService")
        assert "Surprise" in text

    def test_python_with_a_syntax_error_gives_a_text(self) -> None:
        output = "E     SyntaxError: invalid syntax\n"
        assert "SyntaxError" in self._loader(["python"]).problem("python", output, ["t.py"], INTERFACE)

    @pytest.mark.parametrize(
        "output",
        [
            "tests/a.spec.ts(1,20): error TS2307: Cannot find module '../src/QuoteList.vue' or its types.\n",
            "tests/a.spec.ts(2,10): error TS2305: Module '\"../src/q\"' has no exported member 'QuoteList'.\n",
        ],
    )
    def test_typescript_errors_that_are_all_expected_give_an_empty_text(self, output: str) -> None:
        interface = "Module src/QuoteList.vue exports QuoteList"
        assert self._loader(["python"]).problem("typescript", output, ["tests/a.spec.ts"], interface) == ""

    def test_typescript_with_an_unexpected_error_gives_a_text_that_quotes_it(self) -> None:
        output = (
            "tests/a.spec.ts(1,20): error TS2307: Cannot find module '../src/QuoteList.vue' or its types.\n"
            "tests/a.spec.ts(3,1): error TS2322: Type 'string' is not assignable to type 'number'.\n"
        )
        text = self._loader(["python"]).problem("typescript", output, ["tests/a.spec.ts"], "src/QuoteList.vue")
        assert "TS2322" in text

    def test_typescript_errors_in_files_of_other_tasks_are_ignored(self) -> None:
        output = "src/other.ts(4,1): error TS2322: Type 'string' is not assignable to type 'number'.\n"
        assert self._loader(["python"]).problem("typescript", output, ["tests/a.spec.ts"], INTERFACE) == ""

    @pytest.mark.parametrize("pack_id", ["python", "typescript"])
    def test_an_output_with_no_error_line_gives_a_text_with_its_last_lines(self, pack_id: str) -> None:
        output = "first line\nlast useful line\n"
        text = self._loader(["python"]).problem(pack_id, output, ["t.py"], INTERFACE)
        assert "last useful line" in text
