from __future__ import annotations

# Standard library imports
import time
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Generic, Optional, Type, TypeVar
from uuid import uuid4

# Third-party imports
from pydantic import BaseModel, JsonValue, ValidationError

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.exception import SEError, SEInvalidModelException
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.engine.orchestrator.run.agent.call.usage.usage import CallUsageMeter
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentKindCatalogUnreadable,
    SEAgentNotDone,
    SEAgentRunError,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.run.journal.call.exception import SECallJournalError
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.scratch.choice.choice import ScratchChoice
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.engine.orchestrator.worktree.scratch.scratch import ScratchSpace
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.catalog.exception import SECatalogError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.run.agent.kind.enums import AgentToolSet
from hscaffold.model.engine.orchestrator.run.journal.call.call import CallRecord
from hscaffold.model.engine.orchestrator.run.journal.call.enums import CallStatus
from hscaffold.model.extension.adapter.ai.exception import SEAdapterTierUnknown
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentStatus
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog

AnswerT = TypeVar("AnswerT", bound=BaseModel)


class OneShotAgent(AsyncRunnable, Generic[AnswerT]):
    """One agent of one kind, asked once, with a typed answer.

    Attributes:
        POLICY (ClassVar[str]): The key of the call's retry policy in ``call-retry`` of app.yaml.
        kind (AgentKind): The kind of agent asked.
        task (str): The task of the call.
        brief (str): The instruction given to the agent.
        answer_model (Type[AnswerT]): The model the structured answer is validated as.
        config (HarnessConfig): The validated ``harness.yaml``.
        project (Path): The project root, the main checkout.
        folder (Optional[Path]): The folder the agent works in, ``None`` for the project.
        ticket (Optional[str]): The ticket the call is made for.
        command (Optional[str]): The command that makes the call.
        routing (AgentRouting): The routing of the agent kinds to their tools.
        requests (AgentRunRequestBuilder): The builder of the request of each attempt.
        credit (CreditCheck): The credit check each attempt takes its share from.
        throttle (MachineThrottle): The throttle each agent run takes its slot from.
        journal (CallJournal): The journal the call writes its line to.
        answer (Optional[AnswerT]): The validated answer, ``None`` until a done run.
        record (Optional[CallRecord]): The journal line of the call, ``None`` until ``close()``.
        attempts (int): The agent runs started.
        waited_s (float): The seconds waited for the credit share, over all attempts.
        adapter (Optional[AiToolAdapter]): The adapter of the kind's tool, set by ``initialize()``.
        space (Optional[ScratchSpace]): The throwaway area, ``None`` for an editing kind.
        workdir (Optional[Path]): The folder the agent works in, set by ``initialize()``.
        meter (Optional[CallUsageMeter]): The tokens and cost of the attempts, set by ``initialize()``.
        request (Optional[AgentRequest]): The request of the last attempt.
        started (Optional[datetime]): When ``initialize()`` started, in UTC.
        failure (Optional[str]): The type name of the error the call ended on.
        refused (bool): Whether the call ended on a refused answer or a refused write.
        logger (Logger): The logger of the class.

    Notes:
        - One instance is one call: build a new one through ``OneShotAgentFactory`` for each call.
        - **The brief, the prompt, the answer and the credentials are never written to a log line or the journal.**
    """

    POLICY: ClassVar[str] = "agent.default"

    def __init__(
        self,
        kind: AgentKind,
        task: str,
        brief: str,
        answer: Type[AnswerT],
        config: HarnessConfig,
        project: Path,
        folder: Optional[Path] = None,
        ticket: Optional[str] = None,
        command: Optional[str] = None,
        routing: Optional[AgentRouting] = None,
        requests: Optional[AgentRunRequestBuilder] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the call, not started yet.

        Args:
            kind (AgentKind): The kind of agent asked.
            task (str): The task of the call.
            brief (str): The instruction given to the agent.
            answer (Type[AnswerT]): The model of the answer.
            config (HarnessConfig): The validated ``harness.yaml``.
            project (Path): The project root, the main checkout.
            folder (Optional[Path]): The folder the agent works in, ``None`` for the project.
            ticket (Optional[str]): The ticket the call is made for.
            command (Optional[str]): The command that makes the call.
            routing (Optional[AgentRouting]): The routing, built from the configuration by default.
            requests (Optional[AgentRunRequestBuilder]): The builder of requests, the shipped one by default.
            throttle (Optional[MachineThrottle]): The throttle, built from the configuration by default.
            credit (Optional[CreditCheck]): The credit check, built from the configuration by default.
            journal (Optional[CallJournal]): The journal of the calls, the project's by default.
            logger (Optional[Logger]): The logger to use, a module one by default.
        """
        super().__init__()
        section = config.orchestrator
        self.kind = kind
        self.task = task
        self.brief = brief
        self.answer_model = answer
        self.config = config
        self.project = project
        self.folder = folder
        self.ticket = ticket
        self.command = command
        self.routing = routing if routing else AgentRouting(config)
        self.requests = requests if requests else AgentRunRequestBuilder()
        self.credit = (
            credit if credit else CreditCheck(section.credit if section and section.credit else CreditPolicy())
        )
        self.throttle = (
            throttle
            if throttle
            else MachineThrottle(
                section.throttle if section else None,
                str(project.resolve()),
                run=ticket,
                credit=self.credit,
                recorder=JournalRecorder(project / ".git", ticket) if ticket else None,
            )
        )
        self.journal = journal if journal else CallJournal(project)
        self.answer: Optional[AnswerT] = None
        self.record: Optional[CallRecord] = None
        self.attempts = 0
        self.waited_s = 0.0
        self.adapter: Optional[AiToolAdapter] = None
        self.space: Optional[ScratchSpace] = None
        self.workdir: Optional[Path] = None
        self.meter: Optional[CallUsageMeter] = None
        self.request: Optional[AgentRequest] = None
        self.started: Optional[datetime] = None
        self.failure: Optional[str] = None
        self.refused = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _note_failure(self, error: BaseException) -> None:
        """Keep what the journal line says of the error the call ends on.

        Args:
            error (BaseException): The error, a cancellation included.
        """
        self.failure = type(error).__name__
        self.refused = isinstance(error, (SEAgentAnswerInvalid, SEAgentWriteRefused))
        self.logger.debug("The call of %s for %s ends on %s.", self.kind.value, self.task, self.failure)

    def _catalog(self, adapter: AiToolAdapter) -> Optional[ProviderCatalog]:
        """Read the catalogue the costs of the call are priced from.

        Args:
            adapter (AiToolAdapter): The adapter of the kind's tool.

        Returns:
            Optional[ProviderCatalog]: The catalogue, ``None`` without one or when it cannot be read.
        """
        try:
            catalog = adapter.catalog()
        except SECatalogError as error:
            self.logger.warning("No prices for the call of %s: %s.", self.task, type(error).__name__)
            return None
        self.logger.debug("Read the prices of %s, if it has a catalogue.", adapter.ID)
        return catalog

    def _model(self) -> Optional[str]:
        """Name the model of the kind's tier.

        Returns:
            Optional[str]: The model, or ``None`` when it cannot be told.
        """
        if self.adapter is None:
            self.logger.debug("No adapter, so no model for the call of %s.", self.task)
            return None
        try:
            model = self.adapter.model_for_tier(self.requests.tier_for(self.kind))
        except (SECatalogError, SEAdapterTierUnknown, SEAgentKindCatalogUnreadable) as error:
            self.logger.warning("No model for the call of %s: %s.", self.task, type(error).__name__)
            return None
        self.logger.debug("The call of %s runs on the model %s.", self.task, model)
        return model

    def _field_of(self, error: SEInvalidModelException) -> str:
        """Find the field a model exception of the answer model is about, from its type name alone.

        Args:
            error (SEInvalidModelException): The exception a validator of the answer model raised.

        Returns:
            str: The field named ``SE<Model>Invalid<Field>``, else ``answer``.

        Notes:
            - The message is never read, because it may quote the answer.
        """
        name = type(error).__name__
        for field in self.answer_model.model_fields:
            if name.endswith("Invalid" + "".join(part.title() for part in field.split("_"))):
                self.logger.debug("The exception %s is about the field %s.", name, field)
                return field
        self.logger.debug("The exception %s names no field.", name)
        return "answer"

    def _refusal(self, field: str, tool: str) -> SEAgentAnswerInvalid:
        """Build the error of an answer the model refuses.

        Args:
            field (str): The first field refused.
            tool (str): The display name of the AI coding tool.

        Returns:
            SEAgentAnswerInvalid: The error, ready to be raised.
        """
        return SEAgentAnswerInvalid(
            self.task,
            tool,
            self.kind.value,
            field,
            f"The answer of the {self.kind.value} agent of {self.task} was refused at the field {field}.",
            "Run the call again, or make the brief say what the answer holds.",
        )

    def _validated(self, result: Dict[str, JsonValue], tool: str) -> AnswerT:
        """Validate the structured result of a done run as the answer model.

        Args:
            result (Dict[str, JsonValue]): The structured result of the run.
            tool (str): The display name of the AI coding tool.

        Returns:
            AnswerT: The validated answer.

        Raises:
            SEAgentAnswerInvalid: If the answer model refuses the result.
        """
        values = dict(result)
        if AgentRun.STATUS_KEY not in self.answer_model.model_fields:
            values.pop(AgentRun.STATUS_KEY, None)
        try:
            answer = self.answer_model.model_validate(values)
        except ValidationError as error:
            location = error.errors()[0]["loc"]
            field = str(location[0]) if location else "answer"
            self.logger.error("The answer of the %s agent of %s is refused at %s.", self.kind.value, self.task, field)
            raise self._refusal(field, tool) from error
        except SEInvalidModelException as error:
            field = self._field_of(error)
            self.logger.error("The answer of the %s agent of %s is refused at %s.", self.kind.value, self.task, field)
            raise self._refusal(field, tool) from error
        self.logger.debug("The answer of the %s agent of %s is valid.", self.kind.value, self.task)
        return answer

    def _not_done(self, status: AgentStatus, tool: str, ending: str) -> SEAgentNotDone:
        """Build the error of a run that gave no usable result.

        Args:
            status (AgentStatus): The status the run ended with.
            tool (str): The display name of the AI coding tool.
            ending (str): How the run ended, the words that follow the name of the agent.

        Returns:
            SEAgentNotDone: The error, ready to be raised.
        """
        return SEAgentNotDone(
            self.task,
            tool,
            status.value,
            f"{tool} ended the run of the {self.kind.value} agent {ending}.",
            "Run the call again, and check the tool if it ends the same way.",
        )

    def _write_record(self, started: datetime) -> None:
        """Build the record of the call and append it to the journal.

        Args:
            started (datetime): When the call started.

        Notes:
            - A journal that cannot be written is reported at ``WARNING`` and changes nothing of the outcome.
        """
        usage = self.meter.usage() if self.meter else None
        status = CallStatus.REFUSED if self.refused else CallStatus.FAILED
        self.record = CallRecord(
            call=uuid4().hex,
            kind=self.kind,
            task=self.task,
            ticket=self.ticket,
            command=self.command,
            tool=self.routing.tool_for(self.kind),
            provider=self.routing.provider_for(self.kind) if self.adapter else None,
            model=self._model(),
            reasoning=self.request.reasoning if self.request else None,
            started=started,
            ended=datetime.now(UTC),
            attempts=self.attempts,
            waited_s=self.waited_s,
            status=CallStatus.DONE if self.answer is not None else status,
            error=self.failure,
            tokens=usage.tokens if usage else None,
            cost=usage.cost if usage else None,
        )
        try:
            self.journal.append(self.record)
        except SECallJournalError as error:
            self.logger.warning("The call of %s is not in the journal: %s.", self.task, type(error).__name__)
        self.logger.info(
            "The call of the %s agent of %s on %s ended as %s after %d attempts.",
            self.kind.value,
            self.task,
            self.record.tool,
            self.record.status.value,
            self.attempts,
        )

    def _give_back(self, grant: CreditGrant) -> None:
        """Give a credit grant back, never raising a harness error.

        Args:
            grant (CreditGrant): The grant of the attempt.

        Notes:
            - A grant that cannot be given back is reported at ``WARNING``, so that it hides no outcome.
        """
        try:
            self.credit.give_back(grant)
        except SEError as error:
            self.logger.warning("The credit share of %s cannot be given back: %s.", self.task, type(error).__name__)
            return
        self.logger.debug("Gave the credit share of %s back.", self.task)

    async def _ask(self, adapter: AiToolAdapter, workdir: Path, provider: str) -> AgentRun:
        """Wait for the credit share, run one agent and give the share back.

        Args:
            adapter (AiToolAdapter): The adapter of the kind's tool.
            workdir (Path): The folder the agent works in.
            provider (str): The provider whose budget the call draws on.

        Returns:
            AgentRun: The run, ended and closed.
        """
        share = CreditShare(requests_per_minute=1, tokens_per_minute=0)
        waiting = time.monotonic()
        try:
            grant = await self.credit.take(provider, self.task, share)
        finally:
            self.waited_s += time.monotonic() - waiting
        try:
            built = self.requests.build(
                self.task,
                self.kind,
                self.brief,
                str(workdir),
                self.requests.timeout_for(self.kind),
                self.requests.turn_limit(adapter, self.requests.tier_for(self.kind)),
            )
            self.request = built.model_copy(update={"agent_kind": self.kind})
            run = AgentRunFactory(adapter, self.request, self.throttle).create()
            self.attempts += 1
            self.logger.debug("Attempt %d of the call of %s.", self.attempts, self.task)
            await run.execute()
        finally:
            self._give_back(grant)
        return run

    async def _attempt(self, adapter: AiToolAdapter, workdir: Path) -> None:
        """Run one agent and keep its validated answer.

        Args:
            adapter (AiToolAdapter): The adapter of the kind's tool.
            workdir (Path): The folder the agent works in.

        Raises:
            SEAgentNotDone: When the run met a rate limit, ended blocked or failed, or gave no structured result.
            SEAgentAnswerInvalid: When the answer model refuses the result.
            SEAgentWriteRefused: When a read-only agent changed its throwaway area.
        """
        tool = adapter.DISPLAY_NAME
        provider = self.routing.provider_for(self.kind)
        run = await self._ask(adapter, workdir, provider)
        if run.result is None:
            self.logger.error("The %s agent of %s ended with no result.", self.kind.value, self.task)
            raise self._not_done(AgentStatus.FAILED, tool, "with no result")
        output: AgentOutput = run.result.output
        status = run.result.status
        if self.meter:
            self.meter.add(output)
        if output.rate_limited:
            self.credit.report_rate_limit(provider, task=self.task)
            self.logger.error("The %s agent of %s met a rate limit.", self.kind.value, self.task)
            raise self._not_done(status, tool, "on a rate-limit answer")
        if self.space:
            await self.space.verify()
        if status != AgentStatus.DONE or output.result is None:
            ending = f"as {status.value}" if status != AgentStatus.DONE else "as done with no structured result"
            self.logger.error("The %s agent of %s ended %s.", self.kind.value, self.task, ending)
            raise self._not_done(status, tool, ending)
        self.answer = self._validated({entry.key: entry.value for entry in output.result}, tool)
        self.logger.info("The %s agent of %s answered.", self.kind.value, self.task)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Find the adapter of the kind and make the folder its agent works in.

        Raises:
            SERoutingToolMissingError: When the kind has no tool, or its tool has no adapter.
            SEAgentKindCatalogUnreadable: When the catalogue of the agent kinds cannot be read.
            SEScratchFolderOutsideError: When the folder is not inside the project.
            SEScratchUnavailableError: When the throwaway area cannot be made.
        """
        self.started = datetime.now(UTC)
        try:
            adapter = self.routing.adapter_for(self.kind)
            self.adapter = adapter
            self.meter = CallUsageMeter(self._catalog(adapter))
            tools = self.requests.kind_catalog().kinds.entry(self.kind).tools
            match tools:
                case AgentToolSet.READ_ONLY:
                    self.space = await ScratchChoice().for_read_only(self.project, self.folder)
                case AgentToolSet.NONE:
                    self.space = ScratchChoice().for_no_tools(self.project)
                case AgentToolSet.EDITING:
                    self.workdir = self.folder if self.folder else self.project
            if self.space:
                self.workdir = (await self.space.prepare()).workdir
        except BaseException as error:
            self._note_failure(error)
            self.logger.error("The call of %s cannot start: %s.", self.task, type(error).__name__)
            raise
        self.logger.debug("The call of the %s agent of %s is ready.", self.kind.value, self.task)

    async def run(self) -> None:
        """Ask the agent, again after a failure the policy retries, and keep its answer in ``answer``.

        Raises:
            SEAgentUnavailable: When the tool cannot run the agent, or the call was not initialised.
            SEAgentTimeout: When the agent ran past its timeout.
            SEAgentOutputUnreadable: When the answer of the tool cannot be read.
            SEAgentAnswerInvalid: When the answer model refuses the result.
            SEAgentNotDone: When the run gave no usable result.
            SEAgentWriteRefused: When a read-only agent changed its throwaway area.
        """
        adapter, workdir = self.adapter, self.workdir
        if adapter is None or workdir is None:
            self.logger.error("The call of %s runs before it is initialised.", self.task)
            raise SEAgentUnavailable(
                self.task,
                self.routing.tool_for(self.kind),
                f"The call of the {self.kind.value} agent was not initialised.",
                "Execute the call, which initialises it first.",
            )
        guard = AsyncCallGuard(SEAgentRunError, policy=self.POLICY, mapped=(SEAgentRunError,))
        try:
            await guard(self._attempt)(adapter, workdir)
        except BaseException as error:
            self._note_failure(error)
            self.logger.error("The call of %s failed: %s.", self.task, type(error).__name__)
            raise
        self.logger.info("The call of the %s agent of %s is done.", self.kind.value, self.task)

    async def close(self) -> None:
        """Remove the throwaway area, then write the line of the call once.

        Notes:
            - Safe when ``initialize()`` failed or never ran, and when called twice.
        """
        try:
            if self.space:
                await self.space.dispose()
        finally:
            if self.started is not None and self.record is None:
                self._write_record(self.started)
        self.logger.debug("Closed the call of %s.", self.task)
