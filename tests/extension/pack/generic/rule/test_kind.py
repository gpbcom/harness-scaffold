from __future__ import annotations

import io
import json
import shlex
import sys
from asyncio import run
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.module.rule.check.check import RuleCheck

TOOL = """\
import os
import sys
from pathlib import Path

name = sys.argv[1] if len(sys.argv) > 1 else os.environ["HSCAFFOLD_RULE_FILE"]
if "forbidden" not in Path(name).read_text(encoding="utf-8"):
    sys.exit(0)
print(name)
sys.exit(1)
"""

PAGE = '# <a id="rule-1"></a>RULE-1: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
HARNESS = """project:
  name: demo
languages:
  - generic
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  rules: true
"""
BROKEN_TEXT = "a forbidden word\n"
CLEAN_TEXT = "all good\n"
PASSING_TEXT = "nothing wrong here\n"


class TestGenericRuleKind:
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
    BROKEN_CODE: ClassVar[Dict[str, str]] = {
        "python": 'def list_orders(cursor):\n    cursor.execute("SELECT * FROM orders")\n',
        "typescript": 'export function listOrders() {\n  sql.query("SELECT * FROM orders");\n}\n',
    }
    CLEAN_CODE: ClassVar[Dict[str, str]] = {
        "python": '# cursor.execute("SELECT 1")\ndef list_orders(repository):\n    return repository.all()\n',
        "typescript": '// sql.query("SELECT 1")\nexport function listOrders() {\n  return repository.all();\n}\n',
    }
    EXTENSION: ClassVar[Dict[str, str]] = {"python": "py", "typescript": "ts"}

    def _write(self, path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _line(self, root: Path, file_argument: bool) -> str:
        python = shlex.quote(Path(sys.executable).as_posix())
        tool = shlex.quote((root / "tools" / "tool.py").as_posix())
        return f"{python} {tool}" + (" {file}" if file_argument else "")

    def _enforcer(self, root: Path, kind: str) -> Dict[str, JsonValue]:
        match kind:
            case "command":
                return {"kind": "command", "what": "No forbidden word.", "command": {"line": self._line(root, True)}}
            case "test":
                return {
                    "kind": "test",
                    "path": "tools/tool.py",
                    "what": "Runs the tool.",
                    "command": {"line": self._line(root, False)},
                }
            case "structure":
                return {"kind": "structure", "path": "rules/queries/controller-sql.scm", "what": "No SQL."}
            case "review":
                return {"kind": "review", "path": "docs/review.md", "what": "A person reads it."}
            case _:
                return {"kind": "pattern", "what": "No forbidden word.", "pattern": {"expression": "forbidden"}}

    def _project(
        self, root: Path, kinds: List[str], broken: str = BROKEN_TEXT, language: str = "", extension: str = "txt"
    ) -> None:
        self._write(root / "harness.yaml", HARNESS)
        self._write(
            root / ".harness/rules/index.md",
            '# Rules\n\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Title.** A statement.\n',
        )
        self._write(root / ".harness/rules/pages/RULE-1.md", PAGE)
        self._write(root / ".harness/rules/enforcement.json", json.dumps({"rules": {}}))
        self._write(root / "tools/tool.py", TOOL)
        self._write(root / f"examples/broken.{extension}", broken)
        self._write(root / f"examples/clean.{extension}", self.CLEAN_CODE[language] if language else CLEAN_TEXT)
        if language:
            self._write(root / "rules/queries/controller-sql.scm", self.QUERIES[language])
        self._write(root / "docs/review.md", "Read it.\n")
        self._write(root / "CLAUDE.md", "# Demo\n")
        self._write(root / ".claude/rules/index.md", "# Rules\n")
        data = {
            "id": "RULE-1",
            "examples": {"broken": f"examples/broken.{extension}", "clean": f"examples/clean.{extension}"},
            "enforcers": [self._enforcer(root, kind) for kind in kinds],
        }
        self._write(root / ".harness/rules/pages/RULE-1.yaml", yaml.safe_dump(data, sort_keys=False))

    def _check(self, root: Path) -> Tuple[ExitCode, str]:
        stream = io.StringIO()
        probe = ModeProbe(
            environment={"NO_COLOR": "1", "COLUMNS": "200"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True
        )
        code = run(RuleCheck(root, console=TerminalConsole(probe=probe)).check())
        return code, " ".join(stream.getvalue().split())

    @pytest.mark.parametrize("kind", ["command", "pattern", "test"])
    def test_a_rule_that_proves_itself_on_its_examples_passes(self, tmp_path: Path, kind: str) -> None:
        self._project(tmp_path.resolve(), [kind])
        code, text = self._check(tmp_path.resolve())
        assert code == ExitCode.SUCCESS
        assert "FAIL" not in text

    @pytest.mark.parametrize("kind", ["command", "pattern", "test"])
    def test_a_rule_whose_broken_example_passes_fails(self, tmp_path: Path, kind: str) -> None:
        self._project(tmp_path.resolve(), [kind], broken=PASSING_TEXT)
        code, text = self._check(tmp_path.resolve())
        assert code == ExitCode.FAILURE
        assert "FAIL" in text

    @pytest.mark.parametrize("language", ["python", "typescript"])
    def test_a_structure_rule_on_a_language_the_engine_parses_passes(self, tmp_path: Path, language: str) -> None:
        assert EnforcerKind.STRUCTURE.value == "structure"
        self._project(
            tmp_path.resolve(),
            ["structure"],
            broken=self.BROKEN_CODE[language],
            language=language,
            extension=self.EXTENSION[language],
        )
        code, _ = self._check(tmp_path.resolve())
        assert code == ExitCode.SUCCESS

    def test_a_review_beside_a_pattern_passes(self, tmp_path: Path) -> None:
        self._project(tmp_path.resolve(), ["review", "pattern"])
        code, _ = self._check(tmp_path.resolve())
        assert code == ExitCode.SUCCESS

    def test_a_review_alone_is_refused(self, tmp_path: Path) -> None:
        self._project(tmp_path.resolve(), ["review"])
        code, text = self._check(tmp_path.resolve())
        assert code == ExitCode.FAILURE
        assert "FAIL reading only" in text
