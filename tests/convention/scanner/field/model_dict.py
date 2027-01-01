from __future__ import annotations

# Standard library imports
import ast
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Tuple

# First-party imports
from tests.convention.scanner.annotation.raw_dict import PublicRawDictScanner


class ModelDictFieldScanner(PublicRawDictScanner):
    """``model-dict-field``: no field of a Pydantic model of ``src/`` or ``packaging/`` is a dictionary.

    Notes:
        - D66 and REQ-T01-15: a field holds a Pydantic model or a list instead.
        - A dictionary is named as ``public-raw-dict`` names one, string annotations read and ``Literal`` left out.
        - ``ClassVar`` annotations, ``model_config``, private names and functions are no fields.
        - ``tests/`` and the bootstrap harness are not read.
    """

    MODEL_ROOTS: ClassVar[FrozenSet[str]] = frozenset({"BaseModel", "RootModel"})
    ROOT_MODEL: ClassVar[str] = "RootModel"
    CONFIGURATION: ClassVar[str] = "model_config"

    def _unsubscripted(self, node: ast.ClassDef) -> ast.ClassDef:
        """Return a class with the subscripts of its bases removed, since ``derived`` follows names only."""
        bases = [base.value if isinstance(base, ast.Subscript) else base for base in node.bases]
        return ast.ClassDef(name=node.name, bases=bases, keywords=[], body=[], decorator_list=[])

    def _root_names(self, tree: ast.Module) -> FrozenSet[str]:
        aliases = {
            alias.asname
            for node in tree.body
            if isinstance(node, ast.ImportFrom)
            for alias in node.names
            if alias.name == self.ROOT_MODEL and alias.asname
        }
        return frozenset(aliases | {self.ROOT_MODEL})

    def _field(self, node: ast.AnnAssign, name: str) -> bool:
        if name == self.CONFIGURATION or name.startswith("_"):
            return False
        return self.name_of(self.string_annotation(node.annotation)) != "ClassVar"

    def _model_breaches(self, path: Path, model: ast.ClassDef, roots: FrozenSet[str]) -> List[str]:
        fields = [
            f"{self.where(path, node.lineno)} {model.name}.{node.target.id} is a dictionary: "
            f"{ast.unparse(node.annotation)}"
            for node in model.body
            if isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and self._field(node, node.target.id)
            and self._names(node.annotation)
        ]
        return fields + [
            f"{self.where(path, model.lineno)} {model.name}.root is a dictionary: {ast.unparse(base)}"
            for base in model.bases
            if isinstance(base, ast.Subscript) and self.name_of(base) in roots and self._names(base.slice)
        ]

    def breaches(self) -> List[str]:
        classes: List[Tuple[Path, ast.ClassDef]] = []
        roots: FrozenSet[str] = frozenset()
        for path in self.source_files() + self.packaging_files():
            tree = self.parse(path)
            roots |= self._root_names(tree)
            classes.extend((path, node) for node in ast.walk(tree) if isinstance(node, ast.ClassDef))
        models = self.derived([(path, self._unsubscripted(node)) for path, node in classes], self.MODEL_ROOTS)
        return sorted(
            breach
            for path, node in classes
            if (path, node.name) in models
            for breach in self._model_breaches(path, node, roots)
        )
