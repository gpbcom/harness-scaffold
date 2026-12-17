from __future__ import annotations

import inspect
from importlib import import_module
from pathlib import Path
from typing import List, Type

from tests.convention.base.scanner import RuleScanner


class RuleCatalog:
    """The rules of the convention suite: every concrete scanner below ``tests/convention/scanner/``."""

    def scanners(self) -> List[Type[RuleScanner]]:
        """Import every scanner module and return its concrete scanners, sorted by rule name."""
        folder = Path(__file__).resolve().parents[1] / "scanner"
        found: List[Type[RuleScanner]] = []
        for path in sorted(folder.rglob("*.py")):
            if path.name == "__init__.py":
                continue
            parts = path.relative_to(folder).with_suffix("").parts
            module = import_module(".".join(("tests", "convention", "scanner", *parts)))
            for _, member in inspect.getmembers(module, inspect.isclass):
                own = member.__module__ == module.__name__
                if own and issubclass(member, RuleScanner) and not inspect.isabstract(member):
                    found.append(member)
        return sorted(found, key=lambda scanner: scanner.RULE)

    def rule_names(self) -> List[str]:
        """Return the rule names, sorted."""
        return [scanner.RULE for scanner in self.scanners()]
