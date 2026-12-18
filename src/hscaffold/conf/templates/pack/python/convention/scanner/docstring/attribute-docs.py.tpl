from __future__ import annotations

import ast
import inspect
import re
from typing import ClassVar, FrozenSet, List, Set

from tests.convention.base.scanner import RuleScanner


class AttributeDocstringScanner(RuleScanner):
    """A class of ``src/`` lists every attribute under ``Attributes:``: its constants, fields and ``self.`` ones."""

    RULE: ClassVar[str] = "attribute-docs"
    TITLE: ClassVar[str] = "attribute docs"

    SECTIONS: ClassVar[FrozenSet[str]] = frozenset({"Args:", "Returns:", "Yields:", "Raises:", "Notes:"})
    ENTRY: ClassVar[re.Pattern[str]] = re.compile(r"^\s+(\w+)\s*[(:]")
    UNLISTED: ClassVar[FrozenSet[str]] = frozenset({"__all__", "__slots__", "model_config"})

    def _listed(self, docstring: str) -> Set[str]:
        listed: Set[str] = set()
        inside = False
        for line in inspect.cleandoc(docstring).split("\n"):
            stripped = line.strip()
            if stripped == "Attributes:":
                inside = True
                continue
            if inside and stripped in self.SECTIONS:
                break
            match = self.ENTRY.match(line) if inside else None
            if match:
                listed.add(match.group(1))
        return listed

    def _attributes(self, node: ast.ClassDef) -> Set[str]:
        names: Set[str] = set()
        for item in node.body:
            if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                names.add(item.target.id)
            elif isinstance(item, ast.Assign):
                names.update(target.id for target in item.targets if isinstance(target, ast.Name))
            elif isinstance(item, ast.FunctionDef) and item.name == "__init__":
                for statement in ast.walk(item):
                    targets = (
                        statement.targets
                        if isinstance(statement, ast.Assign)
                        else [statement.target]
                        if isinstance(statement, ast.AnnAssign)
                        else []
                    )
                    names.update(
                        target.attr
                        for target in targets
                        if isinstance(target, ast.Attribute)
                        and isinstance(target.value, ast.Name)
                        and target.value.id == "self"
                    )
        return {name for name in names if name not in self.UNLISTED and not name.startswith("__")}

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path, node in self.source_classes():
            missing = sorted(self._attributes(node) - self._listed(ast.get_docstring(node, clean=False) or ""))
            if missing:
                found.append(f"{self.where(path, node.lineno)} {node.name} does not list under Attributes: {missing}")
        return sorted(found)
