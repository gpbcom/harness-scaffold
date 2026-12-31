from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Mapping, Optional, Tuple

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.module.board.claim.file.file import ClaimFile


class PersonalVariantEligibility:
    """Say whether the personal variant of the person at the machine may apply to a ticket.

    Attributes:
        CI_VARIABLE (ClassVar[str]): The environment variable that marks a run in CI.
        SCHEDULED_VARIABLE (ClassVar[str]): The environment variable that marks a scheduled run.
        OFF_VALUES (ClassVar[Tuple[str, ...]]): The values of those variables that mean the run is not of that kind.
        settings (PersonalSettingsFile): The personal settings of the person at the machine.
        claims (ClaimFile): The claims file of the project.
        environment (Mapping[str, str]): The environment variables.
        logger (Logger): The logger of the eligibility.

    Notes:
        - A variant applies only to a ticket claimed from the verified account of the person at the machine.
        - **When in doubt, no variant applies.**
        - **Only the ticket ID is logged**, never a path of the home folder or a person's account.
    """

    CI_VARIABLE: ClassVar[str] = "CI"
    SCHEDULED_VARIABLE: ClassVar[str] = "HSCAFFOLD_SCHEDULED"
    OFF_VALUES: ClassVar[Tuple[str, ...]] = ("", "0", "false", "no")

    def __init__(
        self,
        root: Path,
        settings: Optional[PersonalSettingsFile] = None,
        claims: Optional[ClaimFile] = None,
        environment: Optional[Mapping[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the eligibility of the variants of a project.

        Args:
            root (Path): The root of the project.
            settings (Optional[PersonalSettingsFile]): The personal settings, ``PersonalSettingsFile()`` by default.
            claims (Optional[ClaimFile]): The claims file, ``ClaimFile(root)`` by default.
            environment (Optional[Mapping[str, str]]): The environment variables, ``os.environ`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.settings = settings if settings is not None else PersonalSettingsFile()
        self.claims = claims if claims is not None else ClaimFile(root)
        self.environment = environment if environment is not None else os.environ
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_set(self, variable: str) -> bool:
        """Say whether an environment variable is set to a value that is not an off value.

        Args:
            variable (str): The name of the variable.

        Returns:
            bool: ``True`` when the variable is on.
        """
        return self.environment.get(variable, "").strip().casefold() not in self.OFF_VALUES

    def _refusal(self, ticket_id: str) -> Optional[str]:
        """Run the checks in order and return the first that refuses the variant.

        Args:
            ticket_id (str): The roadmap id of the ticket.

        Returns:
            Optional[str]: Why the variant does not apply, or ``None`` when every check passes.

        Raises:
            SEClaimFileInvalid: If the claims file cannot be read or does not validate.
            SEPersonalSettingsUnreadable: If the personal settings cannot be read.
            SEPersonalSettingsInvalid: If the personal settings are refused.
        """
        self.logger.debug("Checking that %s is not worked in CI or a scheduled run.", ticket_id)
        if self._is_set(self.CI_VARIABLE):
            return "A run in CI gets no personal variant."
        if self._is_set(self.SCHEDULED_VARIABLE):
            return "A scheduled run gets no personal variant."
        self.logger.debug("Checking the claim of %s.", ticket_id)
        record = self.claims.read().of(ticket_id)
        if record is None:
            return "The ticket is not claimed."
        if record.release_reason is not None:
            return "The claim of the ticket was released."
        if record.verified != ClaimVerification.HOST_CREDENTIAL:
            return "The ticket was not claimed from a verified account."
        self.logger.debug("Checking that the claim of %s is held by the person at the machine.", ticket_id)
        me = self.settings.read().team.me
        if me is None:
            return "Nobody is recorded as the person at this machine."
        if record.person != me:
            return "The ticket is claimed by another person."
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def reason(self, ticket_id: str) -> Optional[str]:
        """Say why the personal variant does not apply to a ticket.

        Args:
            ticket_id (str): The roadmap id of the ticket.

        Returns:
            Optional[str]: ``None`` when the variant applies, else one sentence that says why not.

        Notes:
            - A run in CI and a scheduled run are refused before any file is read.
            - A refused claims file raises ``SEClaimFileInvalid``, and refused personal settings raise
              ``SEPersonalSettingsUnreadable`` or ``SEPersonalSettingsInvalid``, the latter two only for a ticket
              with a live verified claim.
        """
        refusal = self._refusal(ticket_id)
        if refusal is None:
            self.logger.info("The personal variant applies to %s.", ticket_id)
        else:
            self.logger.info("No personal variant applies to %s.", ticket_id)
        return refusal

    def applies(self, ticket_id: str) -> bool:
        """Say whether the personal variant applies to a ticket.

        Args:
            ticket_id (str): The roadmap id of the ticket.

        Returns:
            bool: ``True`` when ``reason`` finds nothing against it.
        """
        return self.reason(ticket_id) is None
