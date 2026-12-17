from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection


class ProtectedBranchReader:
    """Read GitLab's protected branch, project, approval rules and push rule into a branch protection.

    Attributes:
        NOTE_UNPROTECTED (str): The note for a branch that is not protected.
        NOTE_CHECKS_REQUIRED (str): The note for required checks when a pipeline must succeed.
        NOTE_CHECKS_OPTIONAL (str): The note for required checks when no pipeline is required.
        NOTE_NO_RULES (str): The note when GitLab gave no approval rules.
        NOTE_NO_PUSH_RULE (str): The note when GitLab gave no push rule.
        logger (Logger): The logger of the class.
    """

    NOTE_UNPROTECTED: ClassVar[str] = "branch: {branch} is not protected on GitLab."
    NOTE_CHECKS_REQUIRED: ClassVar[str] = (
        "required_checks: GitLab names no required checks; the whole pipeline must succeed to merge."
    )
    NOTE_CHECKS_OPTIONAL: ClassVar[str] = (
        "required_checks: GitLab names no required checks, and no pipeline is required to merge."
    )
    NOTE_NO_RULES: ClassVar[str] = "required_approvals: GitLab gave no approval rules for this project."
    NOTE_NO_PUSH_RULE: ClassVar[str] = "signed_commits: GitLab gave no push rule for this project."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create one protected branch reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _applies(self, rule: Dict[str, JsonValue], branch: str) -> bool:
        """Tell whether an approval rule applies to a branch.

        Args:
            rule (Dict[str, JsonValue]): The approval rule.
            branch (str): The branch.

        Returns:
            bool: ``True`` when the rule names no branch or names this one.
        """
        branches = rule.get("protected_branches")
        if not isinstance(branches, list) or not branches:
            self.logger.debug("A rule for every branch applies to %s.", branch)
            return True
        return any(isinstance(entry, dict) and entry.get("name") == branch for entry in branches)

    def _approvals(self, branch: str, rules: List[JsonValue]) -> int:
        """Count the approvals required on a branch.

        Args:
            branch (str): The branch.
            rules (List[JsonValue]): The approval rules of the project.

        Returns:
            int: The highest ``approvals_required`` of the rules that apply, ``0`` when none does.
        """
        counts = [0]
        for rule in rules:
            required = rule.get("approvals_required") if isinstance(rule, dict) else None
            if isinstance(rule, dict) and isinstance(required, int) and self._applies(rule, branch):
                counts.append(required)
        self.logger.debug("Branch %s needs %d approvals.", branch, max(counts))
        return max(counts)

    ############################
    # Publicly Exposed Methods #
    ############################

    def to_protection(
        self,
        branch: str,
        protected: Optional[Dict[str, JsonValue]],
        project: Dict[str, JsonValue],
        approval_rules: Optional[List[JsonValue]],
        push_rule: Optional[Dict[str, JsonValue]],
    ) -> BranchProtection:
        """Turn GitLab's answers into the protection of one branch.

        Args:
            branch (str): The branch.
            protected (Optional[Dict[str, JsonValue]]): The protected branch, ``None`` when unprotected.
            project (Dict[str, JsonValue]): The project.
            approval_rules (Optional[List[JsonValue]]): The approval rules, ``None`` when GitLab gave none.
            push_rule (Optional[Dict[str, JsonValue]]): The push rule, ``None`` when GitLab gave none.

        Returns:
            BranchProtection: The protection, with a note for each field GitLab lacks.
        """
        notes: List[str] = []
        if protected is None:
            force_push_allowed = True
            notes.append(self.NOTE_UNPROTECTED.format(branch=branch))
        else:
            force_push_allowed = protected.get("allow_force_push") is True
        if project.get("only_allow_merge_if_pipeline_succeeds") is True:
            notes.append(self.NOTE_CHECKS_REQUIRED)
        else:
            notes.append(self.NOTE_CHECKS_OPTIONAL)
        if approval_rules is None:
            required_approvals = 0
            notes.append(self.NOTE_NO_RULES)
        else:
            required_approvals = self._approvals(branch, approval_rules)
        if push_rule is None:
            signed_commits = False
            notes.append(self.NOTE_NO_PUSH_RULE)
        else:
            signed_commits = push_rule.get("reject_unsigned_commits") is True
        for note in notes:
            self.logger.warning("%s", note)
        return BranchProtection(
            branch=branch,
            required_checks=[],
            required_approvals=required_approvals,
            force_push_allowed=force_push_allowed,
            signed_commits=signed_commits,
            notes=notes,
        )
