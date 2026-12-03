from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.hooks.role_guard.role_command_words import RoleCommandWords


class GhCommandJudge:
    """The judgement of a ``gh`` command against BR-F25-05: no agent merges, marks ready or removes the approval.

    Attributes:
        APPROVAL_LABEL (str): The label only a maintainer removes.
        GRAPHQL_REFUSED (Tuple[str, ...]): The GraphQL mutations that merge or mark a pull request ready.
        GH_REFUSED (Dict[Tuple[str, str], str]): The ``gh`` sub-commands refused, with what they do.
        words (RoleCommandWords): Reads the words of the command.
        logger (Logger): Logger instance.
    """

    APPROVAL_LABEL: ClassVar[str] = "needs-maintainer-approval"
    GRAPHQL_REFUSED: ClassVar[Tuple[str, ...]] = (
        "mergePullRequest",
        "markPullRequestReadyForReview",
        "enablePullRequestAutoMerge",
    )
    GH_REFUSED: ClassVar[Dict[Tuple[str, str], str]] = {
        ("pr", "merge"): "merge a pull request",
        ("pr", "ready"): "mark a pull request ready for review",
        ("project", "item-edit"): "move a card of the project board",
        ("workflow", "run"): "start a workflow",
        ("release", "create"): "create a release",
    }

    def __init__(self, words: Optional[RoleCommandWords] = None, logger: Optional[Logger] = None) -> None:
        """Create the judge.

        Args:
            words (Optional[RoleCommandWords]): Reads the words of the command. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.words = words if words else RoleCommandWords()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _removed_labels(self, words: List[str]) -> Set[str]:
        """Return the labels a ``--remove-label`` option of the command names, comma lists split.

        Args:
            words (List[str]): The words of the command.

        Returns:
            Set[str]: The labels removed.
        """
        labels: Set[str] = set()
        for index, word in enumerate(words):
            value = ""
            if word == "--remove-label" and index + 1 < len(words):
                value = words[index + 1]
            elif word.startswith("--remove-label="):
                value = word.split("=", 1)[1]
            labels.update(part.strip() for part in value.split(","))
        self.logger.debug("The command removes %d labels.", len(labels))
        return labels

    ############################
    # Publicly Exposed Methods #
    ############################

    def refused_gh(self, words: List[str]) -> str:
        """Return what a ``gh`` command does that BR-F25-05 refuses.

        Args:
            words (List[str]): The words of the command, ``gh`` first.

        Returns:
            str: What it does, as the refusal says it, or an empty string when it is allowed.
        """
        names = self.words.positionals(words)
        pair = (names[0], names[1]) if len(names) >= 2 else ("", "")
        self.logger.debug("Judging a gh command of %d words.", len(words))
        if pair in self.GH_REFUSED:
            return self.GH_REFUSED[pair]
        if pair in (("issue", "edit"), ("pr", "edit")) and self.APPROVAL_LABEL in self._removed_labels(words):
            return "remove the approval label"
        if pair == ("label", "delete") and len(names) >= 3 and names[2] == self.APPROVAL_LABEL:
            return "delete the approval label"
        if pair == ("pr", "create") and not any(
            word in ("--draft", "-d") or word.startswith("--draft=") for word in words
        ):
            return "open a pull request that is not a draft"
        if names[:1] == ["api"]:
            if any(word.split("?", 1)[0].rstrip("/").endswith("/merge") for word in names[1:]):
                return "merge a pull request"
            if any(name in word for word in words for name in self.GRAPHQL_REFUSED):
                return "merge a pull request or mark it ready for review"
            deleting = any(word.upper() in ("DELETE", "-XDELETE", "--METHOD=DELETE") for word in words)
            if deleting and any(f"labels/{self.APPROVAL_LABEL}" in word for word in words):
                return "remove the approval label"
        self.logger.debug("The gh command refuses nothing.")
        return ""
