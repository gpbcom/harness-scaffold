"""The inference of the code conventions of a project by a read-only agent (UC-F2-05)."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentNotDone,
    SEAgentOutputUnreadable,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.adoption.inference.answer.answer import InferenceAnswer
from hscaffold.model.module.adoption.inference.config.config import InferenceConfig
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.module.adoption.inference.answer.answer import InferenceAnswerReader
from hscaffold.module.adoption.inference.brief.brief import InferenceBrief
from hscaffold.module.adoption.inference.evidence.evidence import EvidenceCheck
from hscaffold.module.adoption.inference.exception import (
    SEInferenceAgentUnavailableError,
    SEInferenceAnswerUnreadableError,
    SEInferenceRunFailedError,
    SEInferenceTimeoutError,
)
from hscaffold.module.adoption.inference.rule.rule import InferredRuleMaker


class ConventionInference:
    """Asks a read-only agent for the conventions the code follows and makes proposed rules of them.

    Attributes:
        KIND (ClassVar[AgentKind]): The kind of agent asked.
        TASK_ID (ClassVar[str]): The task of the call.
        root (Path): The folder of the project.
        adapter (AiToolAdapter): The adapter of the AI coding tool that runs the agent.
        config (InferenceConfig): The configuration of the inference.
        routing (Optional[AgentRouting]): The routing of the call, built from the adapter when ``None``.
        throttle (Optional[MachineThrottle]): The throttle of the call.
        credit (Optional[CreditCheck]): The credit check of the call.
        journal (Optional[CallJournal]): The journal of the call.
        skip_reason (Optional[str]): Why no rule was inferred, ``None`` when the answer was used.
        incomplete (bool): Whether the run timed out.
        logger (Logger): The logger of the inference.

    Notes:
        - **The prompt and the answer are never logged.**
        - The one-off call retries a failed run and refuses a write to the project (BR-F2-06).
    """

    KIND: ClassVar[AgentKind] = AgentKind.CONVENTION_ANALYST
    TASK_ID: ClassVar[str] = "adoption-inference"

    def __init__(
        self,
        root: Path,
        adapter: AiToolAdapter,
        config: InferenceConfig,
        routing: Optional[AgentRouting] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the inference of one project.

        Args:
            root (Path): The folder of the project.
            adapter (AiToolAdapter): The adapter of the AI coding tool that runs the agent.
            config (InferenceConfig): The configuration of the inference.
            routing (Optional[AgentRouting]): The routing of the call, built from the adapter by default.
            throttle (Optional[MachineThrottle]): The throttle of the call, the call's own by default.
            credit (Optional[CreditCheck]): The credit check of the call, the call's own by default.
            journal (Optional[CallJournal]): The journal of the call, the project's by default.
            logger (Optional[Logger]): The logger of the inference.
        """
        self.root = root
        self.adapter = adapter
        self.config = config
        self.routing = routing
        self.throttle = throttle
        self.credit = credit
        self.journal = journal
        self.skip_reason: Optional[str] = None
        self.incomplete: bool = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _harness(self) -> HarnessConfig:
        """Build the smallest configuration that lists the chosen tool, adoption having no harness.yaml yet.

        Returns:
            HarnessConfig: The configuration of the call.
        """
        harness = HarnessConfig.model_validate(
            {
                "project": {"name": "adoption"},
                "languages": [],
                "git": {"host": GitHost.PLAIN.value},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": self.adapter.ID, "scope": "project"}],
            }
        )
        self.logger.debug("Built the configuration of the call, with the tool %s.", self.adapter.ID)
        return harness

    ############################
    # Publicly Exposed Methods #
    ############################

    async def infer(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:
        """Add the conventions the agent infers to the rules already extracted, as proposed rules.

        Args:
            scan (Optional[ScanResult]): The scan of the project, ``None`` when there is none.
            rules (Sequence[ExtractedRule]): The rules already extracted.

        Returns:
            List[ExtractedRule]: A new list of the rules, unchanged when the step is skipped.

        Raises:
            SEAgentWriteRefused: If the agent changed the project.
            SEScratchUnavailableError: If the throwaway area of the agent cannot be made.
            SEScratchFolderOutsideError: If the folder of the agent is not inside the project.
        """
        self.skip_reason = None
        self.incomplete = False
        harness = self._harness()
        call = OneShotAgentFactory(
            self.KIND,
            self.TASK_ID,
            InferenceBrief().build(scan, rules),
            InferenceAnswer,
            harness,
            self.root,
            routing=self.routing or AgentRouting(harness, adapters={self.adapter.ID: self.adapter}),
            throttle=self.throttle,
            credit=self.credit,
            journal=self.journal,
        ).create()
        unavailable = AsyncCallGuard(SEInferenceAgentUnavailableError, mapped=(SEAgentUnavailable,))
        timed_out = AsyncCallGuard(SEInferenceTimeoutError, mapped=(SEAgentTimeout,))
        not_done = AsyncCallGuard(SEInferenceRunFailedError, mapped=(SEAgentNotDone,))
        unreadable = AsyncCallGuard(
            SEInferenceAnswerUnreadableError, mapped=(SEAgentOutputUnreadable, SEAgentAnswerInvalid)
        )
        name = self.adapter.DISPLAY_NAME
        failed = f"The run of {name} failed, so its output was discarded."
        try:
            await unavailable(timed_out(not_done(unreadable(call.execute))))()
        except SEInferenceAgentUnavailableError:
            self.skip_reason = f"{name} is not available. Install {name} and sign in."
        except SEInferenceTimeoutError:
            self.incomplete = True
            self.skip_reason = f"The run of {name} timed out."
        except SEInferenceRunFailedError:
            self.skip_reason = failed
        except SEInferenceAnswerUnreadableError:
            self.skip_reason = f"The answer of {name} was not structured data."
        if call.answer is None:
            self.skip_reason = self.skip_reason or failed
            self.logger.warning("Skipped the inference of the conventions: %s", self.skip_reason)
            return list(rules)
        conventions = EvidenceCheck(self.root).keep(InferenceAnswerReader().read(call.answer))
        made = InferredRuleMaker(self.adapter.ID).make(conventions, rules)
        self.logger.info("Inferred the conventions of %s: %d rules.", self.root, len(made))
        return made
