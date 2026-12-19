from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Mapping, Optional

# First-party imports
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.spec.page.id.id import SpecIdAllocator
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SpecChangeTree(SpecTree):
    """The pages of a specifications folder as they would be once a change is merged, with no file written.

    Attributes:
        texts (Dict[Path, str]): The text of each file the merge writes, by resolved path.
        logger (Logger): The logger of the tree.

    Notes:
        - A page of ``texts`` is read from its text before the disk, and a page of ``texts`` that is not on disk is
          listed with the others.
    """

    def __init__(
        self,
        folder: Path,
        texts: Mapping[Path, str],
        kinds: Optional[List[SpecKind]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create an empty tree.

        Args:
            folder (Path): The specifications folder.
            texts (Mapping[Path, str]): The whole new text of each file the merge writes, by absolute path.
            kinds (Optional[List[SpecKind]]): The kinds of page, those of the base tree by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(folder, kinds)
        self.logger = logger if logger else getLogger(__name__)
        self.texts: Dict[Path, str] = {path.resolve(): text for path, text in texts.items()}

    ############################
    # Internal Helpers Methods #
    ############################

    def _listed(self, path: Path) -> bool:
        """Tell whether a text of the merge is a page the tree lists.

        Args:
            path (Path): The resolved file.

        Returns:
            bool: ``True`` for a Markdown file below the folder, outside ``_templates``, outside a hidden folder and
                not named like the record of IDs.
        """
        try:
            parts = path.relative_to(self.folder.resolve()).parts
        except ValueError:
            return False
        hidden = any(part.startswith(self.HIDDEN) or part == SpecPageTemplate.TEMPLATES_FOLDER for part in parts[:-1])
        listed = not hidden and path.name.endswith(self.SUFFIX) and path.name != SpecIdAllocator.RECORD_NAME
        self.logger.debug("The text of %s is %s.", path.name, "a page" if listed else "left out")
        return listed

    ############################
    # Publicly Exposed Methods #
    ############################

    def paths(self) -> List[Path]:
        """List the pages of the folder and the pages the merge adds.

        Returns:
            List[Path]: The pages of the base tree and the pages of ``texts`` that are not on disk, sorted by
                relative path.
        """
        found = super().paths()
        known = {path.resolve() for path in found}
        for path in self.texts:
            if path not in known and self._listed(path):
                found.append(path)
        found.sort(key=self._relative)
        self.logger.debug("Found %d pages with the merge.", len(found))
        return found

    def add(self, path: Path) -> SpecDocument:
        """Read one page from the text of the merge when it has one, else from the base tree, and add it, once.

        Args:
            path (Path): The file of the page.

        Returns:
            SpecDocument: The parsed page, the one already added when the path is known.

        Raises:
            SESpecPageUnreadable: If the file is not in ``texts`` and cannot be read as UTF-8 text.
        """
        resolved = path.resolve()
        text = self.texts.get(resolved)
        if text is None or resolved in self.by_path:
            return super().add(path)
        document = SpecDocument(path, self._relative(path), text)
        self.documents.append(document)
        self.by_path[resolved] = document
        spec_id = self.id_of(document)
        if spec_id is not None:
            self.by_id.setdefault(spec_id, []).append(document)
        self.logger.debug("Added the page %s from the text of the merge.", document.relative)
        return document
