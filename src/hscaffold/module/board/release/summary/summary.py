from __future__ import annotations

# Standard library imports
import shlex
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition


class ReleaseSummary:
    """The lines that say what a release will do, before it is confirmed or in a dry run.

    Attributes:
        VERSION_LINE (ClassVar[str]): The line of the version, its name and the step that reaches it.
        TICKET_LINE (ClassVar[str]): The line of one ticket of the step.
        PULL_LINE (ClassVar[str]): The line of one pull request since the last tag.
        ARTEFACT_LINE (ClassVar[str]): The line of one artefact and where it is published.
        ATTACHED_ONLY (ClassVar[str]): The target of an artefact that is published nowhere else.
        VERSION_STEPS (ClassVar[str]): The heading of the steps of no artefact.
        COMMAND_LINE (ClassVar[str]): The line of one command of a dry run.
        NO_ARTEFACT (ClassVar[str]): The line of a release that builds no artefact.
        ARTEFACT_PREFIXES (ClassVar[Tuple[str, ...]]): The prefixes of the names of the steps of one artefact.
        logger (Logger): The logger.
    """

    VERSION_LINE: ClassVar[str] = "Release {version}: {name}, reached when {step} is done."
    TICKET_LINE: ClassVar[str] = "  {id} {title}"
    PULL_LINE: ClassVar[str] = "  #{number} {title}"
    ARTEFACT_LINE: ClassVar[str] = "  {name} ({kind}): {target}"
    ATTACHED_ONLY: ClassVar[str] = "attached to the host's release"
    VERSION_STEPS: ClassVar[str] = "  version"
    COMMAND_LINE: ClassVar[str] = "    {step}: {command}"
    NO_ARTEFACT: ClassVar[str] = "No artefact is built."
    ARTEFACT_PREFIXES: ClassVar[Tuple[str, ...]] = ("build-", "publish-")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the summary of a release.

        Args:
            logger (Optional[Logger]): The logger, this module's by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _command(self, step: CiStep) -> str:
        """Write the line of one command.

        Args:
            step (CiStep): The step that runs the command.

        Returns:
            str: The line, its arguments quoted as a shell reads them.
        """
        return self.COMMAND_LINE.format(step=step.name, command=shlex.join(step.arguments))

    def _artefacts(self, artefacts: Sequence[ReleaseArtefactConfig], commands: Sequence[CiStep]) -> List[str]:
        """Write the lines of the artefacts, each followed by its own commands.

        Args:
            artefacts (Sequence[ReleaseArtefactConfig]): The artefacts of the release.
            commands (Sequence[CiStep]): The steps of a dry run, empty otherwise.

        Returns:
            List[str]: The lines, or the single line that says no artefact is built.
        """
        if not artefacts:
            self.logger.debug("The release builds no artefact.")
            return [self.NO_ARTEFACT]
        lines: List[str] = []
        for artefact in artefacts:
            target = artefact.publish_to or self.ATTACHED_ONLY
            lines.append(self.ARTEFACT_LINE.format(name=artefact.name, kind=artefact.kind.value, target=target))
            names = [f"{prefix}{artefact.name}" for prefix in self.ARTEFACT_PREFIXES]
            lines.extend(self._command(step) for step in commands if step.name in names)
        self.logger.debug("Listed %d artefacts.", len(artefacts))
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(
        self,
        version: str,
        definition: Optional[ReleaseDefinition],
        tickets: Sequence[BoardRecord],
        changes: Sequence[ReleaseChange],
        artefacts: Sequence[ReleaseArtefactConfig],
        commands: Sequence[CiStep] = (),
    ) -> List[str]:
        """Write the summary of what will be released.

        Args:
            version (str): The version to release.
            definition (Optional[ReleaseDefinition]): The release of the releases page, ``None`` when it has none.
            tickets (Sequence[BoardRecord]): The tickets of the step.
            changes (Sequence[ReleaseChange]): The changes since the last tag, only those with a number listed.
            artefacts (Sequence[ReleaseArtefactConfig]): The artefacts to build and publish.
            commands (Sequence[CiStep]): The steps of a dry run, empty otherwise.

        Returns:
            List[str]: The lines to print, in order.
        """
        lines: List[str] = []
        if definition is not None:
            step = ", ".join(definition.step)
            lines.append(self.VERSION_LINE.format(version=version, name=definition.name, step=step))
        lines.extend(self.TICKET_LINE.format(id=ticket.roadmap_id, title=ticket.title) for ticket in tickets)
        lines.extend(
            self.PULL_LINE.format(number=change.number, title=change.title)
            for change in changes
            if change.number is not None
        )
        lines.extend(self._artefacts(artefacts, commands))
        if commands:
            lines.append(self.VERSION_STEPS)
            lines.extend(self._command(step) for step in commands if not step.name.startswith(self.ARTEFACT_PREFIXES))
        self.logger.info("Summarised release %s in %d lines.", version, len(lines))
        return lines
