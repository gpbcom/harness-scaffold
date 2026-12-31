from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolMissingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentAnswerInvalid, SEAgentNotDone
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.scenario.answer.answer import ScenarioAnswer
from hscaffold.module.qa.scenario.exception import SEScenarioAnswerInvalid, SEScenarioToolMissing


class ScenarioCompilerAgent:
    """Asks one scenario compiler agent about one specification item.

    Attributes:
        KIND (ClassVar[AgentKind]): The kind of agent asked.
        OWNER (ClassVar[str]): The folder of the templates of the QA module.
        TEMPLATE (ClassVar[str]): The file name of the prompt template.
        ACTION (ClassVar[str]): The action of the error of an answer that cannot be used.
        spec_folder (Path): The specifications folder of the items.
        routing (Optional[AgentRouting]): The routing of the call, ``None`` to build it from the configuration.
        template (Path): The prompt template.
        project (Path): The project of the call.
        throttle (Optional[MachineThrottle]): The throttle of the call, ``None`` to build it from the configuration.
        credit (Optional[CreditCheck]): The credit check of the call, ``None`` to build it from the configuration.
        journal (Optional[CallJournal]): The journal of the call, ``None`` for the project's.
        logger (Logger): The logger of the class.

    Notes:
        - **The prompt and the answer are never logged**, only the specification item (BR-F8-01).
        - The agent sees the specification text and the personas only (BR-F8-01), gets no tool, and nothing of the code.
    """

    KIND: ClassVar[AgentKind] = AgentKind.SCENARIO_WRITER
    OWNER: ClassVar[str] = "qa"
    TEMPLATE: ClassVar[str] = "scenario-compiler.md"
    ACTION: ClassVar[str] = "Run the command again, and check the AI tool."

    def __init__(
        self,
        spec_folder: Path,
        routing: Optional[AgentRouting] = None,
        template: Optional[Path] = None,
        project: Optional[Path] = None,
        throttle: Optional[MachineThrottle] = None,
        credit: Optional[CreditCheck] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent call.

        Args:
            spec_folder (Path): The specifications folder of the items.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            template (Optional[Path]): The prompt template, the shipped one when ``None``.
            project (Optional[Path]): The project of the call, the specifications folder when ``None``.
            throttle (Optional[MachineThrottle]): The throttle, built from the configuration when ``None``.
            credit (Optional[CreditCheck]): The credit check, built from the configuration when ``None``.
            journal (Optional[CallJournal]): The journal of the call, the project's when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.spec_folder = spec_folder
        self.routing = routing
        self.template = template if template else AppConfigFile().templates(self.OWNER) / self.TEMPLATE
        self.project = project if project else spec_folder
        self.throttle = throttle
        self.credit = credit
        self.journal = journal
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _call(self, config: HarnessConfig, spec_id: str, prompt: str) -> ScenarioAnswer:
        """Make the one-off call of the agent.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            spec_id (str): The ID of the specification item.
            prompt (str): The prompt.

        Returns:
            ScenarioAnswer: The validated answer.

        Raises:
            SEScenarioAnswerInvalid: When the call ends with no answer.
        """
        call = OneShotAgentFactory(
            self.KIND,
            spec_id,
            prompt,
            ScenarioAnswer,
            config,
            self.project,
            routing=self.routing,
            throttle=self.throttle,
            credit=self.credit,
            journal=self.journal,
        ).create()
        self.logger.debug("Asking the compiler agent of %s.", spec_id)
        await call.execute()
        if call.answer is None:
            self.logger.error("The compiler agent of %s gave no usable answer.", spec_id)
            raise SEScenarioAnswerInvalid(f"The compiler agent of {spec_id} gave no usable answer.", self.ACTION)
        self.logger.info("The compiler agent of %s answered with %d rules.", spec_id, len(call.answer.rules))
        return call.answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def prompt(self, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> str:
        """Fill the template with the release, the specification item and the personas.

        Args:
            release (str): The release the scenarios are for.
            spec_id (str): The ID of the specification item.
            text (str): The text of the specification item.
            personas (Sequence[QaPersona]): The personas, written sorted by id.

        Returns:
            str: The prompt.

        Raises:
            SETemplateVariableMissing: When a placeholder has no value.
        """
        ordered = sorted(personas, key=lambda persona: persona.id)
        dumped = [persona.model_dump(mode="json", by_alias=True, exclude_none=True) for persona in ordered]
        listing = yaml.safe_dump(dumped, sort_keys=True, allow_unicode=True)
        values = {"release": release, "spec-id": spec_id, "spec-text": text, "personas": listing}
        self.logger.debug("Filling the prompt of %s.", spec_id)
        return TemplateRenderer().fill(self.template, values)

    async def ask(
        self,
        config: HarnessConfig,
        release: str,
        spec_id: str,
        text: str,
        personas: Sequence[QaPersona],
    ) -> ScenarioAnswer:
        """Ask one compiler agent about one specification item.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            release (str): The release the scenarios are for.
            spec_id (str): The ID of the specification item.
            text (str): The text of the specification item.
            personas (Sequence[QaPersona]): The personas of the project.

        Returns:
            ScenarioAnswer: The answer of the agent.

        Raises:
            SEScenarioAnswerInvalid: When the run is not done or the answer is refused.
            SEScenarioToolMissing: When the configuration lists no AI tool for the agent.
            SETemplateVariableMissing: When a placeholder has no value.
            SEAgentUnavailable: When the tool cannot run the agent.
            SEAgentTimeout: When the agent ran past its timeout.
            SEAgentOutputUnreadable: When the answer of the tool cannot be read.
            SEAgentWriteRefused: When the agent changed its throwaway area.
        """
        prompt = self.prompt(release, spec_id, text, personas)
        not_done = AsyncCallGuard(
            SEScenarioAnswerInvalid,
            cause=f"The compiler agent of {spec_id} gave no usable answer.",
            action=self.ACTION,
            mapped=(SEAgentNotDone,),
        )
        refused = AsyncCallGuard(
            SEScenarioAnswerInvalid,
            cause=f"The compiler agent of {spec_id} gave an invalid answer.",
            action=self.ACTION,
            mapped=(SEAgentAnswerInvalid,),
        )
        no_tool = AsyncCallGuard(
            SEScenarioToolMissing,
            cause="The configuration lists no AI tool.",
            action="Add an AI tool to ai-tools in harness.yaml.",
            mapped=(SERoutingToolMissingError,),
        )
        self.logger.debug("Guarding the call of %s.", spec_id)
        return await no_tool(refused(not_done(self._call)))(config, spec_id, prompt)
