from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import COMMANDS_FOLDER


class CommandLineLibraryScanner(RuleScanner):
    """Typer (and the click it is built on) is imported only in ``src/hscaffold/commands/``, ``argparse`` never."""

    ALLOWED_IN_COMMANDS: ClassVar[FrozenSet[str]] = frozenset({"typer", "click"})
    NEVER: ClassVar[FrozenSet[str]] = frozenset({"argparse", "optparse", "getopt"})

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            in_commands = self.relative(path).startswith(f"{COMMANDS_FOLDER}/")
            for node in ast.walk(self.parse(path)):
                if not isinstance(node, (ast.Import, ast.ImportFrom)):
                    continue
                names = [alias.name for alias in node.names] if isinstance(node, ast.Import) else []
                if isinstance(node, ast.ImportFrom) and node.module and not node.level:
                    names = [node.module]
                for name in (name.split(".")[0] for name in names):
                    if name in self.NEVER or (name in self.ALLOWED_IN_COMMANDS and not in_commands):
                        found.append(f"{self.where(path, node.lineno)} imports {name}")
        return sorted(found)
