from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition


class ReleaseNote:
    """Write the texts a release definition and its artefacts add to the documents (UC-F6-11, BR-F6-11).

    Attributes:
        NO_ARTEFACT (ClassVar[str]): The sentence of a release with no artefact.
        ATTACHED_ONLY (ClassVar[str]): The target of an artefact published nowhere.
        TABLE_HEADER (ClassVar[str]): The header and separator rows of the artefact table.
        TEMPLATE_OWNER (ClassVar[Tuple[str, ...]]): The folders of the templates below the templates folder.
        LIST_TEMPLATE (ClassVar[str]): The template of the artefact list.
        logger (Logger): The logger of the note.
    """

    NO_ARTEFACT: ClassVar[str] = "No artefact was built."
    ATTACHED_ONLY: ClassVar[str] = "attached to the host's release"
    TABLE_HEADER: ClassVar[str] = "| Name | Kind | File | SHA-256 | Published to |\n| --- | --- | --- | --- | --- |"
    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("board", "release")
    LIST_TEMPLATE: ClassVar[str] = "artefacts.md"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the note.

        Args:
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _sorted(self, records: Sequence[ReleaseArtefactRecord]) -> List[ReleaseArtefactRecord]:
        """Sort the artefacts by their file.

        Args:
            records (Sequence[ReleaseArtefactRecord]): The artefacts.

        Returns:
            List[ReleaseArtefactRecord]: The artefacts, sorted by file.
        """
        return sorted(records, key=lambda record: record.file)

    ############################
    # Publicly Exposed Methods #
    ############################

    def heading(self, definition: Optional[ReleaseDefinition]) -> str:
        """Name a release and the step that reaches it.

        Args:
            definition (Optional[ReleaseDefinition]): The definition of the release, if any.

        Returns:
            str: The sentence, empty without a definition.
        """
        if definition is None:
            return ""
        self.logger.debug("Writing the heading of the release %s.", definition.version)
        return f"{definition.name}, reached when {', '.join(definition.step)} is done."

    def tickets(self, tickets: Sequence[BoardRecord]) -> str:
        """List the tickets of a release, one per line, in the order given.

        Args:
            tickets (Sequence[BoardRecord]): The tickets.

        Returns:
            str: The lines, ``No ticket.`` when there is none.
        """
        lines = [f"- {ticket.roadmap_id} {ticket.title}" for ticket in tickets]
        self.logger.debug("Listed %d tickets.", len(lines))
        return "\n".join(lines) if lines else "No ticket."

    def artefacts(self, records: Sequence[ReleaseArtefactRecord]) -> str:
        """List the artefacts of a release with their checksum and address, one per line.

        Args:
            records (Sequence[ReleaseArtefactRecord]): The artefacts.

        Returns:
            str: The lines, sorted by file, ``NO_ARTEFACT`` when there is none.
        """
        lines = [
            f"- {record.name} ({record.kind.value}): {record.file}, SHA-256 {record.sha256}, "
            f"{record.address or record.publish_to or self.ATTACHED_ONLY}"
            for record in self._sorted(records)
        ]
        self.logger.debug("Listed %d artefacts.", len(lines))
        return "\n".join(lines) if lines else self.NO_ARTEFACT

    def artefact_list(self, version: str, records: Sequence[ReleaseArtefactRecord]) -> str:
        """Build the text of the artefact list of a release.

        Args:
            version (str): The version, with no leading ``v``.
            records (Sequence[ReleaseArtefactRecord]): The artefacts.

        Returns:
            str: The title, then the table sorted by file or ``NO_ARTEFACT``, ending with one line feed.
        """
        rows = [
            f"| {record.name} | {record.kind.value} | {record.file} | {record.sha256} "
            f"| {record.publish_to or self.ATTACHED_ONLY} |"
            for record in self._sorted(records)
        ]
        body = "\n".join([self.TABLE_HEADER, *rows]) if rows else self.NO_ARTEFACT
        path = AppConfigFile().templates(*self.TEMPLATE_OWNER) / self.LIST_TEMPLATE
        self.logger.debug("Building the artefact list of %d rows.", len(rows))
        return TemplateRenderer().fill(path, {"version": version, "artefacts": body})
