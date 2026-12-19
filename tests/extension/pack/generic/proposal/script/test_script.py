from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

import pytest

from hscaffold.extension.pack.generic.proposal.script.script import ScriptProposalSource
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class TestScriptProposalSource:
    PACKAGE = (
        "{\n"
        '  "name": "app",\n'
        '  "scripts": {\n'
        '    "fmt": "prettier --write .",\n'
        '    "lint": "eslint .",\n'
        '    "check-types": "tsc --noEmit",\n'
        '    "test": "vitest run"\n'
        "  }\n"
        "}\n"
    )

    def _rows(self, proposals: List[CommandProposal]) -> List[Tuple[str, str, str, str, int]]:
        return [(p.name.value, p.command, p.working_folder, p.file, p.line) for p in proposals]

    def _write(self, folder: Path, name: str, text: str) -> None:
        (folder / name).write_text(text, encoding="utf-8")

    @pytest.mark.parametrize(
        ("lock", "runner"),
        [(None, "npm"), ("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"), ("package-lock.json", "npm")],
    )
    def test_the_lock_file_picks_the_runner(self, tmp_path: Path, lock: Optional[str], runner: str) -> None:
        self._write(tmp_path, "package.json", self.PACKAGE)
        if lock:
            self._write(tmp_path, lock, "")
        assert self._rows(ScriptProposalSource().find(tmp_path)) == [
            ("install", f"{runner} install", ".", "package.json", 1),
            ("format", f"{runner} run fmt", ".", "package.json", 4),
            ("lint", f"{runner} run lint", ".", "package.json", 5),
            ("typecheck", f"{runner} run check-types", ".", "package.json", 6),
            ("test", f"{runner} run test", ".", "package.json", 7),
        ]

    @pytest.mark.parametrize(
        ("script", "name"),
        [
            ("format", "format"),
            ("fmt", "format"),
            ("lint", "lint"),
            ("typecheck", "typecheck"),
            ("type-check", "typecheck"),
            ("check-types", "typecheck"),
            ("test", "test"),
        ],
    )
    def test_each_script_name_of_the_table_gives_its_command(self, tmp_path: Path, script: str, name: str) -> None:
        self._write(tmp_path, "package.json", f'{{\n  "scripts": {{\n    "{script}": "tool"\n  }}\n}}\n')
        rows = self._rows(ScriptProposalSource().find(tmp_path))
        assert (name, f"npm run {script}", ".", "package.json", 3) in rows

    def test_a_script_outside_the_table_gives_nothing(self, tmp_path: Path) -> None:
        self._write(tmp_path, "package.json", '{\n  "scripts": {\n    "build": "tsc",\n    "start": "node ."\n  }\n}\n')
        names = [p.name.value for p in ScriptProposalSource().find(tmp_path)]
        assert names == ["install"]

    def test_the_first_present_name_wins(self, tmp_path: Path) -> None:
        self._write(tmp_path, "package.json", '{\n  "scripts": {\n    "fmt": "a",\n    "format": "b"\n  }\n}\n')
        formats = [p for p in ScriptProposalSource().find(tmp_path) if p.name.value == "format"]
        assert [(p.command, p.line) for p in formats] == [("npm run format", 4)]

    def test_the_no_test_specified_script_is_left_out(self, tmp_path: Path) -> None:
        text = '{\n  "scripts": {\n    "test": "echo \\"Error: no test specified\\" && exit 1"\n  }\n}\n'
        self._write(tmp_path, "package.json", text)
        names = [p.name.value for p in ScriptProposalSource().find(tmp_path)]
        assert "test" not in names

    def test_composer_scripts_run_through_run_script(self, tmp_path: Path) -> None:
        self._write(
            tmp_path, "composer.json", '{\n  "scripts": {\n    "lint": "phpcs",\n    "test": "phpunit"\n  }\n}\n'
        )
        assert self._rows(ScriptProposalSource().find(tmp_path)) == [
            ("lint", "composer run-script lint", ".", "composer.json", 3),
            ("test", "composer run-script test", ".", "composer.json", 4),
        ]

    def test_the_package_file_comes_before_the_composer_file(self, tmp_path: Path) -> None:
        self._write(tmp_path, "composer.json", '{\n  "scripts": {\n    "test": "phpunit"\n  }\n}\n')
        self._write(tmp_path, "package.json", '{\n  "scripts": {\n    "test": "vitest"\n  }\n}\n')
        files = [p.file for p in ScriptProposalSource().find(tmp_path)]
        assert files == ["package.json", "package.json", "composer.json"]

    def test_a_folder_without_package_files_gives_nothing(self, tmp_path: Path) -> None:
        assert ScriptProposalSource().find(tmp_path) == []

    def test_a_file_without_scripts_gives_only_the_install(self, tmp_path: Path) -> None:
        self._write(tmp_path, "package.json", '{"name": "app"}\n')
        assert [p.name.value for p in ScriptProposalSource().find(tmp_path)] == ["install"]

    def test_a_file_that_is_no_valid_json_warns_with_its_path_and_gives_nothing(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        self._write(tmp_path, "package.json", '{"scripts": {"test": "vitest",}}')
        with caplog.at_level("DEBUG"):
            assert ScriptProposalSource().find(tmp_path) == []
        warnings = [r for r in caplog.records if r.levelname == "WARNING"]
        assert len(warnings) == 1
        assert "package.json" in warnings[0].getMessage()

    def test_a_broken_file_does_not_stop_the_next_one(self, tmp_path: Path) -> None:
        self._write(tmp_path, "package.json", "{")
        self._write(tmp_path, "composer.json", '{\n  "scripts": {\n    "test": "phpunit"\n  }\n}\n')
        assert [p.file for p in ScriptProposalSource().find(tmp_path)] == ["composer.json"]

    def test_a_link_that_leaves_the_folder_is_not_followed(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        outside = tmp_path / "outside"
        project = tmp_path / "project"
        outside.mkdir()
        project.mkdir()
        self._write(outside, "real.json", '{\n  "scripts": {\n    "test": "vitest"\n  }\n}\n')
        (project / "package.json").symlink_to(outside / "real.json")
        with caplog.at_level("DEBUG"):
            assert ScriptProposalSource().find(project) == []
        assert any(r.levelname == "WARNING" and "package.json" in r.getMessage() for r in caplog.records)

    def test_no_command_text_is_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        self._write(tmp_path, "package.json", self.PACKAGE)
        with caplog.at_level("DEBUG"):
            ScriptProposalSource().find(tmp_path)
        assert "eslint" not in caplog.text
        assert "vitest" not in caplog.text

    def test_the_folder_is_left_as_it_was(self, tmp_path: Path) -> None:
        self._write(tmp_path, "package.json", self.PACKAGE)
        ScriptProposalSource().find(tmp_path)
        assert sorted(p.name for p in tmp_path.iterdir()) == ["package.json"]
        assert (tmp_path / "package.json").read_text(encoding="utf-8") == self.PACKAGE
