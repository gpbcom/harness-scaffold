from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.watch.classification.classification import CommentClassification
from hscaffold.model.module.board.watch.classification.enums import ClassifierReason, ClassifierVerdict
from hscaffold.module.board.watch.classifier.classifier import CommentClassifier


class CountingClassifier(CommentClassifier):
    """A classifier that runs no agent and records the task of each call."""

    def __init__(self, config: HarnessConfig, project: Path) -> None:
        super().__init__(config, project)
        self.tasks: List[str] = []

    async def _ask(self, task: str, brief: str, ticket: Optional[str]) -> Optional[CommentClassification]:
        self.tasks.append(task)
        return CommentClassification(verdict=ClassifierVerdict.SIMPLE, reason=ClassifierReason.ONE_CHANGE)
