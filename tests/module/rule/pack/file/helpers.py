from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.pattern.pattern import EnforcerPattern
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.model.module.rule.example.example import RuleExamples
from hscaffold.model.module.rule.pack.backlog.backlog import RuleBacklog
from hscaffold.model.module.rule.pack.rule.rule import RulePackRule
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.rule.index.page.page import RulePageFile
from hscaffold.module.rule.pack.file.file import RulePackFiles

PACK = "acme"
OWN_RULE = "OWN-1"
PAYLOAD = ["examples/py-1-broken.py", "examples/py-1-clean.py", "tests/py-1.py", "deep/er/file.txt"]
PAGE_TEXT = "# PY-1\n\n## Rule\n\nA rule.\n\n## Why\n\nA reason.\n\n## Check\n\nA check.\n"


def settings(
    rules_dir: str = "rules", index_path: str = "", pages_dir: str = "", registry_path: str = ""
) -> RulesConfig:
    """Build the rules section, every path below ``rules_dir`` unless it is given."""
    return RulesConfig.model_validate(
        {
            "dir": rules_dir,
            "index-path": index_path or f"{rules_dir}/index.md",
            "pages-dir": pages_dir or f"{rules_dir}/pages",
            "registry-path": registry_path or f"{rules_dir}/enforcement.json",
        }
    )


def a_project(root: Path, config: Optional[RulesConfig] = None) -> RulesConfig:
    """Give a project one rule of its own, in the index, its page, its rule file and the registry."""
    config = config if config else settings()
    own = Enforcer(kind=EnforcerKind.TEST, path="tests/own.py", what="own is checked")
    examples = RuleExamples(broken="examples/own-broken.py", clean="examples/own-clean.py")
    definition = RuleDefinition(id=OWN_RULE, examples=examples, enforcers=[own])
    pages = RulePageFile()
    page_path = pages.page_path(root / config.pages_dir, OWN_RULE)
    page_path.parent.mkdir(parents=True, exist_ok=True)
    page_path.write_text(PAGE_TEXT.replace("PY-1", OWN_RULE), encoding="utf-8")
    pages.definition_path(root / config.pages_dir, OWN_RULE).write_text(
        pages.render_definition(definition), encoding="utf-8"
    )
    index = RuleIndexFile(root)
    entry = RuleEntry(id=OWN_RULE, title="Own rule", statement="The project's own rule.")
    index.append(root / config.index_path, entry, index.link(root / config.index_path, page_path))
    EnforcementRegistryFile().save(
        root / config.registry_path, EnforcementRegistry(rules=[RuleEnforcement(rule_id=OWN_RULE, enforcers=[own])])
    )
    return config


def a_source(base: Path, names: Sequence[str]) -> Path:
    """Build the folder of a pack, holding the given files (POSIX paths) with their own name as content."""
    source = base / "source"
    for name in names:
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"content of {name}\n", encoding="utf-8")
    return source


def a_rule(
    rule_id: str = "PY-1",
    broken: str = "examples/py-1-broken.py",
    clean: str = "examples/py-1-clean.py",
    enforcers: Optional[List[Enforcer]] = None,
    config: Optional[RulesConfig] = None,
    pack: str = PACK,
) -> RulePackRule:
    """Build a rule of a pack whose examples are files of the pack's folder."""
    config = config if config else settings()
    folder = f"{config.rules_dir}/packs/{pack}"
    items = (
        enforcers
        if enforcers is not None
        else [Enforcer(kind=EnforcerKind.TEST, path=f"{folder}/tests/{rule_id.lower()}.py", what="the rule is tested")]
    )
    definition = RuleDefinition(
        id=rule_id, examples=RuleExamples(broken=f"{folder}/{broken}", clean=f"{folder}/{clean}"), enforcers=items
    )
    entry = RuleEntry(id=rule_id, title=f"Title of {rule_id}", statement=f"The statement of {rule_id}.")
    return RulePackRule(entry=entry, page=PAGE_TEXT.replace("PY-1", rule_id), definition=definition)


def a_pathless_enforcer(kind: str) -> Enforcer:
    """Build an enforcer of the kind ``pattern`` or ``command``, which names no path."""
    if kind == "pattern":
        return Enforcer(
            kind=EnforcerKind.PATTERN, what="no print call", pattern=EnforcerPattern(expression=r"\bprint\(")
        )
    return Enforcer(kind=EnforcerKind.COMMAND, what="the linter passes", command=EnforcerCommand(line="ruff check"))


def a_backlog(rule_id: str = "PY-1", files: Sequence[str] = ("src/old.py",)) -> RuleBacklog:
    """Build the backlog of a rule."""
    return RuleBacklog(rule=rule_id, files=list(files))


def snapshot(root: Path) -> Dict[str, bytes]:
    """Read every file below a root, by its relative POSIX path."""
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}


def index_ids(root: Path, config: RulesConfig) -> List[str]:
    """Give the IDs of the index of a project."""
    return [entry.id for entry in RuleIndexFile(root).entries(root / config.index_path)]


def registry_rules(root: Path, config: RulesConfig) -> Dict[str, List[Enforcer]]:
    """Give the enforcers of the registry of a project, by rule."""
    registry = EnforcementRegistryFile().load(root / config.registry_path)
    return {entry.rule_id: entry.enforcers for entry in registry.rules}


def write_pack(
    root: Path,
    base: Path,
    payload: Optional[Sequence[str]] = None,
    rules: Optional[Sequence[RulePackRule]] = None,
    backlogs: Optional[Sequence[RuleBacklog]] = None,
    config: Optional[RulesConfig] = None,
) -> None:
    """Write the pack ``acme`` in a project, from a source folder built in ``base``."""
    config = config if config else settings()
    source = a_source(base, PAYLOAD)
    RulePackFiles(root).write(
        config,
        PACK,
        source,
        PAYLOAD if payload is None else payload,
        [a_rule(config=config)] if rules is None else rules,
        [a_backlog()] if backlogs is None else backlogs,
    )
