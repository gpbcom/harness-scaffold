from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Sequence

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.orchestrator.run.agent.agent import AgentRun
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus, AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.scenario.answer.answer import ScenarioAnswer
from hscaffold.module.qa.scenario.exception import SEScenarioAnswerInvalid, SEScenarioToolMissing


class ScenarioCompilerAgent:
    """Starts one scenario compiler agent for one specification item.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time one agent run may take, in seconds.
        OWNER (ClassVar[str]): The folder of the templates of the QA module.
        TEMPLATE (ClassVar[str]): The file name of the prompt template.
        TIER (ClassVar[AgentTier]): The capability tier of the agent.
        spec_folder (Path): The specifications folder the agent works in.
        adapter (Optional[AiToolAdapter]): The adapter to use, or ``None`` to load the first configured tool.
        lookup (AdapterLookup): The loader of the adapters.
        template (Path): The prompt template.
        logger (Logger): The logger of the class.

    Notes:
        - **The prompt and the answer are never logged**, only the specification item and the status (BR-F8-01).
        - The agent sees the specification text and the personas only (BR-F8-01), gets no tool, and nothing of the code.
    """

    TIMEOUT_S: ClassVar[int] = 1800
    OWNER: ClassVar[str] = "qa"
    TEMPLATE: ClassVar[str] = "scenario-compiler.md"
    TIER: ClassVar[AgentTier] = AgentTier.MID

    def __init__(
        self,
        spec_folder: Path,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        template: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent call.

        Args:
            spec_folder (Path): The specifications folder the agent works in.
            adapter (Optional[AiToolAdapter]): The adapter to use, the first configured tool when ``None``.
            lookup (Optional[AdapterLookup]): The loader of the adapters, a new one when ``None``.
            template (Optional[Path]): The prompt template, the shipped one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.spec_folder = spec_folder
        self.adapter = adapter
        self.lookup = lookup if lookup else AdapterLookup()
        self.template = template if template else AppConfigFile().templates(self.OWNER) / self.TEMPLATE
        self.logger = logger if logger else getLogger(__name__)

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

    def request(self, spec_id: str, prompt: str) -> AgentRequest:
        """Build the request of the agent, with no tool, on the specifications folder.

        Args:
            spec_id (str): The ID of the specification item.
            prompt (str): The prompt.

        Returns:
            AgentRequest: The request.
        """
        return AgentRequest(
            task_id=spec_id,
            tier=self.TIER,
            prompt=prompt,
            tools=[],
            worktree=str(self.spec_folder),
            timeout_s=self.TIMEOUT_S,
        )

    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter:
        """Find the adapter to run the agent with.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            AiToolAdapter: The adapter given, else the one of the first tool of ``ai-tools``.

        Raises:
            SEScenarioToolMissing: When no adapter was given and the configuration lists no tool.
        """
        if self.adapter is not None:
            self.logger.debug("Using the adapter given.")
            return self.adapter
        adapters = self.lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)
        if not adapters:
            self.logger.error("The configuration lists no AI tool.")
            raise SEScenarioToolMissing(
                "The configuration lists no AI tool.",
                "Add an AI tool to ai-tools in harness.yaml.",
            )
        self.logger.debug("Using the adapter of %s.", adapters[0].ID)
        return adapters[0]

    def answer(self, result: Dict[str, JsonValue], spec_id: str) -> ScenarioAnswer:
        """Validate the structured result of the agent.

        Args:
            result (Dict[str, JsonValue]): The structured result, with its ``status`` key.
            spec_id (str): The ID of the specification item.

        Returns:
            ScenarioAnswer: The validated answer.

        Raises:
            SEScenarioAnswerInvalid: When the answer is refused by ``ScenarioAnswer``.
        """
        data = {key: value for key, value in result.items() if key != AgentRun.STATUS_KEY}
        try:
            answer = ScenarioAnswer.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("The answer for %s is invalid: %s.", spec_id, type(error).__name__)
            raise SEScenarioAnswerInvalid(
                f"The compiler agent of {spec_id} gave an invalid answer.",
                "Run the command again, and check the AI tool.",
            ) from error
        self.logger.debug("The answer for %s holds %d rules.", spec_id, len(answer.rules))
        return answer

    async def ask(
        self,
        config: HarnessConfig,
        release: str,
        spec_id: str,
        text: str,
        personas: Sequence[QaPersona],
    ) -> ScenarioAnswer:
        """Run one compiler agent on one specification item.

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
            SEScenarioToolMissing: When there is no adapter to run with.
            SETemplateVariableMissing: When a placeholder has no value.
        """
        prompt = self.prompt(release, spec_id, text, personas)
        request = self.request(spec_id, prompt)
        run = AgentRunFactory(self.adapter_for(config), request).create()
        self.logger.debug("Asking the compiler agent of %s.", spec_id)
        await run.execute()
        result = run.result
        if result is None or result.status != AgentStatus.DONE or result.output.result is None:
            status = result.status.value if result is not None else "none"
            self.logger.error("The compiler agent of %s gave no usable answer, status %s.", spec_id, status)
            raise SEScenarioAnswerInvalid(
                f"The compiler agent of {spec_id} gave no usable answer.",
                "Run the command again, and check the AI tool.",
            )
        self.logger.info("The compiler agent of %s is done.", spec_id)
        return self.answer(result.output.result, spec_id)
