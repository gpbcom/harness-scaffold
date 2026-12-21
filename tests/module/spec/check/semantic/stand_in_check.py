from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.tree.tree import SpecTree


class StandInCheck(SemanticCheck):
    """A semantic check that gives the findings it was given, or raises the error it was given."""

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.WORDING

    def __init__(
        self,
        findings: Sequence[ClarificationFinding] = (),
        error: Optional[Exception] = None,
        notices: Sequence[str] = (),
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(logger)
        self.given = list(findings)
        self.error = error
        self.given_notices = list(notices)

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def a_finding(page: str, line: int, text: str) -> ClarificationFinding:
        """Build a finding with two options, the recommended one first."""
        return ClarificationFinding(
            check=ClarificationCheck.WORDING,
            page=page,
            line=line,
            finding=text,
            options=[ClarificationOption(label="Within 5 seconds"), ClarificationOption(label="Keep it")],
        )

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        self.notices = list(self.given_notices)
        if self.error is not None:
            raise self.error
        return list(self.given)
