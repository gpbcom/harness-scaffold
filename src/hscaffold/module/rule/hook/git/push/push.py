from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Mapping, Optional

# First-party imports
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookVerdict
from hscaffold.module.rule.hook.git.git import GitHook


class GitPushHook(GitHook):
    """Refuse a push that changes or deletes a long-lived branch.

    Attributes:
        HEADS (ClassVar[str]): The prefix of the reference of a branch.
        lines (List[str]): The lines Git writes to ``pre-push``, ``<local ref> <local sha> <remote ref> <remote sha>``.
        logger (Logger): The logger of the hook.
    """

    HEADS: ClassVar[str] = "refs/heads/"

    def __init__(
        self,
        root: Path,
        lines: List[str],
        environment: Optional[Mapping[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the pre-push hook.

        Args:
            root (Path): The top folder of the work tree.
            lines (List[str]): The lines Git writes to ``pre-push``.
            environment (Optional[Mapping[str, str]]): The environment, that of the process when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(root, environment)
        self.lines = lines
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def judge(self) -> HookDecision:
        """Judge the references of a push.

        Returns:
            HookDecision: The refusal when a remote reference is a long-lived branch, else the allowance.

        Notes:
            - A line is split from its end, since the local reference may hold spaces.
        """
        protected = {f"{self.HEADS}{branch}" for branch in self.long_lived()}
        fields = [line.rsplit(maxsplit=3) for line in self.lines]
        refused = any(len(parts) == 4 and parts[2] in protected for parts in fields)
        if refused and not self.bypassed():
            self.logger.warning("A push to a long-lived branch is refused.")
            return HookDecision(
                verdict=HookVerdict.REFUSE,
                messages=[
                    "Refused: a push to a long-lived branch.",
                    self.RULE,
                    "Push a feature branch and open a pull request.",
                ],
            )
        self.logger.debug("A push of %d references is allowed.", len(self.lines))
        return HookDecision(verdict=HookVerdict.ALLOW, messages=[])
