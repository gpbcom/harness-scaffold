from __future__ import annotations

import shlex
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import yaml
from pydantic import JsonValue

from hscaffold.model.module.rule.enums import RuleSeverity

BROKEN = "examples/broken.txt"
CLEAN = "examples/clean.txt"
TOOL = "tools/check.py"
PREFIX = "rules/packs/acme"

TOOL_TEXT = """\
import sys
from pathlib import Path

name = sys.argv[1]
if "forbidden" not in Path(name).read_text(encoding="utf-8"):
    sys.exit(0)
print(name)
sys.exit(1)
"""

PAGE_TEXT = """\
# <a id="acme-1"></a>ACME-1: No forbidden word

## Rule

No forbidden word.

## Why

It is confusing.

## Check

The tool refuses it.
"""


def python() -> str:
    return shlex.quote(Path(sys.executable).as_posix())


def command_enforcer(line: Optional[str] = None) -> Dict[str, JsonValue]:
    text = line if line is not None else f"{python()} {TOOL} {{file}}"
    return {"kind": "command", "what": "Refuses the forbidden word.", "command": {"line": text, "output": "exit-code"}}


def pattern_enforcer(expression: str = "forbidden") -> Dict[str, JsonValue]:
    return {"kind": "pattern", "what": "Refuses the forbidden word.", "pattern": {"expression": expression}}


def review_enforcer(path: str = "docs/review.md") -> Dict[str, JsonValue]:
    return {"kind": "review", "path": path, "what": "A person reads it."}


def write(folder: Path, name: str, text: str) -> None:
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def index_line(rule_id: str, retired: bool = False) -> str:
    mark = " *Retired.*" if retired else ""
    return (
        f'- <a id="{rule_id.lower()}"></a>[**{rule_id}**](pages/{rule_id}.md) **A title for {rule_id}.**{mark} '
        f"A statement of {rule_id}.\n"
    )


def write_index(folder: Path, ids: Sequence[str], retired: Sequence[str] = ()) -> None:
    write(folder, "index.md", "# Rules\n\n" + "".join(index_line(item, item in retired) for item in ids))


def definition_text(
    rule_id: str,
    enforcers: Optional[List[Dict[str, JsonValue]]] = None,
    broken: str = BROKEN,
    clean: str = CLEAN,
    severity: RuleSeverity = RuleSeverity.ERROR,
) -> str:
    data = {
        "id": rule_id,
        "scope": {"paths": ["**"], "languages": []},
        "severity": severity.value,
        "examples": {"broken": broken, "clean": clean},
        "enforcers": enforcers if enforcers is not None else [command_enforcer()],
    }
    return yaml.safe_dump(data, sort_keys=False)


def write_examples(folder: Path, broken_text: str = "a forbidden word\n", clean_text: str = "all good\n") -> None:
    write(folder, BROKEN, broken_text)
    write(folder, CLEAN, clean_text)
    write(folder, TOOL, TOOL_TEXT)


def write_rule(
    folder: Path,
    rule_id: str,
    enforcers: Optional[List[Dict[str, JsonValue]]] = None,
    page: Optional[str] = PAGE_TEXT,
    definition: Optional[str] = "",
) -> None:
    """Write the page and the rule file of one rule: ``None`` leaves one out, ``""`` writes the default rule file."""
    if page is not None:
        write(folder, f"pages/{rule_id}.md", page)
    if definition is not None:
        write(folder, f"pages/{rule_id}.yaml", definition if definition else definition_text(rule_id, enforcers))


def write_pack(
    folder: Path, ids: Sequence[str] = ("ACME-1",), enforcers: Optional[List[Dict[str, JsonValue]]] = None
) -> List[str]:
    """Write a whole pack with the rules ``ids`` and return its files, as ``read`` receives them."""
    write(folder, "hscaffold-pack.yaml", "name: acme\nversion: 1.0.0\n")
    write_index(folder, ids)
    write_examples(folder)
    write(folder, "docs/review.md", "Read it.\n")
    for rule_id in ids:
        write_rule(folder, rule_id, enforcers)
    return pack_files(folder)


def pack_files(folder: Path) -> List[str]:
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())
