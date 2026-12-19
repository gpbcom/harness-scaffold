from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
import yaml
from pydantic import JsonValue
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.spec.impact import SpecImpactCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
RULES = "02-functional/f04-specifications/business-rules"
CITING_PAGE = f"{RULES}/br-f4-02-a-second-rule.md"
SECTIONS = ["Statement", "Why", "Examples", "Applies to", "Exceptions", "Configurable", "Open questions"]


class TestSpecImpactCommand:
    def _write_harness(self, folder: Path) -> None:
        data = {
            "project": {"name": "demo-project", "description": "A project for the spec impact tests"},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": True},
        }
        (folder / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def _write_rule(self, rules: Path, number: int, slug: str, citation: str) -> None:
        identifier = f"BR-F4-0{number}"
        body = "".join(f"## {name}\n\n{citation if name == 'Statement' else 'Written.'}\n\n" for name in SECTIONS)
        (rules / f"br-f4-0{number}-{slug}.md").write_text(
            f"🏠 [Specifications](../../../README.md) › 📏 [Business rules](README.md) › 📏 {identifier} A rule\n\n"
            f"# 📏 {identifier} A rule\n\n**Status:** ✅ specified\n\n{body}---\n\n⬆️ [Up](README.md)\n",
            encoding="utf-8",
        )

    def _write_tree(self, root: Path) -> None:
        rules = root / "02-functional" / "f04-specifications" / "business-rules"
        rules.mkdir(parents=True)
        (root / "README.md").write_text("# 🏠 Specifications\n\n**Status:** ✅ specified\n", encoding="utf-8")
        (rules / "README.md").write_text(
            "🏠 [Specifications](../../../README.md) › 📏 Business rules\n\n"
            "# 📏 Business rules\n\n**Status:** ✅ specified\n\n## Contents\n\n"
            "| | ID | Page | Status |\n|---|---|---|---|\n"
            "| 📏 | BR-F4-01 | [A rule](br-f4-01-a-first-rule.md) | ✅ |\n"
            "| 📏 | BR-F4-02 | [A rule](br-f4-02-a-second-rule.md) | ✅ |\n\n---\n\n⬆️ [Up](../README.md)\n",
            encoding="utf-8",
        )
        self._write_rule(rules, 1, "a-first-rule", "Nothing else is said here.")
        self._write_rule(rules, 2, "a-second-rule", "It builds on BR-F4-01 and changes nothing of it.")

    def _write_ticket(self, project: Path) -> None:
        folder = project / "docs" / "tickets" / "T9.99"
        folder.mkdir(parents=True)
        (folder / "TICKET.md").write_text(
            "# T9.99 A ticket\n\nIt delivers what BR-F4-01 asks for.\nIt also keeps BR-F4-02 as it is.\n",
            encoding="utf-8",
        )

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, specs: str = "docs/specs") -> Path:
        project = tmp_path / "project"
        project.mkdir()
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        self._write_harness(project)
        self._write_tree(project / specs)
        self._write_ticket(project)
        return project

    def _snapshot(self, project: Path) -> Dict[str, bytes]:
        return {str(path): path.read_bytes() for path in sorted(project.rglob("*")) if path.is_file()}

    def _line_of(self, file: Path, text: str) -> int:
        return file.read_text(encoding="utf-8").splitlines().index(text) + 1

    def _run(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, *arguments: str
    ) -> Tuple[int, str, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "impact", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    def test_an_id_cited_by_a_page_and_a_ticket_lists_both_with_their_lines(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        page_line = self._line_of(
            project / "docs" / "specs" / CITING_PAGE, "It builds on BR-F4-01 and changes nothing of it."
        )
        code, out, err = self._run(capsys, monkeypatch, "BR-F4-01")
        assert code == 0, err
        lines = out.splitlines()
        assert f"docs/specs/{CITING_PAGE}  line {page_line}  page  BR-F4-01" in lines
        assert "docs/tickets/T9.99/TICKET.md  line 3  ticket  BR-F4-01" in lines
        assert len(lines) == 2

    def test_an_id_nothing_cites_prints_that_nothing_cites_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        (project / "docs" / "tickets" / "T9.99" / "TICKET.md").write_text("# T9.99 A ticket\n", encoding="utf-8")
        code, out, err = self._run(capsys, monkeypatch, "BR-F4-02")
        assert code == 0, err
        assert out.strip() == "Nothing cites BR-F4-02."

    def test_an_unallocated_id_exits_two_and_names_the_closest_ones_on_stderr(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, out, err = self._run(capsys, monkeypatch, "BR-F4-09")
        assert code == 2
        assert out == ""
        assert "BR-F4-09" in err
        assert "BR-F4-01" in err
        assert "BR-F4-02" in err

    def test_the_json_format_prints_the_items_as_a_list_of_objects(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, out, err = self._run(capsys, monkeypatch, "BR-F4-01", "--format", "json")
        assert code == 0, err
        items = json.loads(out)
        assert isinstance(items, list)
        assert {item["kind"] for item in items} == {"page", "ticket"}
        assert all(set(item) == {"kind", "path", "line", "ids", "task"} for item in items)
        assert all(item["ids"] == ["BR-F4-01"] for item in items)
        assert {item["path"] for item in items} == {f"docs/specs/{CITING_PAGE}", "docs/tickets/T9.99/TICKET.md"}

    def test_an_unknown_format_is_a_usage_error(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, out, _err = self._run(capsys, monkeypatch, "BR-F4-01", "--format", "xml")
        assert code == 2
        assert out == ""

    def test_two_ids_give_the_union_of_their_citations(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, out, err = self._run(capsys, monkeypatch, "BR-F4-01", "BR-F4-02", "--format", "json")
        assert code == 0, err
        items: List[Dict[str, JsonValue]] = json.loads(out)
        ids = {identifier for item in items for identifier in (item["ids"] if isinstance(item["ids"], list) else [])}
        assert ids == {"BR-F4-01", "BR-F4-02"}
        assert {(item["kind"], item["path"]) for item in items} == {
            ("page", f"docs/specs/{CITING_PAGE}"),
            ("ticket", "docs/tickets/T9.99/TICKET.md"),
        }

    def test_no_id_at_all_is_a_usage_error(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, out, _err = self._run(capsys, monkeypatch)
        assert code == 2
        assert out == ""

    def test_the_folder_option_reads_that_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch, specs="specs")
        code, out, err = self._run(capsys, monkeypatch, "BR-F4-01", "--folder", "specs")
        assert code == 0, err
        assert f"specs/{CITING_PAGE}  line " in out
        assert "docs/tickets/T9.99/TICKET.md  line 3  ticket  BR-F4-01" in out

    def test_a_second_run_prints_the_same_text_and_no_file_changes(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = self._snapshot(project)
        first_code, first, _ = self._run(capsys, monkeypatch, "BR-F4-01")
        second_code, second, _ = self._run(capsys, monkeypatch, "BR-F4-01")
        assert first_code == second_code == 0
        assert first != ""
        assert first == second
        assert self._snapshot(project) == before

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("NAME", "impact"),
            ("HELP", "List every page, ticket, task, test and file that cites an ID."),
            ("ID_HELP", "ID to look for, such as BR-F4-08. Repeat it for several."),
            ("FORMAT_HELP", "Format of the list, text or json."),
            ("FOLDER_HELP", "Folder of the specifications, docs/specs when omitted."),
        ],
    )
    def test_the_helps_are_the_pinned_ones(self, name: str, expected: str) -> None:
        assert getattr(SpecImpactCommand, name) == expected

    def test_the_command_help_shows_the_pinned_texts(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "impact", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        text = " ".join(result.output.split())
        assert SpecImpactCommand.ID_HELP in text
        assert SpecImpactCommand.FORMAT_HELP in text
        assert SpecImpactCommand.FOLDER_HELP in text
