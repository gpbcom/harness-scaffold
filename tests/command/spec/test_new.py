from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional, Tuple

import pytest
import yaml

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.spec.new import SpecNewCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
RULES = "docs/specs/02-functional/f04-specifications/business-rules"
KINDS = "uc, fl, br, e, s, req, i, d, q"


class TestSpecNewCommand:
    def _write_harness(self, folder: Path) -> None:
        data = {
            "project": {"name": "demo-project", "description": "A project for the spec new tests"},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": True},
        }
        (folder / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def _write_specs(self, root: Path) -> Path:
        rules = root / "02-functional" / "f04-specifications" / "business-rules"
        rules.mkdir(parents=True)
        (root / "02-functional" / "README.md").write_text("# 🧩 Functional capabilities\n", encoding="utf-8")
        (root / "02-functional" / "f04-specifications" / "README.md").write_text(
            "# 📚 F4 Specifications\n", encoding="utf-8"
        )
        rows = []
        for number in range(1, 8):
            page_id = f"BR-F4-{number:02d}"
            name = f"br-f4-{number:02d}-rule-{number}.md"
            rows.append(
                f"| 📏 | {page_id} | [Rule {number}](rule-{number}.md) | ⬜ |".replace(f"rule-{number}.md)", f"{name})")
            )
            footer = ["---", ""]
            parts = []
            if number > 1:
                parts.append(
                    f"⬅️ [BR-F4-{number - 1:02d} Rule {number - 1}](br-f4-{number - 1:02d}-rule-{number - 1}.md)"
                )
            parts.append("⬆️ [Up](README.md)")
            if number < 7:
                parts.append(
                    f"➡️ [BR-F4-{number + 1:02d} Rule {number + 1}](br-f4-{number + 1:02d}-rule-{number + 1}.md)"
                )
            text = (
                f"🏠 [Specs](../../../README.md) › 📏 [Business rules](README.md) › 📏 {page_id} Rule {number}\n\n"
                f"# 📏 {page_id} Rule {number}\n\n**Status:** ⬜ to specify\n\n## Statement\n\nA rule.\n\n"
                + "\n".join(footer)
                + " · ".join(parts)
                + "\n"
            )
            (rules / name).write_text(text, encoding="utf-8")
        readme = (
            "🏠 [Specifications](../../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 Business rules\n\n"
            "# 📏 Business rules\n\n**Status:** ⬜ to specify\n\n## Contents\n\n"
            "| | ID | Page | Status |\n|---|---|---|---|\n" + "\n".join(rows) + "\n\n---\n\n⬆️ [Up](../README.md)\n"
        )
        (rules / "README.md").write_text(readme, encoding="utf-8")
        return rules

    def _snapshot(self, folder: Path) -> List[Tuple[str, bytes]]:
        return [
            (str(path.relative_to(folder)), b"" if path.is_dir() else path.read_bytes())
            for path in sorted(folder.rglob("*"))
        ]

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, specs: str = "docs/specs") -> Path:
        project = tmp_path / "project"
        project.mkdir()
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        self._write_harness(project)
        root = project / specs
        root.mkdir(parents=True)
        (root / "README.md").write_text("# 🏠 Specifications\n", encoding="utf-8")
        self._write_specs(root)
        return project

    def _run(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, *arguments: str
    ) -> Tuple[int, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "new", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    def _pages(self, project: Path, specs: str = "docs/specs") -> List[Path]:
        return sorted((project / specs / "02-functional" / "f04-specifications" / "business-rules").glob("br-f4-*.md"))

    def test_a_business_rule_gets_the_next_id_and_its_path_is_printed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, "br", "--owner", "F4", "--title", "X")
        assert code == 0, output
        lines = output.strip().splitlines()
        assert len(lines) == 1
        identifier, path = lines[0].split(" ")
        assert identifier == "BR-F4-08"
        assert path.startswith(f"{RULES}/br-f4-08-")
        assert path.endswith(".md")
        assert "\\" not in path
        assert (project / path).is_file()

    def test_an_unknown_kind_exits_two_lists_the_kinds_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = self._snapshot(project)
        code, output = self._run(capsys, monkeypatch, "zz", "--owner", "F4", "--title", "X")
        assert code == 2
        assert KINDS in output
        assert self._snapshot(project) == before

    def test_an_owner_without_a_folder_exits_two_names_the_folder_and_creates_none(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = self._snapshot(project)
        code, output = self._run(capsys, monkeypatch, "br", "--owner", "F9", "--title", "X")
        assert code == 2
        assert "f09" in output.lower()
        assert self._snapshot(project) == before

    def test_a_missing_title_exits_two_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = self._snapshot(project)
        code, _output = self._run(capsys, monkeypatch, "br", "--owner", "F4")
        assert code == 2
        assert self._snapshot(project) == before

    def test_a_batch_of_three_pages_prints_three_lines_with_consecutive_ids(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        batch = [{"kind": "br", "owner": "F4", "title": f"Batch {number}"} for number in range(3)]
        (project / "pages.json").write_text(json.dumps(batch), encoding="utf-8")
        code, output = self._run(capsys, monkeypatch, "--batch", "pages.json")
        assert code == 0, output
        lines = output.strip().splitlines()
        assert [line.split(" ")[0] for line in lines] == ["BR-F4-08", "BR-F4-09", "BR-F4-10"]
        assert all((project / line.split(" ")[1]).is_file() for line in lines)

    def test_a_batch_file_that_is_not_json_exits_two(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        (project / "pages.json").write_text("not json", encoding="utf-8")
        code, _output = self._run(capsys, monkeypatch, "--batch", "pages.json")
        assert code == 2
        assert len(self._pages(project)) == 7

    def test_the_folder_option_uses_that_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch, specs="specs")
        code, output = self._run(capsys, monkeypatch, "br", "--owner", "F4", "--title", "X", "--folder", "specs")
        assert code == 0, output
        identifier, path = output.strip().split(" ")
        assert identifier == "BR-F4-08"
        assert path.startswith("specs/02-functional/f04-specifications/business-rules/br-f4-08-")
        assert (project / path).is_file()
        assert not (project / "docs" / "specs").exists()

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("NAME", "new"),
            ("HELP", "Create a specification page with its next free ID."),
            ("KIND_HELP", "Kind of the page: uc, fl, br, e, s, req, i, d or q."),
            ("OWNER_HELP", "Capability that owns the page, F<n> or T<nn>, none for d and q."),
            ("TITLE_HELP", "Title of the page."),
            ("BATCH_HELP", "JSON file with one object (kind, owner, title) per page."),
            ("FOLDER_HELP", "Folder of the specifications, docs/specs when omitted."),
        ],
    )
    def test_the_names_and_helps_are_the_pinned_ones(self, name: str, expected: Optional[str]) -> None:
        assert getattr(SpecNewCommand, name) == expected
