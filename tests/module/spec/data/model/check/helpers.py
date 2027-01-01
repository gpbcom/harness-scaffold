from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.code.model.enums import CodeModelKind
from hscaffold.model.extension.pack.code.model.model import CodeModel
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.description.style.style import ExtensionCommentStyle
from hscaffold.module.spec.tree.tree import SpecTree
from tests.contract.language.pack.fake.pack import FakeLanguagePack
from tests.module.spec.check.helpers import CheckProject


class DataModelProject(CheckProject):
    """A project whose specifications pass every structural check and hold two entity pages and a model file.

    The entity pages are ``ENTITY_ONE`` (Harness configuration) and ``ENTITY_TWO`` (Setup step), below a ``data``
    folder. Both list ``name`` and ``port``. With ``conflict`` the second gives ``port`` the type ``text`` where the
    first gives ``integer``, otherwise the same type with another case and spaces. The model file is
    ``MODEL_FILE``, for the stand-in pack to read.
    """

    MODEL_FILE = "src/models.py"
    MODEL_TEXT = "class HarnessConfiguration:\n    name: str\n    port: int\n    extra: str\n"
    DATA = f"{CheckProject.FEATURE}/data"
    ENTITY_ONE = f"{DATA}/e-f4-01-harness-configuration.md"
    ENTITY_TWO = f"{DATA}/e-f4-02-setup-step.md"
    FOLDERS: Dict[str, Tuple[str, str]] = {**CheckProject.FOLDERS, DATA: ("🗃️", "Data")}
    HEADER = "| Field | Type | Required | Rule | Example |\n| --- | --- | --- | --- | --- |\n"

    class StandInPack(FakeLanguagePack):
        """A pack that reads no code: ``code_models`` gives the models set for the path, and records each call."""

        def __init__(
            self,
            models: Optional[Dict[str, List[CodeModel]]] = None,
            extensions: Sequence[str] = (".py",),
        ) -> None:
            super().__init__()
            self.models = models or {}
            self.extensions = list(extensions)
            self.calls: List[Tuple[str, str]] = []

        def describe(self) -> PackDescription:
            """Describe the pack with the extensions it was given."""
            return PackDescription(
                id="stand-in",
                name="Stand-in",
                extensions=self.extensions,
                interface_version=self.INTERFACE_VERSION,
                comment_styles=[
                    ExtensionCommentStyle(extension=extension, style=CommentStyle.HASH) for extension in self.extensions
                ],
            )

        def code_models(self, path: str, source: str) -> List[CodeModel]:
            """Record the call and give the models set for the path."""
            self.calls.append((path, source))
            return list(self.models.get(path, []))

    def __init__(self, tmp_path: Path, entities: bool = True, conflict: bool = True) -> None:
        self.conflict = conflict
        super().__init__(tmp_path, populate=False)
        if entities:
            self.items.append((self.ENTITY_ONE, "entity", "🗃️", "E-F4-01", "Harness configuration"))
            self.items.append((self.ENTITY_TWO, "entity", "🗃️", "E-F4-02", "Setup step"))
        else:
            self.FOLDERS = dict(CheckProject.FOLDERS)
        self._write_tree()
        model = self.root / self.MODEL_FILE
        model.parent.mkdir(parents=True, exist_ok=True)
        model.write_text(self.MODEL_TEXT, encoding="utf-8")

    ############################
    # Internal Helpers Methods #
    ############################

    def _table(self, relative: str) -> Optional[str]:
        if relative == self.ENTITY_ONE:
            return self.HEADER + "| `name` | string | yes | Not empty | `a` |\n| `port` | integer | no | - | `1` |"
        if relative == self.ENTITY_TWO:
            port = "| `port` | text | no | - | `1` |" if self.conflict else "| `Port` |  Integer  | no | - | `1` |"
            return self.HEADER + "| `name` | String | yes | - | `a` |\n" + port
        return None

    def _page(self, item: Tuple[str, str, str, str, str], extra: str = "") -> str:
        text = super()._page(item, extra)
        table = self._table(item[0])
        if table is None:
            return text
        return re.sub(r"(## [^\n]*Fields\n\n)Filled in\.", lambda found: found.group(1) + table, text, count=1)

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def config() -> HarnessConfig:
        """Return the configuration of the project."""
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    @staticmethod
    def code_model(name: str, line: int, fields: Sequence[str], file: Optional[str] = None) -> CodeModel:
        """Build a model of the code, in ``MODEL_FILE`` by default."""
        return CodeModel(
            kind=CodeModelKind.MODEL,
            name=name,
            file=file or DataModelProject.MODEL_FILE,
            line=line,
            fields=list(fields),
        )

    def tree(self) -> SpecTree:
        """Return an empty tree on the specifications folder, for the check to fill."""
        return SpecTree(self.docs)

    def loaded(self) -> SpecTree:
        """Return a tree on the specifications folder with every page added."""
        tree = self.tree()
        for path in tree.paths():
            tree.add(path)
        return tree

    def pack(self, *models: CodeModel) -> DataModelProject.StandInPack:
        """Return a stand-in pack that gives the models for ``MODEL_FILE``."""
        return self.StandInPack({self.MODEL_FILE: list(models)})

    def fields_line(self, relative: str) -> int:
        """Return the 1-based line of the ``Fields`` heading of a page."""
        for number, line in enumerate(self.read(relative).splitlines(), start=1):
            if line.startswith("## ") and line.endswith("Fields"):
                return number
        raise AssertionError(f"No Fields heading in {relative}")

    def row_line(self, relative: str, name: str) -> int:
        """Return the 1-based line of the table row of a field, whatever its case."""
        for number, line in enumerate(self.read(relative).splitlines(), start=1):
            if line.lower().startswith(f"| `{name.lower()}` |"):
                return number
        raise AssertionError(f"No row of {name} in {relative}")
