from __future__ import annotations

import io
import json
from asyncio import run
from pathlib import Path
from typing import Callable, Dict, List, Sequence, Tuple

import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.pack.install.install import RulePackInstall
from hscaffold.module.rule.pack.removal.removal import RulePackRemoval
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject

PACK = "team-rules"
WORDS: Dict[str, str] = {"TR-1": "forbidden", "TR-2": "banned"}
REASON = "Generated code."
PAGE = '# <a id="{anchor}"></a>{id}: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'


def a_project(root: Path, rules: str = "") -> RulePackProject:
    """Build a project with one rule of its own, OWN-1, and no pack."""
    project = RulePackProject(root, rules)
    project.write(
        ".harness/rules/index.md",
        '# Rules\n\n- <a id="own-1"></a>[**OWN-1**](pages/OWN-1.md) **Title.** A statement.\n',
    )
    project.write(".harness/rules/pages/OWN-1.md", PAGE.format(anchor="own-1", id="OWN-1"))
    definition = {
        "id": "OWN-1",
        "examples": {"broken": "src/broken.py", "clean": "src/clean.py"},
        "enforcers": [
            {"kind": "pattern", "pattern": "never-written-word", "path": "src/a.py", "what": "No such text."}
        ],
    }
    project.write(".harness/rules/pages/OWN-1.yaml", yaml.safe_dump(definition, sort_keys=False))
    project.write(".harness/rules/enforcement.json", json.dumps({"rules": {}}))
    project.write("src/a.py", "forbidden banned\n")
    project.write("CLAUDE.md", "# Demo\n")
    project.write(".claude/rules/index.md", "# Rules\n")
    project.write("src/broken.py", "never-written-word\n")
    project.write("src/clean.py", "fine\n")
    return project


def with_pack(root: Path, pack_source: Callable[[str], LocalSource], rules: str = "") -> RulePackProject:
    """Build the project of ``a_project`` and install the pack of two rules, TR-1 and TR-2, in it."""
    project = a_project(root / "project", rules)
    source = RulePackProject.fill(pack_source(PACK), WORDS).tag("1.0.0")
    console, _ = project.console()
    code = run(RulePackInstall(project.root, console=console).add(source.url, None, True))
    assert code == ExitCode.SUCCESS
    registry = json.loads(project.read(".harness/rules/enforcement.json"))
    for rule_id in WORDS:
        registry["rules"][rule_id] = [{"kind": "test", "path": "tests/test_a.py", "what": "Proves it."}]
    project.write(".harness/rules/enforcement.json", json.dumps(registry))
    project.write("tests/test_a.py", "x\n")
    return project


def a_removal(
    project: RulePackProject, answers: Sequence[str] = (), attended: bool = False
) -> Tuple[RulePackRemoval, io.StringIO]:
    """Build the flow with a console that answers with ``answers`` when ``attended``."""
    console, stream = project.console(answers, attended)
    return RulePackRemoval(project.root, console=console), stream


def packs_of(project: RulePackProject) -> List[Dict[str, JsonValue]]:
    """Read the entries of ``rules.packs`` in harness.yaml."""
    data = yaml.safe_load(project.read("harness.yaml"))
    rules = data.get("rules") or {}
    return list(rules.get("packs") or [])
