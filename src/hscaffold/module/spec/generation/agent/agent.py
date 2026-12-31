from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Type

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEException
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.orchestrator.routing.exception import SERoutingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentKindError,
    SEAgentNotDone,
    SEAgentRunError,
)
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.exception import SEWorktreeError
from hscaffold.engine.orchestrator.worktree.handoff.exception import SEHandoffCommittedError
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchError
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.generation.handback.handback import GenerationHandback
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.review.review import GenerationReview
from hscaffold.model.module.spec.generation.verdict.verdict import GenerationVerdict
from hscaffold.module.spec.generation.exception import SESpecGenerationAgentFailed
from hscaffold.module.spec.generation.ledger.ledger import GenerationLedgerFile


class GenerationAgents:
    """The calls through which agents write the pages of a topic and review them.

    Attributes:
        WRITER_TEMPLATE (ClassVar[str]): The writer brief template, below ``conf/templates``.
        REVIEWER_TEMPLATE (ClassVar[str]): The reviewer brief template, below ``conf/templates``.
        WRITER_KIND (ClassVar[AgentKind]): The kind of agent that writes the pages.
        REVIEWER_KIND (ClassVar[AgentKind]): The kind of agent that reviews a page.
        RETRY_ACTION (ClassVar[str]): The action a failure suggests.
        root (Path): The project root, a Git checkout.
        ticket (str): The name of the run's worktrees and hand-offs.
        config (HarnessConfig): The validated ``harness.yaml``.
        routing (AgentRouting): The routing of the agent kinds to their tools.
        journal (Optional[CallJournal]): The journal of the calls, ``None`` for each call's own.
        logger (Logger): The logger of the class.

    Notes:
        - **No brief, prompt, page text or statement is ever logged**, only tasks, paths, counts and statuses.
        - A writer works in a worktree of its own, and the engine integrates the files below the specifications.
        - The ledger is never integrated.
        - A reviewer is read-only and works in a throwaway worktree, so it changes nothing in the project.
    """

    WRITER_TEMPLATE: ClassVar[str] = "spec/generation/writer.md"
    REVIEWER_TEMPLATE: ClassVar[str] = "spec/generation/reviewer.md"
    WRITER_KIND: ClassVar[AgentKind] = AgentKind.SPEC_WRITER
    REVIEWER_KIND: ClassVar[AgentKind] = AgentKind.SPEC_REVIEWER
    RETRY_ACTION: ClassVar[str] = "Run the command again, and check the AI tool."

    def __init__(
        self,
        root: Path,
        ticket: str,
        config: HarnessConfig,
        routing: Optional[AgentRouting] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agents.

        Args:
            root (Path): The project root, a Git checkout.
            ticket (str): The name of the run's worktrees and hand-offs.
            config (HarnessConfig): The validated ``harness.yaml``.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            journal (Optional[CallJournal]): The journal of the calls, each call's own when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.ticket = ticket
        self.config = config
        self.routing = routing if routing else AgentRouting(config)
        self.journal = journal
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _facts(self, topic: InterviewTopic) -> str:
        """Write the answers of a topic, one line each, and the reason of an open topic.

        Args:
            topic (InterviewTopic): The topic.

        Returns:
            str: The facts.
        """
        lines: List[str] = []
        for answer in topic.answers:
            given_by = answer.given_by if answer.given_by else "nobody"
            lines.append(
                f"- {answer.id} | question: {answer.question} | answer: {answer.answer} | "
                f"state: {answer.state.value} | given by: {given_by} | on: {answer.on.isoformat()}"
            )
        if topic.reason:
            lines.append(f"- Reason the topic is {topic.state.value}: {topic.reason}")
        self.logger.debug("Listed %d facts of the topic %s.", len(lines), topic.id)
        return "\n".join(lines) if lines else "None"

    def _guard(self, cause: str, mapped: Tuple[Type[SEException], ...]) -> AsyncCallGuard:
        """Build the guard that turns the errors of a call into the failure of this class.

        Args:
            cause (str): The cause of the failure.
            mapped (Tuple[Type[SEException], ...]): The errors turned into the failure.

        Returns:
            AsyncCallGuard: The guard, with one attempt.
        """
        self.logger.debug("Guarding a call against %d error types.", len(mapped))
        return AsyncCallGuard(SESpecGenerationAgentFailed, cause=cause, action=self.RETRY_ACTION, mapped=mapped)

    async def _ask_writer(self, task: str, brief: str, folder: Path) -> None:
        """Ask one spec writer, which edits the files of its worktree.

        Args:
            task (str): The task ID.
            brief (str): The filled writer brief.
            folder (Path): The worktree of the writer.
        """
        call = OneShotAgentFactory(
            self.WRITER_KIND,
            task,
            brief,
            GenerationHandback,
            self.config,
            self.root,
            folder=folder,
            routing=self.routing,
            journal=self.journal,
        ).create()
        self.logger.debug("Asking the writer of %s.", task)
        await call.execute()
        self.logger.info("The writer of %s is done.", task)

    async def _ask_reviewer(self, task: str, brief: str) -> GenerationReview:
        """Ask one read-only spec reviewer.

        Args:
            task (str): The task ID.
            brief (str): The filled reviewer brief.

        Returns:
            GenerationReview: The validated answer.

        Raises:
            SESpecGenerationAgentFailed: When the call ends with no answer.
        """
        call = OneShotAgentFactory(
            self.REVIEWER_KIND,
            task,
            brief,
            GenerationReview,
            self.config,
            self.root,
            folder=None,
            routing=self.routing,
            journal=self.journal,
        ).create()
        self.logger.debug("Asking the reviewer of %s.", task)
        await call.execute()
        if call.answer is None:
            self.logger.error("The reviewer of %s gave no answer.", task)
            raise SESpecGenerationAgentFailed(f"The agent of {task} did not finish.", self.RETRY_ACTION)
        self.logger.info("The reviewer of %s answered.", task)
        return call.answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def writer_brief(
        self, record: str, topic: InterviewTopic, pages: Sequence[GenerationEntry], findings: Sequence[str]
    ) -> str:
        """Fill the writer brief of one topic.

        Args:
            record (str): The path of the interview record.
            topic (InterviewTopic): The topic.
            pages (Sequence[GenerationEntry]): The pages to write.
            findings (Sequence[str]): The findings of the last check to fix.

        Returns:
            str: The brief.

        Raises:
            SETemplateVariableMissing: When a placeholder has no value.
        """
        listed = "\n".join(f"- {page.spec_id} {page.path}" for page in pages)
        values: Dict[str, str] = {
            "record": record,
            "topic": f"{topic.id} {topic.title}",
            "facts": self._facts(topic),
            "pages": listed,
            "findings": "\n".join(f"- {finding}" for finding in findings) if findings else "None",
        }
        template = AppConfigFile().templates() / self.WRITER_TEMPLATE
        self.logger.debug("Filled the writer brief of %s.", topic.id)
        return TemplateRenderer().fill(template, values)

    def reviewer_brief(self, record: str, topic: InterviewTopic, page: GenerationEntry) -> str:
        """Fill the reviewer brief of one page.

        Args:
            record (str): The path of the interview record.
            topic (InterviewTopic): The topic.
            page (GenerationEntry): The page to review.

        Returns:
            str: The brief.

        Raises:
            SETemplateVariableMissing: When a placeholder has no value.
        """
        values: Dict[str, str] = {
            "record": record,
            "topic": f"{topic.id} {topic.title}",
            "facts": self._facts(topic),
            "page": f"{page.spec_id} {page.path}",
        }
        template = AppConfigFile().templates() / self.REVIEWER_TEMPLATE
        self.logger.debug("Filled the reviewer brief of %s.", page.path)
        return TemplateRenderer().fill(template, values)

    async def write(self, task: str, brief: str, specs_folder: str, record: str) -> List[str]:
        """Run one writer agent in a worktree and integrate the pages it wrote.

        Args:
            task (str): The task ID.
            brief (str): The filled writer brief.
            specs_folder (str): The folder of the specifications, relative to the root.
            record (str): The path of the interview record, which the agent may not change.

        Returns:
            List[str]: The sorted relative posix paths integrated.

        Raises:
            SESpecGenerationAgentFailed: When the worktree cannot be made, the run fails or does not finish, the
                agent commits, or the hand-off is refused or conflicts.
        """
        folder = WorktreeFolder(self.root, self.ticket)
        handoffs = HandoffFile(self.root, self.ticket)
        try:
            worktree = await folder.create(task)
        except SEWorktreeError as error:
            self.logger.error("The worktree of %s cannot be made: %s.", task, type(error).__name__)
            raise SESpecGenerationAgentFailed(f"The worktree of {task} cannot be made.", self.RETRY_ACTION) from error
        try:
            failed = self._guard(
                f"The agent of {task} failed.", (SEAgentRunError, SEAgentKindError, SERoutingError, SEScratchError)
            )
            not_done = self._guard(f"The agent of {task} did not finish.", (SEAgentNotDone,))
            await failed(not_done(self._ask_writer))(task, brief, worktree.path)
            try:
                handoff = await handoffs.save(worktree, HandoffStatus.DONE)
            except SEHandoffCommittedError as error:
                self.logger.error("The writer of %s committed.", task)
                raise SESpecGenerationAgentFailed(
                    f"The writer of {task} committed.", "Run the command again, and ask the agent not to commit."
                ) from error
            prefix = specs_folder.rstrip("/") + "/"
            ledger = prefix + GenerationLedgerFile.NAME
            owned = [name for name in handoff.files if name.startswith(prefix) and name not in (record, ledger)]
            result = await handoffs.integrate([task], {task: owned})
            if task not in result.integrated:
                self.logger.error(
                    "The hand-off of %s was not integrated: %d refused, conflict %s.",
                    task,
                    len(result.refused),
                    result.conflict_task,
                )
                raise SESpecGenerationAgentFailed(
                    f"The hand-off of {task} was refused or conflicts.",
                    "Run the command again, and ask the agent to change only the specifications.",
                )
            self.logger.info("Integrated %d files of %s.", len(owned), task)
            return sorted(owned)
        finally:
            await folder.remove(worktree)
            await handoffs.remove(task)

    async def review(self, task: str, brief: str, path: str) -> GenerationVerdict:
        """Run one read-only reviewer agent on a page.

        Args:
            task (str): The task ID.
            brief (str): The filled reviewer brief.
            path (str): The relative posix path of the page.

        Returns:
            GenerationVerdict: The verdict of the reviewer.

        Raises:
            SESpecGenerationAgentFailed: When the run fails or does not finish, changes a file, or answers no valid
                verdict.
        """
        failed = self._guard(
            f"The agent of {task} failed.", (SEAgentRunError, SEAgentKindError, SERoutingError, SEScratchError)
        )
        invalid = self._guard(f"The reviewer of {task} answered an invalid verdict.", (SEAgentAnswerInvalid,))
        not_done = self._guard(f"The agent of {task} did not finish.", (SEAgentNotDone,))
        review = await failed(invalid(not_done(self._ask_reviewer)))(task, brief)
        verdict = GenerationVerdict(path=path, accepted=review.accepted, unsourced=review.unsourced)
        self.logger.info("The reviewer of %s judged %s: accepted %s.", task, path, verdict.accepted)
        return verdict
