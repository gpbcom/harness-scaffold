from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.module.ticket.plan.variant.exception import (
    SEPersonalVariantInsideRepository,
    SEPersonalVariantRefused,
)


class PersonalVariantGuard:
    """Refuse the parts of a personal variant that it may not hold.

    Attributes:
        AGENTS_FOLDER (ClassVar[str]): The folder of the agent briefs, below the overrides folder.
        BRIEF_SUFFIX (ClassVar[str]): The suffix of an agent brief.
        logger (Logger): The logger of the guard.

    Notes:
        - A variant only adds to the method: it never weakens a control of the project.
        - **A message and a log line name a relative path or a rule ID**, never a path of the home folder.
    """

    AGENTS_FOLDER: ClassVar[str] = "agents"
    BRIEF_SUFFIX: ClassVar[str] = ".md"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): The logger, or the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_outside(self, path: Path, root: Path) -> None:
        """Check that a file of a variant is outside the repository.

        Args:
            path (Path): The file or folder of the variant.
            root (Path): The root of the repository.

        Raises:
            SEPersonalVariantInsideRepository: When ``path`` is the root or below it, symbolic links followed.
        """
        resolved = path.resolve()
        repository = root.resolve()
        if resolved.is_relative_to(repository):
            relative = resolved.relative_to(repository).as_posix()
            self.logger.error("Refused a personal variant file inside the repository: %s.", relative)
            raise SEPersonalVariantInsideRepository(
                f"The personal variant file '{relative}' is inside the repository.",
                "Move it out of the repository, so that no commit or shared file holds it.",
            )
        self.logger.debug("A personal variant file is outside the repository.")

    def check_override(self, relative: str) -> AgentKind:
        """Check that an override is an addition to the brief of a known agent kind.

        Args:
            relative (str): The path of the override below the overrides folder, with ``/``.

        Returns:
            AgentKind: The kind of agent whose brief the override adds to.

        Raises:
            SEPersonalVariantRefused: When the path is not ``agents/<kind>.md`` for a known agent kind.
        """
        for kind in AgentKind:
            if relative == f"{self.AGENTS_FOLDER}/{kind.value}{self.BRIEF_SUFFIX}":
                self.logger.debug("Accepted the personal override %s.", relative)
                return kind
        self.logger.error("Refused the personal override %s.", relative)
        raise SEPersonalVariantRefused(
            f"The personal override '{relative}' is not an addition to the brief of a known agent kind.",
            f"Name it '{self.AGENTS_FOLDER}/<kind>{self.BRIEF_SUFFIX}' with a known agent kind, or remove it.",
        )

    def check_rule(self, definition: RuleDefinition, taken: Sequence[str]) -> None:
        """Check that a personal rule only adds a check.

        Args:
            definition (RuleDefinition): The personal rule.
            taken (Sequence[str]): The IDs of the rules of the project and of its rule packs, on or off.

        Raises:
            SEPersonalVariantRefused: When the ID of the rule is in ``taken``.
        """
        if definition.id in taken:
            self.logger.error("Refused the personal rule %s, which takes an existing ID.", definition.id)
            raise SEPersonalVariantRefused(
                f"The personal rule '{definition.id}' takes the ID of a rule of the project or of a rule pack.",
                "Give it an ID of its own, since a personal rule only adds a check.",
            )
        self.logger.debug("Accepted the personal rule %s.", definition.id)
