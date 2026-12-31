from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.watch.classification.classification import CommentClassification
from hscaffold.model.module.board.watch.classification.enums import ClassifierReason, ClassifierVerdict
from hscaffold.module.board.watch.classifier.classifier import CommentClassifier


class ScriptedClassifier(CommentClassifier):
    """A classifier that runs no agent: it records each brief and answers from a map of comment ids.

    A comment the map does not name is answered ``simple``, so that a comment that should never be classified, or
    should be refused by a bound, cannot pass by the stand-in's refusal.
    """

    def __init__(self, config: HarnessConfig, project: Path) -> None:
        super().__init__(config, project)
        self.answers: Dict[str, Union[CommentClassification, Exception, None]] = {}
        self.briefs: List[Tuple[str, str, Optional[str]]] = []

    def classified(self) -> List[str]:
        return [task.split("-", 2)[2] for task, _, _ in self.briefs]

    async def _ask(self, task: str, brief: str, ticket: Optional[str]) -> Optional[CommentClassification]:
        self.briefs.append((task, brief, ticket))
        simple = CommentClassification(verdict=ClassifierVerdict.SIMPLE, reason=ClassifierReason.ONE_CHANGE)
        answer = self.answers.get(task.split("-", 2)[2], simple)
        if isinstance(answer, Exception):
            raise answer
        return answer
