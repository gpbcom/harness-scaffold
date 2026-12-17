from __future__ import annotations

import ast
from typing import List, Optional, Tuple

from tests.convention.base.rule import RuleScanner
from tests.convention.helpers import SOURCE_FOLDER


class PackAdapterImportScanner(RuleScanner):
    """A pack or an adapter imports the engine's interfaces, never another pack or adapter.

    A pack is ``hscaffold/extension/pack/<name>/``, an adapter ``hscaffold/extension/adapter/<kind>/<name>/``. The
    modules above them (``hscaffold.extension.pack``, ``hscaffold.extension.adapter.<kind>``) are the interfaces, and
    may be imported.
    """

    def _leaf(self, parts: Tuple[str, ...]) -> Optional[Tuple[str, ...]]:
        """Return the pack or adapter folder a module path is in, or None when it is an interface or neither."""
        if parts[:1] != ("extension",):
            return None
        base = self.root / SOURCE_FOLDER / "extension"
        if len(parts) >= 3 and parts[1] == "pack" and (base / "pack" / parts[2]).is_dir():
            return parts[1:3]
        if len(parts) >= 4 and parts[1] == "adapter" and (base / "adapter" / parts[2] / parts[3]).is_dir():
            return parts[1:4]
        return None

    def _own(self, parts: Tuple[str, ...]) -> Optional[Tuple[str, ...]]:
        if len(parts) >= 4 and parts[:2] == ("extension", "pack"):
            return parts[1:3]
        if len(parts) >= 5 and parts[:2] == ("extension", "adapter"):
            return parts[1:4]
        return None

    def _targets(self, node: ast.AST, package: Tuple[str, ...]) -> List[Tuple[str, ...]]:
        if isinstance(node, ast.Import):
            return [tuple(alias.name.split(".")) for alias in node.names]
        if isinstance(node, ast.ImportFrom):
            if node.level:
                base = package[: len(package) - node.level + 1]
                module = tuple(node.module.split(".")) if node.module else ()
                return [("hscaffold", *base, *module)]
            return [tuple(node.module.split("."))] if node.module else []
        return []

    def breaches(self) -> List[str]:
        found: List[str] = []
        base = self.root / SOURCE_FOLDER
        for path in self.source_files():
            parts = path.relative_to(base).parts
            own = self._own(parts)
            if own is None:
                continue
            for node in ast.walk(self.parse(path)):
                if not isinstance(node, (ast.Import, ast.ImportFrom)):
                    continue
                for target in self._targets(node, parts[:-1]):
                    if target[:1] != ("hscaffold",):
                        continue
                    other = self._leaf(target[1:])
                    if other is not None and other != own:
                        found.append(f"{self.where(path, node.lineno)} {'/'.join(own)} imports {'/'.join(other)}")
        return sorted(found)
