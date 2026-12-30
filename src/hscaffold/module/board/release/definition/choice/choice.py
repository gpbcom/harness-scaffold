from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseDefinitionState
from hscaffold.model.module.board.release.definition.status.status import ReleaseStatus
from hscaffold.module.board.release.exception import SEReleaseNotReached, SEReleaseOutOfOrder


class ReleaseChoice:
    """Choose the release of the roadmap that a release run makes (UC-F6-11, BR-F6-10).

    Attributes:
        WAITING (ClassVar[Tuple[ReleaseDefinitionState, ...]]): The states of a release that is reached and not made.
        NOT_REACHED (ClassVar[str]): The sentence for a release whose step is not reached.
        FINISH (ClassVar[str]): The action for a release whose step is not reached.
        OUT_OF_ORDER (ClassVar[str]): The sentence for a release asked for before an earlier one.
        FIRST (ClassVar[str]): The action for a release asked for before an earlier one.
        logger (Logger): The logger of the choice.
    """

    WAITING: ClassVar[Tuple[ReleaseDefinitionState, ...]] = (
        ReleaseDefinitionState.FAILED,
        ReleaseDefinitionState.REACHED,
    )
    NOT_REACHED: ClassVar[str] = "Release {version} is not reached, the tickets left are {tickets}."
    FINISH: ClassVar[str] = "Finish these tickets, then run the release again."
    OUT_OF_ORDER: ClassVar[str] = "Release {version} waits for release {earlier}, which is reached and not released."
    FIRST: ClassVar[str] = "Make release {earlier} first."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the choice of a release.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _proposed(self, statuses: Sequence[ReleaseStatus]) -> Optional[ReleaseStatus]:
        """Find the release to propose when no version is asked for.

        Args:
            statuses (Sequence[ReleaseStatus]): The releases, in the order of the page.

        Returns:
            Optional[ReleaseStatus]: The first reached release, ``None`` when none is.
        """
        found = next((status for status in statuses if status.state is ReleaseDefinitionState.REACHED), None)
        self.logger.info("Proposed the release %s.", found.definition.version if found else None)
        return found

    def _check_reached(self, status: ReleaseStatus) -> None:
        """Refuse a release whose step is not reached.

        Args:
            status (ReleaseStatus): The release asked for.

        Raises:
            SEReleaseNotReached: If the release is pending.
        """
        if status.state is ReleaseDefinitionState.PENDING:
            version = status.definition.version
            self.logger.error("Release %s is refused: it is not reached.", version)
            raise SEReleaseNotReached(
                self.NOT_REACHED.format(version=version, tickets=", ".join(status.left)), self.FINISH
            )
        self.logger.debug("Release %s is not pending.", status.definition.version)

    def _check_order(self, statuses: Sequence[ReleaseStatus], status: ReleaseStatus) -> None:
        """Refuse a release asked for while an earlier one of the page waits to be made.

        Args:
            statuses (Sequence[ReleaseStatus]): The releases, in the order of the page.
            status (ReleaseStatus): The release asked for.

        Raises:
            SEReleaseOutOfOrder: If the release and an earlier one are both reached or failed.
        """
        version = status.definition.version
        if status.state not in self.WAITING:
            self.logger.debug("Release %s has no order to keep.", version)
            return
        for other in statuses:
            if other.definition.version == version:
                break
            if other.state in self.WAITING:
                earlier = other.definition.version
                self.logger.error("Release %s is refused: release %s comes first.", version, earlier)
                raise SEReleaseOutOfOrder(
                    self.OUT_OF_ORDER.format(version=version, earlier=earlier), self.FIRST.format(earlier=earlier)
                )
        self.logger.debug("No release waits before release %s.", version)

    ############################
    # Publicly Exposed Methods #
    ############################

    def choose(self, statuses: Sequence[ReleaseStatus], wanted: Optional[str]) -> Optional[ReleaseStatus]:
        """Choose the release to make.

        Args:
            statuses (Sequence[ReleaseStatus]): The releases, in the order of the page.
            wanted (Optional[str]): The version asked for, ``None`` when none is.

        Returns:
            Optional[ReleaseStatus]: The release, ``None`` when nothing is reached or no definition has the version.

        Raises:
            SEReleaseNotReached: If the release asked for is pending.
            SEReleaseOutOfOrder: If an earlier release of the page is to be made first.
        """
        if wanted is None:
            return self._proposed(statuses)
        status = next((status for status in statuses if status.definition.version == wanted), None)
        if status is None:
            self.logger.info("No definition has the version %s.", wanted)
            return None
        self._check_reached(status)
        self._check_order(statuses, status)
        self.logger.info("Chose the release %s.", wanted)
        return status

    def artefact_names(self, definition: Optional[ReleaseDefinition]) -> Optional[List[str]]:
        """Name the artefacts a release builds.

        Args:
            definition (Optional[ReleaseDefinition]): The release, ``None`` for a release by hand.

        Returns:
            Optional[List[str]]: ``None`` for every artefact declared, else the names, empty for none.
        """
        if definition is None or definition.artefacts in ([], [ReleaseDefinition.ALL]):
            self.logger.debug("The release builds every artefact.")
            return None
        names = [] if definition.artefacts == [ReleaseDefinition.NONE] else list(definition.artefacts)
        self.logger.debug("The release builds %d named artefacts.", len(names))
        return names
