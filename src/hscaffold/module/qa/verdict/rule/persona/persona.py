from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind, PersonaVerdict, Severity
from hscaffold.model.module.qa.judge.enums import MissionOutcome, TriageStatus
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.module.qa.verdict.exception import SEVerdictInputMissing


class PersonaVerdictRule:
    """The persona verdict rules of E-F8-03 (UC-F8-04, BR-F8-02).

    Attributes:
        logger (Logger): The logger of the rule.

    Notes:
        - Pure and deterministic: the same inputs give the same verdict.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the rule.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _has_bug(
        self, persona: QaPersona, delivered: List[str], outcomes: Sequence[TriageOutcome], severity: Severity
    ) -> bool:
        """Tell whether a bug of a severity sits on the delivered items of a persona.

        Args:
            persona (QaPersona): The persona.
            delivered (List[str]): The delivered items of the persona.
            outcomes (Sequence[TriageOutcome]): The triage outcomes.
            severity (Severity): The severity looked for.

        Returns:
            bool: ``True`` when a classified bug of that severity cites a delivered item.
        """
        for outcome in outcomes:
            if outcome.status is not TriageStatus.CLASSIFIED or outcome.kind is not FindingKind.BUG:
                continue
            if outcome.severity is not severity or outcome.persona not in (persona.id, "*"):
                continue
            if any(ref in delivered for ref in outcome.spec_refs):
                self.logger.debug("Persona %s has a %s bug on a delivered item.", persona.id, severity.value)
                return True
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]:
        """List the items of a persona that the release delivers.

        Args:
            persona (QaPersona): The persona.
            manifest (ReleaseManifest): The release manifest.

        Returns:
            List[str]: The persona's spec refs that the manifest delivers, sorted.
        """
        return sorted({ref for ref in persona.spec_refs if ref in manifest.delivers})

    def verdict(
        self,
        persona: QaPersona,
        manifest: ReleaseManifest,
        mission: Optional[MissionOutcome],
        workaround: bool,
        outcomes: Sequence[TriageOutcome],
    ) -> PersonaVerdict:
        """Decide the verdict of a persona.

        Args:
            persona (QaPersona): The persona.
            manifest (ReleaseManifest): The release manifest.
            mission (Optional[MissionOutcome]): The outcome of the persona's mission, if known.
            workaround (bool): Whether the mission needed a workaround.
            outcomes (Sequence[TriageOutcome]): The triage outcomes.

        Returns:
            PersonaVerdict: The verdict.

        Raises:
            SEVerdictInputMissing: If the persona has delivered items and no mission outcome.
        """
        delivered = self.delivered(persona, manifest)
        if not delivered:
            self.logger.debug("Persona %s has no delivered item: not applicable.", persona.id)
            return PersonaVerdict.NOT_APPLICABLE
        if mission is None:
            self.logger.error("Persona %s has no mission outcome.", persona.id)
            raise SEVerdictInputMissing(
                f"Missing mission outcome of persona {persona.id!r}.",  # noqa: E501
                "Run the mission of the persona again.",
            )
        s1 = self._has_bug(persona, delivered, outcomes, Severity.S1)
        match mission:
            case MissionOutcome.FAILED | MissionOutcome.BLOCKED:
                result = PersonaVerdict.NOT_USABLE
            case MissionOutcome.SUCCEEDED | MissionOutcome.PARTLY:
                if s1:
                    result = PersonaVerdict.NOT_USABLE
                elif (
                    mission is MissionOutcome.SUCCEEDED
                    and not workaround
                    and not self._has_bug(persona, delivered, outcomes, Severity.S2)
                ):
                    result = PersonaVerdict.USABLE
                else:
                    result = PersonaVerdict.USABLE_WITH_WORKAROUNDS
        self.logger.debug("Persona %s is %s.", persona.id, result.value)
        return result
