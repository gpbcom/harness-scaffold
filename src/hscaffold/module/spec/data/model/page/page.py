from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.model.module.spec.data.model.section.section import PageSection
from hscaffold.model.module.spec.page.exception import SEInvalidSpecPageRequestException
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.spec.data.model.exception import SEDataModelPageRefused
from hscaffold.module.spec.exception import SESpecError
from hscaffold.module.spec.page.creation import SpecPageCreation


class DataModelPages:
    """The entity pages of the approved entities, created through the page creation of the specifications.

    Attributes:
        KIND (ClassVar[str]): The kind code of the entity pages, ``E-F<n>-NN``.
        FIELDS_HEADING (ClassVar[str]): The heading of the table of fields.
        RELATIONS_HEADING (ClassVar[str]): The heading of the relations.
        LIFECYCLE_HEADING (ClassVar[str]): The heading of the states and invariants.
        roots (ScopeRoots): The root folder of each scope, the project one is used.
        creation (SpecPageCreation): What creates the pages.
        logger (Logger): The logger of the class.

    Notes:
        - The pages carry a typed table of fields, since the data model is enforced (BR-F4-12).
        - **The text of a page is never logged**, only paths and counts.
    """

    KIND: ClassVar[str] = "E"
    FIELDS_HEADING: ClassVar[str] = "Fields"
    RELATIONS_HEADING: ClassVar[str] = "Relations"
    LIFECYCLE_HEADING: ClassVar[str] = "Lifecycle"

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        creation: Optional[SpecPageCreation] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the writer.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, the default one when ``None``.
            creation (Optional[SpecPageCreation]): What creates the pages, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.roots = roots
        self.creation = creation if creation else SpecPageCreation(roots, folder)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _cell(self, text: str) -> str:
        """Fit a text into one cell of a table.

        Args:
            text (str): The text.

        Returns:
            str: The text on one line, with each ``|`` escaped.
        """
        return " ".join(text.split()).replace("|", "\\|")

    def _bullet(self, text: str) -> str:
        """Fit a text into one bullet.

        Args:
            text (str): The text.

        Returns:
            str: The bullet, on one line.
        """
        return f"- {' '.join(text.split())}"

    def _fields(self, entity: DataEntity) -> List[str]:
        """Write the table of the fields of an entity.

        Args:
            entity (DataEntity): The entity.

        Returns:
            List[str]: The lines of the table, or ``None.`` when there is no field.
        """
        if not entity.fields:
            self.logger.debug("The entity has no field.")
            return ["None."]
        rows = [
            f"| {self._cell(item.name)} | {self._cell(item.type)} | {'yes' if item.required else 'no'} "
            f"| {self._cell(item.rule or 'None')} |"
            for item in entity.fields
        ]
        self.logger.debug("Wrote %d rows of fields.", len(rows))
        return ["| Field | Type | Required | Rule |", "| --- | --- | --- | --- |", *rows]

    def _filled(self, text: str, sections: Sequence[PageSection]) -> str:
        """Replace the placeholder of each section of a page that has lines to show.

        Args:
            text (str): The text of the page.
            sections (Sequence[PageSection]): The sections, each a heading and its body lines.

        Returns:
            str: The new text.

        Notes:
            - A section ends at the next heading of the same level or at the rule of the footer.
        """
        result: List[str] = []
        replacing = False
        for line in text.split("\n"):
            if replacing and not (line.startswith("## ") or line == "---"):
                continue
            replacing = False
            result.append(line)
            if line.startswith("## "):
                body = next((item.lines for item in sections if line.endswith(f" {item.heading}")), None)
                if body is not None:
                    result.extend(["", *body, ""])
                    replacing = True
        self.logger.debug("Filled the sections of a page.")
        return "\n".join(result)

    def _created(self, entities: Sequence[DataEntity], owner: str) -> List[str]:
        """Create one page per entity from its template.

        Args:
            entities (Sequence[DataEntity]): The entities.
            owner (str): The owner of the pages.

        Returns:
            List[str]: The paths of the pages relative to the project root, in entity order.

        Raises:
            SEDataModelPageRefused: When a request or the creation of a page is refused.
        """
        try:
            requests = [SpecPageRequest(kind=self.KIND, owner=owner, title=entity.name) for entity in entities]
            created = self.creation.create_all(requests)
        except (SESpecError, SEInvalidSpecPageRequestException) as error:
            self.logger.error("The entity pages are refused: %s.", type(error).__name__)
            raise SEDataModelPageRefused(
                f"The entity pages were refused: {type(error).__name__}.",
                "Check the owner folder and the names of the entities, then run again.",
            ) from error
        self.logger.debug("Created %d pages.", len(created))
        return [path for _, path in created]

    ############################
    # Publicly Exposed Methods #
    ############################

    def sections(self, entity: DataEntity) -> List[PageSection]:
        """Write the body of the sections an entity fills.

        Args:
            entity (DataEntity): The entity.

        Returns:
            List[PageSection]: The fields, relations and lifecycle sections, ``None.`` for one with nothing to show.
        """
        relations = [
            self._bullet(f"{item.target}: {item.description}" if item.description else item.target)
            for item in entity.relations
        ]
        states = [f"States: {', '.join(' '.join(state.split()) for state in entity.states)}."] if entity.states else []
        invariants = [self._bullet(invariant) for invariant in entity.invariants]
        lifecycle = [*states, "", *invariants] if states and invariants else [*states, *invariants]
        self.logger.debug("Built the sections of an entity.")
        return [
            PageSection(heading=self.FIELDS_HEADING, lines=self._fields(entity)),
            PageSection(heading=self.RELATIONS_HEADING, lines=relations or ["None."]),
            PageSection(heading=self.LIFECYCLE_HEADING, lines=lifecycle or ["None."]),
        ]

    def write(self, entities: Sequence[DataEntity], owner: str) -> List[str]:
        """Create the page of each entity and fill its sections.

        Args:
            entities (Sequence[DataEntity]): The approved entities.
            owner (str): The owner of the pages, such as ``F4``.

        Returns:
            List[str]: The paths of the pages relative to the project root, in entity order.

        Raises:
            SEDataModelPageRefused: When the creation of the pages is refused.
            SETextFileUnwritable: When a page cannot be written.
        """
        if not entities:
            self.logger.info("No entity, so no page is written.")
            return []
        paths = self._created(entities, owner)
        file = TextFile()
        texts = {
            self.roots.project / path: self._filled(file.read(self.roots.project / path), self.sections(entity))
            for entity, path in zip(entities, paths, strict=True)
        }
        file.replace_all(texts)
        self.logger.info("Wrote %d entity pages.", len(paths))
        return paths
