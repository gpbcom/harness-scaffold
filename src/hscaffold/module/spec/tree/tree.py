from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.model.module.spec.kind.enums import SpecOwnerKind
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.spec.exception import SESpecPageUnreadable
from hscaffold.module.spec.page.id.record import RetiredIdRecord
from hscaffold.module.spec.page.kind.kind import SpecKindCatalog
from hscaffold.module.spec.page.template.template import PageTemplateSource
from hscaffold.module.spec.tree.document.document import SpecDocument


class SpecTree:
    """The pages of a specifications folder, each read and parsed once and indexed.

    Attributes:
        SUFFIX (ClassVar[str]): The extension of a page.
        HIDDEN (ClassVar[str]): The start of the name of a hidden folder.
        OWNED_ID (ClassVar[str]): The pattern of an ID with an owner at the start of a file name.
        OWNERLESS_ID (ClassVar[str]): The pattern of an ID with no owner at the start of a file name.
        PREFIX (ClassVar[str]): The pattern of the prefix of an ID.
        OWNER_LETTERS (ClassVar[Dict[SpecOwnerKind, str]]): The letter of each kind of owner in an ID.
        BEFORE (ClassVar[str]): The pattern of what must not come before an ID in a text.
        AFTER (ClassVar[str]): The pattern of what must not come after an ID in a text.
        folder (Path): The specifications folder.
        kinds (List[SpecKind]): The kinds of page, the catalogue ones then the persona one.
        documents (List[SpecDocument]): The pages added so far, in the order they were added.
        by_path (Dict[Path, SpecDocument]): The documents by resolved path.
        by_id (Dict[str, List[SpecDocument]]): The pages by ID.
        citation (Optional[str]): The pattern of an ID in a text, once built.
        logger (Logger): The logger of the tree.
    """

    SUFFIX: ClassVar[str] = ".md"
    HIDDEN: ClassVar[str] = "."
    OWNED_ID: ClassVar[str] = r"^([a-z]+-[ft]\d+-\d+)(?=-|\.|$)"
    OWNERLESS_ID: ClassVar[str] = r"^([a-z]+)(\d+)(?=-|\.|$)"
    PREFIX: ClassVar[str] = r"^[A-Z]+"
    OWNER_LETTERS: ClassVar[Dict[SpecOwnerKind, str]] = {SpecOwnerKind.FUNCTIONAL: "F", SpecOwnerKind.TECHNICAL: "T"}
    BEFORE: ClassVar[str] = r"(?<![A-Za-z0-9_-])"
    AFTER: ClassVar[str] = r"(?![A-Za-z0-9_-]|\.\d)"

    def __init__(self, folder: Path, kinds: Optional[List[SpecKind]] = None, logger: Optional[Logger] = None) -> None:
        """Create an empty tree.

        Args:
            folder (Path): The specifications folder.
            kinds (Optional[List[SpecKind]]): The kinds of page, those of the catalogue and the persona kind by
                default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.folder = folder
        if kinds is None:
            kinds = SpecKindCatalog().kinds() + SpecKindCatalog(Path(__file__).resolve().parent).kinds()
        self.kinds = kinds
        self.documents: List[SpecDocument] = []
        self.by_path: Dict[Path, SpecDocument] = {}
        self.by_id: Dict[str, List[SpecDocument]] = {}
        self.citation: Optional[str] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self, path: Path) -> str:
        """Give the path of a file below the specifications folder.

        Args:
            path (Path): The file.

        Returns:
            str: The path with ``/``, relative to the folder, or the path itself when it is outside.

        Notes:
            - Runs for every event: ``add`` and ``paths`` log the pages.
        """
        try:
            return path.relative_to(self.folder).as_posix()
        except ValueError:
            pass
        try:
            return path.resolve().relative_to(self.folder.resolve()).as_posix()
        except ValueError:
            return path.as_posix()

    def _owner_free(self) -> List[str]:
        """List the prefixes of the kinds that have no owner.

        Returns:
            List[str]: The prefixes.
        """
        return [kind.prefix for kind in self.kinds if kind.owner is SpecOwnerKind.NONE]

    ############################
    # Publicly Exposed Methods #
    ############################

    def paths(self) -> List[Path]:
        """List the pages of the folder.

        Returns:
            List[Path]: Every ``.md`` file below the folder sorted by relative path, but those below ``_templates``,
                those named ``ids.md`` and those below a folder whose name starts with a dot.
        """
        found: List[Path] = []
        for current, folders, names in os.walk(self.folder):
            folders[:] = [
                name
                for name in folders
                if not name.startswith(self.HIDDEN) and name != PageTemplateSource.TEMPLATES_FOLDER
            ]
            found.extend(
                Path(current) / name
                for name in names
                if name.endswith(self.SUFFIX) and name != RetiredIdRecord.FILE_NAME
            )
        found.sort(key=self._relative)
        self.logger.debug("Found %d pages below %s.", len(found), self.folder)
        return found

    def add(self, path: Path) -> SpecDocument:
        """Read one page and add it, once.

        Args:
            path (Path): The file of the page.

        Returns:
            SpecDocument: The parsed page, the one already added when the path is known.

        Raises:
            SESpecPageUnreadable: If the file cannot be read as UTF-8 text.
        """
        resolved = path.resolve()
        known = self.by_path.get(resolved)
        if known is not None:
            return known
        try:
            text = path.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The page %s cannot be read: %s", path, type(error).__name__)
            raise SESpecPageUnreadable(
                f"{path} cannot be read as UTF-8 text.",
                "Restore the file as UTF-8 text.",
            ) from error
        document = SpecDocument(path, self._relative(path), text)
        self.documents.append(document)
        self.by_path[resolved] = document
        spec_id = self.id_of(document)
        if spec_id is not None:
            self.by_id.setdefault(spec_id, []).append(document)
        self.logger.debug("Added the page %s with %d lines.", document.relative, len(document.lines))
        return document

    def pages(self) -> List[SpecDocument]:
        """List the documents that are no README.

        Returns:
            List[SpecDocument]: The pages.
        """
        return [document for document in self.documents if not document.is_readme]

    def readmes(self) -> List[SpecDocument]:
        """List the README documents.

        Returns:
            List[SpecDocument]: The READMEs.
        """
        return [document for document in self.documents if document.is_readme]

    def id_of(self, document: SpecDocument) -> Optional[str]:
        """Read the ID that starts the name of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            Optional[str]: The ID in upper case, such as ``UC-F4-03`` or ``D29``. The form with an owner is read for
                any prefix, the form without one only for the prefix of a kind with no owner. ``None`` otherwise, and
                for a README.

        Notes:
            - Runs for every event: the checks log the IDs they find wrong.
        """
        if document.is_readme:
            return None
        name = document.path.name
        owned = re.match(self.OWNED_ID, name)
        if owned:
            return owned.group(1).upper()
        free = re.match(self.OWNERLESS_ID, name)
        if free and free.group(1).upper() in self._owner_free():
            return f"{free.group(1)}{free.group(2)}".upper()
        return None

    def kind_of(self, document: SpecDocument) -> Optional[SpecKind]:
        """Find the kind of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            Optional[SpecKind]: The kind whose prefix starts the ID of the page, ``None`` when there is no ID or no
                such kind.

        Notes:
            - Runs for every event: the checks log the kinds they find wrong.
        """
        spec_id = self.id_of(document)
        prefix = re.match(self.PREFIX, spec_id) if spec_id else None
        if prefix is None:
            return None
        for kind in self.kinds:
            if kind.prefix == prefix.group(0):
                return kind
        return None

    def holders(self, spec_id: str) -> List[SpecDocument]:
        """List the pages that carry an ID.

        Args:
            spec_id (str): The ID in upper case.

        Returns:
            List[SpecDocument]: The pages whose ID is that text, in the order they were added.
        """
        return list(self.by_id.get(spec_id, []))

    def citation_pattern(self) -> str:
        """Build the pattern of an ID in a text.

        Returns:
            str: The regular expression of the IDs of every kind, in upper case only. No letter, digit, ``_`` or
                ``-`` touches an ID, and no dot and digit follow it.

        Notes:
            - Built once, then kept.
        """
        if self.citation is not None:
            return self.citation
        forms: List[str] = []
        for kind in sorted(self.kinds, key=lambda each: len(each.prefix), reverse=True):
            number = rf"\d{{{kind.digits},}}"
            if kind.owner is SpecOwnerKind.NONE:
                forms.append(f"{kind.prefix}{number}")
            else:
                forms.append(f"{kind.prefix}-{self.OWNER_LETTERS[kind.owner]}\\d+-{number}")
        self.citation = f"{self.BEFORE}(?:{'|'.join(forms)}){self.AFTER}"
        self.logger.debug("Built the citation pattern of %d kinds.", len(forms))
        return self.citation

    def document(self, path: Path) -> Optional[SpecDocument]:
        """Find the document of a path.

        Args:
            path (Path): The path, compared once resolved.

        Returns:
            Optional[SpecDocument]: The document, or ``None`` when the path was not added.

        Notes:
            - Runs for every event: the link check logs the targets it cannot find.
        """
        return self.by_path.get(path.resolve())
