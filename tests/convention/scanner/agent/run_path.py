from __future__ import annotations

import ast
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List

from tests.convention.base.rule import RuleScanner


class AgentRunPathScanner(RuleScanner):
    """agent-run-path: only ``engine/`` runs an agent, and ``module/`` names no tier and no tool."""

    ENGINE_FOLDER: ClassVar[str] = "src/hscaffold/engine"
    MODULE_FOLDER: ClassVar[str] = "src/hscaffold/module"
    RUN_NAMES: ClassVar[FrozenSet[str]] = frozenset({"AgentRunFactory", "AgentRun", "AgentRequest"})
    KIND_NAMES: ClassVar[FrozenSet[str]] = frozenset({"AgentTier", "AgentTool"})
    TIER_CONSTANT: ClassVar[str] = "TIER"

    def _below(self, path: Path, folder: str) -> bool:
        return self.relative(path).startswith(f"{folder}/")

    def _call_breaches(self, path: Path, tree: ast.Module) -> List[str]:
        found: List[str] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = self.name_of(node.func)
            if name in self.RUN_NAMES:
                where = self.where(path, node.lineno)
                found.append(f"{where} calls {name} outside engine/, against the one agent path")
        return found

    def _named(self, node: ast.AST) -> List[str]:
        if isinstance(node, ast.Name):
            return [node.id]
        if isinstance(node, ast.Attribute):
            return [node.attr]
        if isinstance(node, ast.ImportFrom):
            return [alias.name for alias in node.names]
        return []

    def _kind_breaches(self, path: Path, tree: ast.Module) -> List[str]:
        first_lines: Dict[str, int] = {}
        for node in ast.walk(tree):
            if not isinstance(node, (ast.expr, ast.stmt)):
                continue
            for name in self._named(node):
                if name in self.KIND_NAMES:
                    first_lines[name] = min(node.lineno, first_lines.get(name, node.lineno))
        return [
            f"{self.where(path, line)} names {name} in module/, against the one agent path"
            for name, line in first_lines.items()
        ]

    def _targets(self, node: ast.stmt) -> List[ast.expr]:
        if isinstance(node, ast.Assign):
            return node.targets
        if isinstance(node, ast.AnnAssign):
            return [node.target]
        return []

    def _tier_breaches(self, path: Path, tree: ast.Module) -> List[str]:
        found: List[str] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.ClassDef):
                continue
            for statement in node.body:
                if any(self.name_of(target) == self.TIER_CONSTANT for target in self._targets(statement)):
                    where = self.where(path, statement.lineno)
                    found.append(f"{where} {node.name}.TIER is a tier constant in module/, against the one agent path")
        return found

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            tree = self.parse(path)
            if not self._below(path, self.ENGINE_FOLDER):
                found.extend(self._call_breaches(path, tree))
            if self._below(path, self.MODULE_FOLDER):
                found.extend(self._kind_breaches(path, tree))
                found.extend(self._tier_breaches(path, tree))
        return sorted(found)
