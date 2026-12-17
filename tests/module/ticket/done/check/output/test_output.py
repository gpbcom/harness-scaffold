from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure
from hscaffold.module.ticket.done.check.output.output import ToolOutput

ESC = "\x1b"


class TestToolOutput:
    @pytest.fixture
    def tree(self, tmp_path: Path) -> Path:
        root = tmp_path / "a tree"
        root.mkdir()
        return root

    def _touch(self, tree: Path, *names: str) -> None:
        for name in names:
            path = tree / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x = 1\n", encoding="utf-8")

    def _found(
        self, output: str, tree: Path, folder: Optional[Path] = None
    ) -> List[Tuple[Optional[str], Optional[int]]]:
        failures = ToolOutput().failures(output, folder if folder else tree, tree)
        assert all(isinstance(failure, DoneFailure) for failure in failures)
        return [(failure.file, failure.line) for failure in failures]

    @pytest.mark.parametrize(
        ("output", "file", "line", "message"),
        [
            pytest.param(
                "F401 [*] `os` imported but unused\n --> src/a.py:1:8\n",
                "src/a.py",
                1,
                "F401 [*] `os` imported but unused",
                id="ruff-full",
            ),
            pytest.param(
                "src/a.py:1:8: F401 [*] `os` imported but unused\n",
                "src/a.py",
                1,
                "F401 [*] `os` imported but unused",
                id="ruff-concise",
            ),
            pytest.param(
                "src/a.py:3: error: Incompatible return value type  [return-value]\n",
                "src/a.py",
                3,
                "Incompatible return value type",
                id="mypy",
            ),
            pytest.param(
                "tests/test_a.py:5: AssertionError\n", "tests/test_a.py", 5, "AssertionError", id="pytest-line"
            ),
            pytest.param(
                "FAILED tests/test_a.py::test_x - assert 1 == 2\n",
                "tests/test_a.py",
                None,
                "assert 1 == 2",
                id="pytest-summary",
            ),
            pytest.param(
                "src/a.ts(3,5): error TS2322: Type 'string' is not assignable to type 'number'.\n",
                "src/a.ts",
                3,
                "TS2322",
                id="tsc-parenthesis",
            ),
            pytest.param(
                "src/a.ts:3:5 - error TS2322: Type 'string' is not assignable to type 'number'.\n",
                "src/a.ts",
                3,
                "TS2322",
                id="tsc-colon",
            ),
            pytest.param(" FAIL  src/a.test.ts > adds\n", "src/a.test.ts", None, "adds", id="vitest-fail"),
            pytest.param(" \u276f src/a.test.ts:5:17\n", "src/a.test.ts", 5, "", id="vitest-location"),
        ],
    )
    def test_the_file_and_line_a_tool_reports_are_found(
        self, tree: Path, output: str, file: str, line: Optional[int], message: str
    ) -> None:
        self._touch(tree, file)
        failures = ToolOutput().failures(output, tree, tree)
        assert len(failures) == 1
        assert failures[0].file == file
        assert failures[0].line == line
        assert message in failures[0].message

    def test_the_first_line_of_the_full_ruff_form_is_the_message(self, tree: Path) -> None:
        self._touch(tree, "src/a.py")
        output = "F401 [*] `os` imported but unused\n --> src/a.py:1:8\n  |\n1 | import os\n"
        failures = ToolOutput().failures(output, tree, tree)
        assert failures[0].message == "F401 [*] `os` imported but unused"

    def test_eslint_takes_the_file_from_the_line_above_the_error(self, tree: Path) -> None:
        self._touch(tree, "src/a.ts")
        output = f"{tree / 'src' / 'a.ts'}\n  1:7  error  'x' is assigned a value but never used  no-unused-vars\n"
        failures = ToolOutput().failures(output, tree, tree)
        assert [(f.file, f.line) for f in failures] == [("src/a.ts", 1)]
        assert "'x' is assigned a value but never used" in failures[0].message

    def test_an_eslint_item_at_line_zero_gives_the_file_with_no_line(self, tree: Path) -> None:
        self._touch(tree, "src/a.ts")
        output = f"{tree / 'src' / 'a.ts'}\n  0:0  error  Parsing error: not in the project\n"
        failures = ToolOutput().failures(output, tree, tree)
        assert [(f.file, f.line) for f in failures] == [("src/a.ts", None)]
        assert "Parsing error" in failures[0].message

    @pytest.mark.parametrize(
        "output",
        ["src/a.py:0: boom\n", "src/a.py:0:0: boom\n", "src/a.ts(0,0): boom\n", "boom\n --> src/a.py:0:0\n"],
    )
    def test_a_line_below_one_gives_the_file_with_no_line(self, tree: Path, output: str) -> None:
        self._touch(tree, "src/a.py", "src/a.ts")
        failures = ToolOutput().failures(output, tree, tree)
        assert failures[0].line is None
        assert failures[0].file is not None

    def test_colour_codes_are_ignored(self, tree: Path) -> None:
        self._touch(tree, "src/a.py")
        output = f"{ESC}[1m{ESC}[31msrc/a.py{ESC}[0m:3: {ESC}[31merror{ESC}[0m: Bad  [misc]\n"
        assert self._found(output, tree) == [("src/a.py", 3)]

    def test_an_absolute_path_comes_back_relative_to_the_tree(self, tree: Path) -> None:
        self._touch(tree, "src/a.py")
        assert self._found(f"{tree}/src/a.py:3: error: Bad  [misc]\n", tree) == [("src/a.py", 3)]

    def test_a_windows_path_comes_back_relative_with_slashes(self, tree: Path) -> None:
        self._touch(tree, "src/a.py")
        windows = str(tree).replace("/", "\\") + "\\src\\a.py"
        assert self._found(f"{windows}:3: error: Bad  [misc]\n", tree) == [("src/a.py", 3)]

    def test_a_path_relative_to_a_working_folder_is_prefixed_with_it(self, tree: Path) -> None:
        self._touch(tree, "frontend/app/src/a.ts")
        folder = tree / "frontend" / "app"
        assert self._found("src/a.ts(3,5): error TS2322: Bad.\n", tree, folder) == [("frontend/app/src/a.ts", 3)]

    @pytest.mark.parametrize(
        "location",
        [
            pytest.param("node_modules/pkg/a.js", id="node-modules"),
            pytest.param(".venv/lib/a.py", id=".venv"),
            pytest.param("lib/site-packages/pkg/a.py", id="site-packages"),
        ],
    )
    def test_a_skipped_folder_is_ignored(self, tree: Path, location: str) -> None:
        self._touch(tree, location)
        output = f"{location}:3: error: Bad  [misc]\n"
        failures = ToolOutput().failures(output, tree, tree)
        assert [f.file for f in failures] == [None]

    def test_a_location_outside_the_tree_is_ignored(self, tree: Path, tmp_path: Path) -> None:
        self._touch(tmp_path, "other.py")
        failures = ToolOutput().failures(f"{tmp_path}/other.py:3: error: Bad  [misc]\n", tree, tree)
        assert [f.file for f in failures] == [None]

    def test_a_file_missing_from_the_tree_is_ignored(self, tree: Path) -> None:
        failures = ToolOutput().failures("src/ghost.py:3: error: Bad  [misc]\n", tree, tree)
        assert [f.file for f in failures] == [None]

    def test_a_same_file_and_line_appears_once(self, tree: Path) -> None:
        self._touch(tree, "src/a.py")
        output = "src/a.py:3: error: One  [misc]\nsrc/a.py:3: error: Two  [misc]\nsrc/a.py:4: error: Three  [misc]\n"
        assert self._found(output, tree) == [("src/a.py", 3), ("src/a.py", 4)]

    def test_at_most_the_maximum_failures_come_back_in_output_order(self, tree: Path) -> None:
        self._touch(tree, "src/a.py")
        count = ToolOutput.FAILURES_MAX + 5
        output = "".join(f"src/a.py:{number}: error: Bad  [misc]\n" for number in range(1, count + 1))
        found = self._found(output, tree)
        assert found == [("src/a.py", number) for number in range(1, ToolOutput.FAILURES_MAX + 1)]

    def test_the_default_maximum_is_ten(self) -> None:
        assert ToolOutput.FAILURES_MAX == 10

    def test_an_output_without_a_location_gives_its_last_non_empty_line(self, tree: Path) -> None:
        failures = ToolOutput().failures("starting\nsomething broke\n\n  \n", tree, tree)
        assert len(failures) == 1
        assert failures[0].file is None
        assert failures[0].line is None
        assert failures[0].message == "something broke"

    @pytest.mark.parametrize("output", ["", "\n", "  \n \n"])
    def test_an_empty_output_says_the_tool_printed_nothing(self, tree: Path, output: str) -> None:
        failures = ToolOutput().failures(output, tree, tree)
        assert len(failures) == 1
        assert failures[0].file is None
        assert failures[0].message == ToolOutput.NOTHING_PRINTED

    def test_the_skipped_folders_are_the_three_dependency_folders(self) -> None:
        assert ToolOutput.SKIPPED_FOLDERS == {"node_modules", ".venv", "site-packages"}  # noqa: SIM300
