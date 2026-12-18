from __future__ import annotations

import io
import json
import os
from asyncio import run
from pathlib import Path
from typing import ClassVar, Dict, Tuple

import pytest
import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.rule.check.check import RuleCheck

QUERY = "rules/queries/controller-sql.scm"


class TestCheck:
    HARNESS: ClassVar[str] = """project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  rules: true
"""
    PAGE: ClassVar[str] = '# <a id="rule-1"></a>RULE-1: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
    QUERIES: ClassVar[Dict[str, str]] = {
        "python": (
            "(call function: (attribute object: (identifier) @client attribute: (identifier) @method) "
            '(#eq? @client "cursor") (#eq? @method "execute")) @violation\n'
        ),
        "typescript": (
            "(call_expression function: (member_expression object: (identifier) @client "
            'property: (property_identifier) @method) (#eq? @client "sql") (#eq? @method "query")) @violation\n'
        ),
    }
    NOTHING: ClassVar[Dict[str, str]] = {
        "python": (
            "(call function: (attribute object: (identifier) @client attribute: (identifier) @method) "
            '(#eq? @client "nothing") (#eq? @method "nothing")) @violation\n'
        ),
        "typescript": (
            "(call_expression function: (member_expression object: (identifier) @client "
            'property: (property_identifier) @method) (#eq? @client "nothing") (#eq? @method "nothing")) @violation\n'
        ),
    }
    EXTENSION: ClassVar[Dict[str, str]] = {"python": "py", "typescript": "ts"}
    BROKEN_TEXT: ClassVar[Dict[str, str]] = {
        "python": 'def list_orders(cursor):\n    cursor.execute("SELECT * FROM orders")\n',
        "typescript": 'export function listOrders() {\n  sql.query("SELECT * FROM orders");\n}\n',
    }
    CLEAN_TEXT: ClassVar[Dict[str, str]] = {
        "python": (
            '# cursor.execute("SELECT * FROM orders")\ndef list_orders(repository):\n    return repository.all()\n'
        ),
        "typescript": (
            '// sql.query("SELECT * FROM orders")\nexport function listOrders() {\n  return repository.all();\n}\n'
        ),
    }

    def _write(self, path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _snapshot(self, root: Path) -> Dict[str, Tuple[bytes, int]]:
        result: Dict[str, Tuple[bytes, int]] = {}
        for folder, _, names in os.walk(root):
            for name in names:
                path = Path(folder) / name
                result[str(path)] = (path.read_bytes(), path.stat().st_mtime_ns)
        return result

    def _project(self, root: Path, language: str, query: str, with_query: bool = True) -> None:
        extension = self.EXTENSION[language]
        self._write(root / "harness.yaml", self.HARNESS)
        index = '- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Title.** A statement.\n'
        self._write(root / ".harness/rules/index.md", "# Rules\n\n" + index)
        self._write(root / ".harness/rules/pages/RULE-1.md", self.PAGE)
        self._write(root / ".harness/rules/enforcement.json", json.dumps({"rules": {}}))
        self._write(root / "tests/test_a.py", "x\n")
        self._write(root / "CLAUDE.md", "# Demo\n")
        self._write(root / ".claude/rules/index.md", "# Rules\n")
        self._write(root / "agents/reviewer.md", "x\n")
        self._write(root / f"examples/broken.{extension}", self.BROKEN_TEXT[language])
        self._write(root / f"examples/clean.{extension}", self.CLEAN_TEXT[language])
        if with_query:
            self._write(root / QUERY, query)
        data = {
            "id": "RULE-1",
            "examples": {"broken": f"examples/broken.{extension}", "clean": f"examples/clean.{extension}"},
            "enforcers": [{"kind": "structure", "path": QUERY, "what": "A controller never calls a SQL client."}],
        }
        self._write(root / ".harness/rules/pages/RULE-1.yaml", yaml.safe_dump(data, sort_keys=False))

    def _flow(self, root: Path) -> Tuple[RuleCheck, io.StringIO]:
        stream = io.StringIO()
        probe = ModeProbe(
            environment={"NO_COLOR": "1", "COLUMNS": "200"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True
        )
        return RuleCheck(root, console=TerminalConsole(probe=probe)), stream

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_proved_structure_rule_succeeds_and_shows_its_enforcer_kind(self, tmp_path: Path, language: str) -> None:
        self._project(tmp_path, language, self.QUERIES[language])
        flow, stream = self._flow(tmp_path)
        assert run(flow.check()) == ExitCode.SUCCESS
        output = stream.getvalue()
        assert "FAIL" not in output
        assert "structure" in output

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_query_that_matches_nothing_fails_naming_the_broken_example(self, tmp_path: Path, language: str) -> None:
        self._project(tmp_path, language, self.NOTHING[language])
        flow, stream = self._flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        output = " ".join(stream.getvalue().split())
        assert "broken example passes" in output
        assert f"examples/broken.{self.EXTENSION[language]}" in output

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_structure_enforcer_whose_query_file_is_missing_fails(self, tmp_path: Path, language: str) -> None:
        self._project(tmp_path, language, "", with_query=False)
        flow, stream = self._flow(tmp_path)
        assert run(flow.check()) == ExitCode.FAILURE
        assert "path not found" in " ".join(stream.getvalue().split())

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_second_run_leaves_every_file_unchanged(self, tmp_path: Path, language: str) -> None:
        self._project(tmp_path, language, self.QUERIES[language])
        before = self._snapshot(tmp_path)
        run(self._flow(tmp_path)[0].check())
        run(self._flow(tmp_path)[0].check())
        assert self._snapshot(tmp_path) == before
