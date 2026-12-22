from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentOutputUnreadable,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.worktree.exception import SEWorktreeError
from hscaffold.engine.orchestrator.worktree.handoff.exception import SEHandoffCommittedError
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentStatus
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.verdict.verdict import GenerationVerdict
from hscaffold.module.spec.generation.exception import SESpecGenerationAgentFailed
from hscaffold.module.spec.generation.ledger.ledger import GenerationLedgerFile


class GenerationAgents:
    """The calls through which agents write the pages of a topic and review them.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time one agent run may take, in seconds.
        WRITER_TEMPLATE (ClassVar[str]): The writer brief template, below ``conf/templates``.
        REVIEWER_TEMPLATE (ClassVar[str]): The reviewer brief template, below ``conf/templates``.
        ACCEPTED_KEY (ClassVar[str]): The key of the reviewer's answer that holds the verdict.
        UNSOURCED_KEY (ClassVar[str]): The key of the reviewer's answer that lists the unsourced statements.
        RETRY_ACTION (ClassVar[str]): The action a failure suggests.
        root (Path): The project root, a Git checkout.
        ticket (str): The name of the run's worktrees and hand-offs.
        adapter (Optional[AiToolAdapter]): The adapter to use, or ``None`` to load the first configured tool.
        lookup (AdapterLookup): The loader of the adapters.
        logger (Logger): The logger of the class.

    Notes:
        - **No brief, prompt, page text or statement is ever logged**, only tasks, paths, counts and statuses.
        - A writer works in a worktree of its own, and the engine integrates the files below the specifications.
        - The ledger is never integrated.
        - A reviewer reads the project and changes nothing.
    """

    TIMEOUT_S: ClassVar[int] = 1800
    WRITER_TEMPLATE: ClassVar[str] = "spec/generation/writer.md"
    REVIEWER_TEMPLATE: ClassVar[str] = "spec/generation/reviewer.md"
    ACCEPTED_KEY: ClassVar[str] = "accepted"
    UNSOURCED_KEY: ClassVar[str] = "unsourced"
    RETRY_ACTION: ClassVar[str] = "Run the command again, and check the AI tool."

    def __init__(
        self,
        root: Path,
        ticket: str,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agents.

        Args:
            root (Path): The project root, a Git checkout.
            ticket (str): The name of the run's worktrees and hand-offs.
            adapter (Optional[AiToolAdapter]): The adapter to use, the first configured tool when ``None``.
            lookup (Optional[AdapterLookup]): The loader of the adapters, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.ticket = ticket
        self.adapter = adapter
        self.lookup = lookup if lookup else AdapterLookup()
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

    async def _run(self, adapter: AiToolAdapter, request: AgentRequest) -> Dict[str, JsonValue]:
        """Run one agent and return its structured answer.

        Args:
            adapter (AiToolAdapter): The AI tool to run.
            request (AgentRequest): The request of the run.

        Returns:
            Dict[str, JsonValue]: The structured answer, empty when there is none.

        Raises:
            SESpecGenerationAgentFailed: When the run fails or does not finish.
        """
        run = AgentRunFactory(adapter, request).create()
        try:
            await run.execute()
        except (SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable) as error:
            self.logger.error(
                "The agent of %s through %s failed: %s.", request.task_id, adapter.ID, type(error).__name__
            )
            raise SESpecGenerationAgentFailed(f"The agent of {request.task_id} failed.", self.RETRY_ACTION) from error
        result = run.result
        if result is None or result.status != AgentStatus.DONE:
            status = result.status.value if result is not None else "none"
            self.logger.error("The agent of %s through %s ended with status %s.", request.task_id, adapter.ID, status)
            raise SESpecGenerationAgentFailed(
                f"The agent of {request.task_id} did not finish.",
                self.RETRY_ACTION,
            )
        answer = result.output.result
        self.logger.info("The agent of %s through %s is done.", request.task_id, adapter.ID)
        return dict(answer) if answer is not None else {}

    ############################
    # Publicly Exposed Methods #
    ############################

    def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]:
        """Pick the AI coding tool of the project.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Optional[AiToolAdapter]: The adapter given, else the first configured one, else ``None``.
        """
        if self.adapter is not None:
            self.logger.debug("Using the adapter given.")
            return self.adapter
        adapters = self.lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)
        if not adapters:
            self.logger.debug("The configuration lists no AI tool.")
            return None
        self.logger.debug("Using the adapter of %s.", adapters[0].ID)
        return adapters[0]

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

    async def write(self, adapter: AiToolAdapter, task: str, brief: str, specs_folder: str, record: str) -> List[str]:
        """Run one writer agent in a worktree and integrate the pages it wrote.

        Args:
            adapter (AiToolAdapter): The AI tool to run.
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
            request = AgentRunRequestBuilder().build(
                task, AgentKind.DOC_WRITER, brief, str(worktree.path), self.TIMEOUT_S
            )
            self.logger.debug("Asking the writer of %s through %s.", task, adapter.ID)
            await self._run(adapter, request)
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

    async def review(self, adapter: AiToolAdapter, task: str, brief: str, path: str) -> GenerationVerdict:
        """Run one read-only reviewer agent on a page.

        Args:
            adapter (AiToolAdapter): The AI tool to run.
            task (str): The task ID.
            brief (str): The filled reviewer brief.
            path (str): The relative posix path of the page.

        Returns:
            GenerationVerdict: The verdict of the reviewer.

        Raises:
            SESpecGenerationAgentFailed: When the run fails or does not finish, or answers no valid verdict.
        """
        builder = AgentRunRequestBuilder()
        request = builder.build(task, AgentKind.REVIEWER, brief, str(self.root), self.TIMEOUT_S)
        request = request.model_copy(update={"tools": list(builder.READ_ONLY_TOOLS)})
        self.logger.debug("Asking the reviewer of %s through %s.", task, adapter.ID)
        answer = await self._run(adapter, request)
        if self.ACCEPTED_KEY not in answer:
            self.logger.error("The reviewer of %s answered no verdict.", task)
            raise SESpecGenerationAgentFailed(f"The reviewer of {task} answered no verdict.", self.RETRY_ACTION)
        try:
            verdict = GenerationVerdict.model_validate(
                {"path": path, "accepted": answer[self.ACCEPTED_KEY], "unsourced": answer.get(self.UNSOURCED_KEY)}
            )
        except (SEInvalidModelException, ValueError) as error:
            self.logger.error("The reviewer of %s answered an invalid verdict: %s.", task, type(error).__name__)
            raise SESpecGenerationAgentFailed(
                f"The reviewer of {task} answered an invalid verdict.", self.RETRY_ACTION
            ) from error
        self.logger.info("The reviewer of %s judged %s: accepted %s.", task, path, verdict.accepted)
        return verdict
