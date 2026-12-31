from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEError
from hscaffold.engine.brief.render.render import BriefRenderer
from hscaffold.engine.brief.untrusted.untrusted import UntrustedBlock
from hscaffold.engine.orchestrator.limit.credit.exception import SECreditError
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.classification.classification import CommentClassification
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.watch.exception import SEWatchClassifierFailed, SEWatchClassifierHeld


class CommentClassifier:
    """The agent that judges whether one comment of a pull request is simple enough to be fixed without a person.

    Attributes:
        KIND (ClassVar[AgentKind]): The kind of agent asked, a read-only one.
        TEMPLATE (ClassVar[str]): The template of the brief, below the templates folder.
        COMMAND (ClassVar[str]): The command that makes the call.
        TASK (ClassVar[str]): The template of the task id of a call.
        SOURCE (ClassVar[str]): The template of the name of where a comment comes from.
        config (HarnessConfig): The validated ``harness.yaml``.
        project (Path): The project root, the main checkout.
        renderer (BriefRenderer): Fills the brief and neutralises its untrusted fields.
        logger (Logger): The logger of the classifier.

    Notes:
        - A read-only agent runs in a throwaway worktree.
        - **Neither the body of a comment nor the brief is ever logged.**
    """

    KIND: ClassVar[AgentKind] = AgentKind.REVIEWER
    TEMPLATE: ClassVar[str] = "board/watch/classifier.md"
    COMMAND: ClassVar[str] = "board babysit"
    TASK: ClassVar[str] = "watch-{number}-{comment}"
    SOURCE: ClassVar[str] = "pull request {number}, comment {comment} by {author}"

    def __init__(
        self,
        config: HarnessConfig,
        project: Path,
        renderer: Optional[BriefRenderer] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the classifier.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            project (Path): The project root, the main checkout.
            renderer (Optional[BriefRenderer]): The renderer of the brief, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.config = config
        self.project = project
        self.renderer = renderer if renderer else BriefRenderer()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _ask(self, task: str, brief: str, ticket: Optional[str]) -> Optional[CommentClassification]:
        """Make the one call of a comment.

        Args:
            task (str): The task id of the call.
            brief (str): The brief of the call.
            ticket (Optional[str]): The ticket of the pull request.

        Returns:
            Optional[CommentClassification]: The validated answer, ``None`` when the call ends with none.

        Raises:
            SECreditError: If the credit check holds the call.
            SEError: If the run fails.
        """
        call = OneShotAgentFactory(
            self.KIND,
            task,
            brief,
            CommentClassification,
            self.config,
            self.project,
            ticket=ticket,
            command=self.COMMAND,
        ).create()
        await call.execute()
        self.logger.debug("The call of the task %s ended.", task)
        return call.answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def source(self, number: int, comment: ReviewComment) -> str:
        """Name where a comment comes from, so that it cannot break the opening line of its block.

        Args:
            number (int): The number of the pull request.
            comment (ReviewComment): The comment.

        Returns:
            str: ``SOURCE`` filled in and cleaned.
        """
        return UntrustedBlock().source(self.SOURCE.format(number=number, comment=comment.id, author=comment.author))

    def brief(self, watch: PullRequestWatch, comment: ReviewComment, files: Sequence[str]) -> str:
        """Fill the brief of one comment.

        Args:
            watch (PullRequestWatch): The watched pull request.
            comment (ReviewComment): The comment to judge.
            files (Sequence[str]): The files of the pull request.

        Returns:
            str: The filled template, with the body and the files inside their untrusted blocks.

        Raises:
            SETemplateVariableMissing: When a placeholder has no value.
            SEAppConfigUnreadable: If ``app.yaml`` is missing, cannot be read or is not YAML.
            SEAppConfigSectionMissing: If the section of the untrusted fields is absent.
            SEInvalidUntrustedBriefsException: If that section is invalid.
        """
        values = {
            "source": self.source(watch.number, comment),
            "comment": comment.body,
            "files": "\n".join(f"- {path}" for path in files),
        }
        self.logger.debug("Filling the brief of the comment %s of pull request %d.", comment.id, watch.number)
        return self.renderer.fill(AppConfigFile().templates() / self.TEMPLATE, values)

    async def classify(
        self, watch: PullRequestWatch, comment: ReviewComment, files: Sequence[str]
    ) -> CommentClassification:
        """Ask a read-only agent whether one comment is simple.

        Args:
            watch (PullRequestWatch): The watched pull request.
            comment (ReviewComment): The comment to judge.
            files (Sequence[str]): The files of the pull request.

        Returns:
            CommentClassification: The verdict and its reason.

        Raises:
            SEWatchClassifierHeld: If the credit check holds the call.
            SEWatchClassifierFailed: If the call fails or ends with no answer.
        """
        task = self.TASK.format(number=watch.number, comment=comment.id)
        brief = self.brief(watch, comment, files)
        try:
            answer = await self._ask(task, brief, watch.ticket)
        except SECreditError as error:
            self.logger.error("The call of the task %s is held: %s.", task, type(error).__name__)
            raise SEWatchClassifierHeld(
                f"The credit check holds the classification of comment {comment.id} of pull request {watch.number}.",
                "Run the round again later.",
            ) from error
        except SEError as error:
            self.logger.error("The call of the task %s failed: %s.", task, type(error).__name__)
            raise SEWatchClassifierFailed(
                f"The classification of comment {comment.id} of pull request {watch.number} failed.",
                "Check the AI coding tool, then run the round again.",
            ) from error
        if answer is None:
            self.logger.error("The call of the task %s ended with no answer.", task)
            raise SEWatchClassifierFailed(
                f"The classification of comment {comment.id} of pull request {watch.number} gave no answer.",
                "Check the AI coding tool, then run the round again.",
            )
        self.logger.info("Classified the comment %s of pull request %d.", comment.id, watch.number)
        return answer
