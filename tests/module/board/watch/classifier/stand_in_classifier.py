from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.watch.classification.classification import CommentClassification
from hscaffold.module.board.watch.classifier.classifier import CommentClassifier


class StandInCommentClassifier(CommentClassifier):
    """The classifier with its agent call replaced: it keeps each call and answers, or raises, what it was given."""

    def __init__(
        self,
        config: HarnessConfig,
        project: Path,
        answer: Optional[CommentClassification] = None,
        error: Optional[Exception] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(config, project, logger=logger)
        self.answer = answer
        self.error = error
        self.tasks: List[str] = []
        self.briefs: List[str] = []
        self.tickets: List[Optional[str]] = []

    ############################
    # Internal Helpers Methods #
    ############################

    async def _ask(self, task: str, brief: str, ticket: Optional[str]) -> Optional[CommentClassification]:
        self.tasks.append(task)
        self.briefs.append(brief)
        self.tickets.append(ticket)
        if self.error is not None:
            raise self.error
        return self.answer
