from __future__ import annotations

import os
import shlex
import sys
from asyncio import run
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.rule.draft.addition import RuleAddition
from tests.module.lifecycle.tty import TtyProbe

HARNESS_YAML = """\
project:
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
RULE_ID = "RULE-1"
PAGES = ".harness/rules/pages"
INDEX = ".harness/rules/index.md"
REGISTRY = ".harness/rules/enforcement.json"
BROKEN_NAME = "bad.py"
CLEAN_NAME = "good.py"
BROKEN_PATH = f"{PAGES}/examples/{RULE_ID}/broken/{BROKEN_NAME}"
CLEAN_PATH = f"{PAGES}/examples/{RULE_ID}/clean/{CLEAN_NAME}"
SAVED = [
    f"{PAGES}/{RULE_ID}.md",
    f"{PAGES}/{RULE_ID}.yaml",
    BROKEN_PATH,
    CLEAN_PATH,
    INDEX,
    REGISTRY,
]
TITLE = "No forbidden word"
STATEMENT = "Never write the forbidden word."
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


def write_file(root: Path, relative: str, text: str) -> None:
    path = root.joinpath(*relative.split("/"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def project(tmp_path: Path, files: Optional[Dict[str, str]] = None) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    write_file(root, "harness.yaml", HARNESS_YAML)
    write_file(root, "CLAUDE.md", "x\n")
    write_file(root, ".claude/rules/index.md", "x\n")
    for relative, text in (files or {}).items():
        write_file(root, relative, text)
    return root


def pattern_enforcer(what: str = "Refuses the forbidden word.", expression: str = "forbidden") -> Dict[str, JsonValue]:
    return {"kind": "pattern", "what": what, "pattern": {"expression": expression}}


def tool_line(relative: str = "tools/tool.py") -> str:
    return f"{shlex.quote(Path(sys.executable).as_posix())} {relative} {{file}}"


def draft_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "title": TITLE,
        "statement": STATEMENT,
        "why": "A forbidden word breaks the build.",
        "check": "A pattern looks for the word.",
        "scope": {"paths": ["app/**/*.py"]},
        "severity": "error",
        "enforcers": [pattern_enforcer()],
        "broken": {"name": BROKEN_NAME, "text": "value = 'forbidden'\n"},
        "clean": {"name": CLEAN_NAME, "text": "value = 'allowed'\n"},
    }
    data.update(changes)
    return data


def draft_file(tmp_path: Path, **changes: JsonValue) -> Path:
    path = tmp_path / "outside" / "draft.yaml"
    path.parent.mkdir(exist_ok=True)
    path.write_text(yaml.safe_dump(draft_data(**changes), sort_keys=False), encoding="utf-8")
    return path


def snapshot(root: Path) -> Dict[str, Tuple[bytes, int]]:
    result: Dict[str, Tuple[bytes, int]] = {}
    for folder, names, files in os.walk(root):
        for name in names:
            path = Path(folder) / name
            result[str(path.relative_to(root)) + "/"] = (b"", path.stat().st_mtime_ns)
        for name in files:
            path = Path(folder) / name
            result[str(path.relative_to(root))] = (path.read_bytes(), path.stat().st_mtime_ns)
    return result


def flat(text: str) -> str:
    return " ".join(text.split())


def add(
    root: Path,
    draft: Path,
    assume_yes: bool = False,
    answers: str = "",
    interactive: bool = True,
    agent: bool = False,
) -> Tuple[ExitCode, str]:
    probe = TtyProbe(answers, interactive=interactive)
    if agent:
        probe.environment = {**probe.environment, RuleAddition.AGENT_VARIABLE: "1"}
    addition = RuleAddition(root, TerminalConsole(probe=probe))
    code = run(addition.add_draft(draft, assume_yes=assume_yes))
    return code, probe.output.getvalue()


def read_yaml(root: Path, relative: str) -> Dict[str, JsonValue]:
    loaded = yaml.safe_load(root.joinpath(*relative.split("/")).read_text(encoding="utf-8"))
    assert isinstance(loaded, dict), relative
    return loaded


def dig(value: JsonValue, *path: Union[str, int]) -> JsonValue:
    for key in path:
        if isinstance(key, str):
            assert isinstance(value, dict), path
            value = value[key]
        else:
            assert isinstance(value, list), path
            value = value[key]
    return value


def items(*values: JsonValue) -> JsonValue:
    result: List[JsonValue] = list(values)
    return result
