from __future__ import annotations

import ast
from pathlib import Path
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

ClassSite = Tuple[Path, str]


class ClassIndex:
    """The top-level classes of a tree, each known by its own definition: the file that defines it and its name.

    A base written ``Name`` in a file resolves to one definition: the class ``Name`` that file defines, else the class
    its ``from ... import Name`` (or ``... as Name``) brings in, followed through re-exports, else the only class of
    that name in the index. A name several classes share, that the file neither defines nor imports from the tree,
    resolves to none, so that a class is never taken for another class that only shares its name. A base written
    ``module.Name`` resolves only when the name is unambiguous.
    """

    def __init__(self, root: Path, classes: List[Tuple[Path, ast.ClassDef]]) -> None:
        self.root = root
        self.classes = classes
        self.sites: Dict[str, List[ClassSite]] = {}
        for path, node in classes:
            self.sites.setdefault(node.name, []).append((path, node.name))
        self.trees: Dict[Path, Optional[ast.Module]] = {}

    def _tree(self, path: Path) -> Optional[ast.Module]:
        if path not in self.trees:
            self.trees[path] = ast.parse(path.read_text(encoding="utf-8")) if path.is_file() else None
        return self.trees[path]

    def _defines(self, path: Path, name: str) -> bool:
        tree = self._tree(path)
        return tree is not None and any(isinstance(node, ast.ClassDef) and node.name == name for node in tree.body)

    def _module_file(self, path: Path, node: ast.ImportFrom) -> Optional[Path]:
        parts = node.module.split(".") if node.module else []
        if node.level:
            if node.level > len(path.parents):
                return None
            folders = [path.parents[node.level - 1].joinpath(*parts)]
        else:
            folders = [(self.root / "src").joinpath(*parts), self.root.joinpath(*parts)]
        for folder in folders:
            candidates = [folder / "__init__.py"]
            if parts:
                candidates.insert(0, folder.with_name(f"{folder.name}.py"))
            for candidate in candidates:
                if candidate.is_file():
                    return candidate
        return None

    def _imported(self, path: Path, name: str) -> Optional[Tuple[Optional[Path], str]]:
        """Return the module file in the tree (or ``None``) and the original name a ``from`` import binds to a name."""
        tree = self._tree(path)
        if tree is None:
            return None
        for node in tree.body:
            if isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if (alias.asname or alias.name) == name:
                        return self._module_file(path, node), alias.name
        return None

    def _unique(self, name: str) -> Optional[ClassSite]:
        sites = self.sites.get(name, [])
        return sites[0] if len(sites) == 1 else None

    def _resolve(self, path: Path, name: str, seen: FrozenSet[ClassSite]) -> Optional[ClassSite]:
        if (path, name) in seen:
            return None
        if self._defines(path, name):
            return (path, name)
        imported = self._imported(path, name)
        if imported is None:
            return self._unique(name)
        module_file, original = imported
        if module_file is None:
            return self._unique(original)
        return self._resolve(module_file, original, seen | {(path, name)})

    def _base_link(self, path: Path, base: ast.expr, roots: FrozenSet[str]) -> Tuple[bool, Optional[ClassSite]]:
        """Return whether a base is one of the roots, and else the definition it resolves to."""
        if isinstance(base, ast.Attribute):
            return base.attr in roots, self._unique(base.attr)
        if not isinstance(base, ast.Name):
            return False, None
        imported = self._imported(path, base.id)
        original = imported[1] if imported else base.id
        if base.id in roots or original in roots:
            return True, None
        return False, self._resolve(path, base.id, frozenset())

    def derived(self, roots: FrozenSet[str]) -> Set[ClassSite]:
        """Return the classes whose own bases resolve, transitively, to one of the roots.

        A base written with a root's name, or imported under another name from one, is that root. A class named like a
        root is left out.
        """
        found: Set[ClassSite] = set()
        targets: Dict[ClassSite, List[ClassSite]] = {}
        for path, node in self.classes:
            site = (path, node.name)
            for base in node.bases:
                rooted, target = self._base_link(path, base, roots)
                if rooted:
                    found.add(site)
                elif target is not None:
                    targets.setdefault(site, []).append(target)
        grown = True
        while grown:
            grown = False
            for site, linked in targets.items():
                if site not in found and any(target in found for target in linked):
                    found.add(site)
                    grown = True
        return {site for site in found if site[1] not in roots}
