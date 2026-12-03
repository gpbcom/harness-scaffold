from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.specs.commands.spec_ids_command import SpecIdsCommand
from tests.harness.check_ticket.helpers import DECISION, USE_CASE, build_root, repo_root


class TestSpecIdsCommand:
    SCRIPT = ".claude/skills/ticket/scripts/spec_ids.py"
    NOTE = "docs/notes.md"

    def run(self, args: List[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(repo_root() / self.SCRIPT), *args], capture_output=True, text=True, check=False
        )

    def write_note(self, root: Path, text: str) -> None:
        target = root / self.NOTE
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def test_without_options_the_output_and_the_exit_code_are_unchanged(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        result = self.run(["--root", str(root), "UC-F6-01", "D438"])
        assert result.stdout == f"UC-F6-01: {USE_CASE}\nD438: {DECISION}\n"
        assert result.returncode == 0
        assert result.stderr == ""

    def test_an_unknown_id_prints_unknown_and_exits_with_1(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        result = self.run(["--root", str(root), "D438", "UC-F9-99"])
        assert result.stdout == f"D438: {DECISION}\nUC-F9-99: unknown\n"
        assert result.returncode == 1

    def test_no_id_prints_nothing_and_exits_with_0(self) -> None:
        result = self.run([])
        assert result.stdout == ""
        assert result.returncode == 0

    @pytest.mark.parametrize("position", [0, 1, 2])
    def test_the_root_option_is_recognised_wherever_it_stands(self, tmp_path: Path, position: int) -> None:
        root = build_root(tmp_path)
        args = ["D438", "UC-F6-01"]
        args[position:position] = ["--root", str(root)]
        result = self.run(args)
        assert result.stdout == f"D438: {DECISION}\nUC-F6-01: {USE_CASE}\n"
        assert result.returncode == 0

    def test_the_root_option_resolves_against_the_fixture_not_the_repository(self, tmp_path: Path) -> None:
        root = tmp_path / "empty"
        (root / "docs" / "specs").mkdir(parents=True)
        result = self.run(["--root", str(root), "D438"])
        assert result.stdout == "D438: unknown\n"
        assert result.returncode == 1

    def test_in_process_the_root_option_overrides_the_constructor_root(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = build_root(tmp_path)
        code = SpecIdsCommand(root=tmp_path / "elsewhere").handle(["D438", "--root", str(root)])
        assert capsys.readouterr().out == f"D438: {DECISION}\n"
        assert code == 0

    def test_json_prints_the_pages_with_null_for_an_unknown_id(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        result = self.run(["--root", str(root), "--json", "UC-F6-01", "UC-F9-99", "D438"])
        data: Dict[str, str] = json.loads(result.stdout)
        assert data == {"UC-F6-01": USE_CASE, "UC-F9-99": None, "D438": DECISION}
        assert list(data) == ["UC-F6-01", "UC-F9-99", "D438"]
        assert result.stdout.endswith("}\n")
        assert result.returncode == 0

    def test_json_prints_a_repeated_id_once(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        result = self.run(["--root", str(root), "--json", "D438", "D438"])
        assert json.loads(result.stdout) == {"D438": DECISION}

    def test_json_without_an_id_prints_an_empty_object(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        result = self.run(["--json", "--root", str(root)])
        assert json.loads(result.stdout) == {}
        assert result.returncode == 0

    def test_json_in_process_prints_the_same_object(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root = build_root(tmp_path)
        code = SpecIdsCommand(root=root).handle(["--json", "D438", "nope"])
        assert json.loads(capsys.readouterr().out) == {"D438": DECISION, "nope": None}
        assert code == 0

    def test_scan_prints_the_citations_of_a_file(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        self.write_note(root, "Intro\nSee UC-F06-01 and D438 here.\nT1.07 and BR-F9-99 end.\n")
        result = self.run(["--root", str(root), "--scan", self.NOTE])
        assert result.returncode == 0
        assert json.loads(result.stdout) == {
            "files": [
                {
                    "path": self.NOTE,
                    "id": None,
                    "citations": [
                        {"line": 2, "column": 4, "text": "UC-F06-01", "id": "UC-F6-01", "page": USE_CASE},
                        {"line": 2, "column": 18, "text": "D438", "id": "D438", "page": DECISION},
                        {"line": 3, "column": 10, "text": "BR-F9-99", "id": "BR-F9-99", "page": None},
                    ],
                }
            ]
        }

    def test_scan_gives_the_id_of_a_file_named_after_a_page(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        result = self.run(["--root", str(root), "--scan", USE_CASE])
        data = json.loads(result.stdout)
        assert data["files"][0]["path"] == USE_CASE
        assert data["files"][0]["id"] == "UC-F6-01"

    def test_scan_keeps_the_order_of_the_files_given(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        self.write_note(root, "nothing\n")
        result = self.run(["--root", str(root), "--scan", self.NOTE, DECISION, USE_CASE])
        paths: List[str] = [item["path"] for item in json.loads(result.stdout)["files"]]
        assert paths == [self.NOTE, DECISION, USE_CASE]

    def test_scan_keeps_a_file_outside_the_root_as_given(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        outside = tmp_path / "outside.md"
        outside.write_text("D438\n", encoding="utf-8")
        result = self.run(["--root", str(root), "--scan", str(outside)])
        item = json.loads(result.stdout)["files"][0]
        assert item["path"] == str(outside)
        assert item["citations"] == [{"line": 1, "column": 0, "text": "D438", "id": "D438", "page": DECISION}]

    def test_scan_with_json_prints_the_same_object(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        self.write_note(root, "D438\n")
        plain = self.run(["--root", str(root), "--scan", self.NOTE])
        with_json = self.run(["--root", str(root), "--json", "--scan", self.NOTE])
        assert with_json.stdout == plain.stdout

    def test_scan_columns_count_characters_and_the_output_is_not_escaped(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        self.write_note(root, "é D438\n")
        result = self.run(["--root", str(root), "--scan", self.NOTE])
        assert json.loads(result.stdout)["files"][0]["citations"][0]["column"] == 2

    def test_scan_in_process_reads_a_relative_file_from_the_root(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = build_root(tmp_path)
        self.write_note(root, "D438\n")
        code = SpecIdsCommand(root=root).handle(["--scan", self.NOTE])
        assert json.loads(capsys.readouterr().out)["files"][0]["path"] == self.NOTE
        assert code == 0

    def test_a_root_without_a_value_exits_with_2_and_prints_nothing(self) -> None:
        result = self.run(["D438", "--root"])
        assert result.returncode == 2
        assert result.stdout == ""
        assert result.stderr != ""

    def test_a_root_naming_no_folder_exits_with_2(self, tmp_path: Path) -> None:
        result = self.run(["--root", str(tmp_path / "missing"), "D438"])
        assert result.returncode == 2
        assert result.stdout == ""
        assert result.stderr != ""

    def test_scan_with_no_file_exits_with_2(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        result = self.run(["--root", str(root), "--scan"])
        assert result.returncode == 2
        assert result.stdout == ""
        assert result.stderr != ""

    def test_scan_of_a_missing_file_exits_with_2(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        result = self.run(["--root", str(root), "--scan", "docs/missing.md"])
        assert result.returncode == 2
        assert result.stdout == ""
        assert result.stderr != ""

    def test_scan_of_a_file_that_is_not_utf8_exits_with_2(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        (root / self.NOTE).parent.mkdir(parents=True, exist_ok=True)
        (root / self.NOTE).write_bytes(b"D438 \xff\xfe\n")
        result = self.run(["--root", str(root), "--scan", self.NOTE])
        assert result.returncode == 2
        assert result.stdout == ""
        assert result.stderr != ""

    def test_in_process_a_refusal_returns_2_and_prints_nothing(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = SpecIdsCommand(root=tmp_path).handle(["--scan"])
        assert code == 2
        assert capsys.readouterr().out == ""
