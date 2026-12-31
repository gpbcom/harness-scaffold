from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.git.protection import ProtectionReader
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering


class ProtectionRuleReader:
    """The reader that turns the branch protection of a Git host into extracted rules.

    Attributes:
        GENERIC_TOKEN (ClassVar[str]): The token to give when no Git host adapter is known.
        PLAIN_REASON (ClassVar[str]): Why branch protection is not read without a Git host.
        numbering (RuleNumbering): The counter of rule ids.
        reader (Optional[ProtectionReader]): The protection reader of the Git host, if any.
        adapter (Optional[GitHostAdapter]): The Git host adapter, if any.
        logger (Logger): The logger of the reader.

    Notes:
        - **The token is never logged.**
        - Nothing is guessed: a branch with no setting gives no rule.
        - The force-push rule needs a required check or approval, as a forbidden force push alone is the default.
        - A Git host error never escapes, as the reader turns it into a degradation.
    """

    GENERIC_TOKEN: ClassVar[str] = "a token of a Git host adapter with read rights on the repository settings"
    PLAIN_REASON: ClassVar[str] = (
        f"Branch protection cannot be read without a Git host. Nothing is guessed. Give {GENERIC_TOKEN}."
    )

    def __init__(
        self,
        numbering: RuleNumbering,
        reader: Optional[ProtectionReader] = None,
        adapter: Optional[GitHostAdapter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            numbering (RuleNumbering): The counter of rule ids.
            reader (Optional[ProtectionReader]): The protection reader of the Git host.
            adapter (Optional[GitHostAdapter]): The Git host adapter.
            logger (Optional[Logger]): The logger of the reader.
        """
        self.numbering = numbering
        self.reader = reader
        self.adapter = adapter
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _gap(self, subject: str, reason: str) -> ScanGap:
        """Build the gap of one branch.

        Args:
            subject (str): The resource that is not read.
            reason (str): Why it is not read.

        Returns:
            ScanGap: The gap.
        """
        return ScanGap(kind=GapKind.NOT_READ, part=ScanPart.GIT_HOST, subject=subject, reason=reason)

    def _rule(self, reader: ProtectionReader, branch: str, setting: str, statement: str) -> ExtractedRule:
        """Build one branch protection rule.

        Args:
            reader (ProtectionReader): The protection reader of the Git host.
            branch (str): The protected branch.
            setting (str): The protection setting the rule comes from.
            statement (str): The statement of the rule.

        Returns:
            ExtractedRule: The rule.
        """
        self.logger.debug("Building the rule of the setting %s of %s.", setting, branch)
        source = RuleSource(
            kind=RuleSourceKind.BRANCH_PROTECTION,
            path=reader.resource(branch),
            setting=setting,
            read_by=reader.HOST_ID,
        )
        return ExtractedRule(
            id=self.numbering.take(),
            statement=statement,
            origin=ExtractedRuleOrigin.BRANCH_PROTECTION,
            sources=[source],
            enforcers=[f"{reader.HOST_ID} branch protection of {branch}: {setting}"],
            enforced=True,
        )

    def _rules(self, reader: ProtectionReader, branch: str, protection: BranchProtection) -> List[ExtractedRule]:
        """Build the rules of one protected branch.

        Args:
            reader (ProtectionReader): The protection reader of the Git host.
            branch (str): The protected branch.
            protection (BranchProtection): What the host enforces on it.

        Returns:
            List[ExtractedRule]: One rule per setting, none when no setting is present.
        """
        self.logger.debug("Reading the settings of the protection of %s.", branch)
        pairs: List[Tuple[str, str]] = [
            ("required-checks", f"The check `{check}` passes before a merge into `{branch}`.")
            for check in protection.required_checks
        ]
        if protection.required_approvals > 0:
            count = protection.required_approvals
            noun = "1 approval" if count == 1 else f"{count} approvals"
            pairs.append(("required-approvals", f"A merge into `{branch}` needs {noun}."))
        guarded = bool(pairs)
        if protection.signed_commits:
            pairs.append(("signed-commits", f"Commits on `{branch}` are signed."))
        if guarded and not protection.force_push_allowed:
            pairs.append(("force-push", f"Force pushes to `{branch}` are refused."))
        return [self._rule(reader, branch, setting, statement) for setting, statement in pairs]

    ############################
    # Publicly Exposed Methods #
    ############################

    async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]]:
        """Read the protection of each branch, in order.

        Args:
            branches (Sequence[str]): The branches to read.

        Returns:
            Tuple[List[ExtractedRule], List[ScanGap]]: The rules, and one gap per branch that cannot be read.
        """
        rules: List[ExtractedRule] = []
        gaps: List[ScanGap] = []
        for branch in branches:
            if self.reader is None or self.adapter is None:
                self.logger.warning("Branch protection of %s is not read: no Git host.", branch)
                gaps.append(self._gap(f"branch-protection/{branch}", self.PLAIN_REASON))
                continue
            answer = await self.reader.read_protection(self.adapter, branch)
            if isinstance(answer, Degradation):
                subject = self.reader.resource(branch)
                self.logger.warning("Branch protection of %s is not read: %s", subject, answer.reason)
                gaps.append(self._gap(subject, f"{answer.reason} Give {self.reader.TOKEN_HINT}."))
                continue
            found = self._rules(self.reader, branch, answer)
            self.logger.info("Read %d rule(s) of the protection of %s.", len(found), branch)
            rules.extend(found)
        return rules, gaps
