from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
import yaml

# First-party imports
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.module.qa.persona.draw.draw import PersonaDraw
from hscaffold.module.qa.persona.exception import SEPersonaOutputInvalid
from hscaffold.module.qa.persona.roster.roster import PersonaRoster


class PersonaAgent:
    """The read-only headless agent that draws the personas from the exported specifications.

    Attributes:
        TASK_ID (ClassVar[str]): The task id of the run.
        TIER (ClassVar[AgentTier]): The tier of the agent.
        TIMEOUT_S (ClassVar[int]): The time one run may take, in seconds.
        ATTEMPTS_MAX (ClassVar[int]): The number of runs before the answer is refused.
        PERSONAS_KEY (ClassVar[str]): The key of the answer that holds the persona records.
        DENIED_KEY (ClassVar[str]): The key of the answer that holds the denied reads.
        INVALID_REPORT (ClassVar[str]): The report of an answer that is still invalid after the retry.
        PROMPT (ClassVar[str]): The prompt of the first run.
        RETRY (ClassVar[str]): The prompt of the second run, with an ``{error}`` placeholder.
        adapter (AiToolAdapter): The adapter of the tool that runs the agent.
        roster (PersonaRoster): The roster that validates the records of an answer.
        attempts (int): The number of runs made by the last call of ``draw``.
        logger (Logger): The logger of the class.

    Notes:
        - The agent may only read and search (BR-F8-01), and its tool refuses the rest.
        - **Neither the prompt nor the answer is ever logged or quoted.**
    """

    TASK_ID: ClassVar[str] = "qa-personas"
    TIER: ClassVar[AgentTier] = AgentTier.MID
    TIMEOUT_S: ClassVar[int] = 1800
    ATTEMPTS_MAX: ClassVar[int] = 2
    PERSONAS_KEY: ClassVar[str] = "personas"
    DENIED_KEY: ClassVar[str] = "denied"
    INVALID_REPORT: ClassVar[str] = "agent-output-invalid"
    PROMPT: ClassVar[str] = (
        "Read only the specification files of the working folder.\n"
        "Never read code, never invent a role the specifications do not state, never search the web.\n"
        "Draw the personas of the people who use the product, and list the indirect personas "
        "with kind: indirect.\n"
        "Answer with one YAML mapping and nothing else.\n"
        'Its key "personas" is a list of records with kebab-case keys: id, spec-name, spec-refs, kind, '
        "surfaces, skill, language, device, vocabulary, never-does, habits, priority, status.\n"
        'Its key "denied" is the list of the paths of every read that was refused.'
    )
    RETRY: ClassVar[str] = (
        PROMPT + "\n\nYour previous answer was refused: {error}\nAnswer again with the YAML mapping only.\n"
    )

    def __init__(self, adapter: AiToolAdapter, roster: PersonaRoster, logger: Optional[Logger] = None) -> None:
        """Create the agent.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            roster (PersonaRoster): The roster that validates the records.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.adapter = adapter
        self.roster = roster
        self.attempts = 0
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _invalid(self, cause: str) -> SEPersonaOutputInvalid:
        """Build the exception of an invalid answer.

        Args:
            cause (str): The sentence that says what is wrong, quoting no answer text.

        Returns:
            SEPersonaOutputInvalid: The exception to raise.
        """
        self.logger.debug("Refusing the answer: %s", cause)
        return SEPersonaOutputInvalid(cause, "Run the command again, and check the AI tool.")

    def _request(self, folder: Path, prompt: str) -> AgentRequest:
        """Build the read-only request of one run.

        Args:
            folder (Path): The working folder holding the exported specifications.
            prompt (str): The prompt of the run.

        Returns:
            AgentRequest: The request, with the read and search tools only.
        """
        return AgentRequest(
            task_id=self.TASK_ID,
            tier=self.TIER,
            prompt=prompt,
            tools=[AgentTool.READ, AgentTool.SEARCH],
            worktree=str(folder),
            timeout_s=self.TIMEOUT_S,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def parse(self, text: str) -> PersonaDraw:
        """Read the answer of the agent.

        Args:
            text (str): The text of the answer.

        Returns:
            PersonaDraw: The valid personas, the refusals and the denied reads.

        Raises:
            SEPersonaOutputInvalid: When the text is not YAML, or not a mapping with a list of mappings.
        """
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("The persona agent gave an invalid answer.")
            raise self._invalid(f"The answer is not valid YAML ({type(error).__name__}).") from None
        if not isinstance(data, dict):
            self.logger.error("The persona agent gave an invalid answer.")
            raise self._invalid("The answer is not a YAML mapping.")
        personas = data.get(self.PERSONAS_KEY)
        if not isinstance(personas, list) or not all(isinstance(item, dict) for item in personas):
            self.logger.error("The persona agent gave an invalid answer.")
            raise self._invalid(f"The key {self.PERSONAS_KEY} is missing or is not a list of mappings.")
        denied = data.get(self.DENIED_KEY) or []
        if not isinstance(denied, list) or not all(isinstance(item, str) for item in denied):
            self.logger.error("The persona agent gave an invalid answer.")
            raise self._invalid(f"The key {self.DENIED_KEY} is not a list of strings.")
        paths = [item.strip() for item in denied if item.strip()]
        for path in paths:
            self.logger.warning("Denied a read outside the specifications: %s.", path)
        self.logger.debug("Read %d persona records.", len(personas))
        valid, refusals = self.roster.validate([item for item in personas if isinstance(item, dict)])
        return PersonaDraw(personas=valid, refusals=refusals, denied=paths)

    async def draw(self, folder: Path) -> PersonaDraw:
        """Run the agent on the specifications, and retry once on an invalid answer.

        Args:
            folder (Path): The working folder holding the exported specifications.

        Returns:
            PersonaDraw: What the first valid answer gave.

        Raises:
            SEPersonaOutputInvalid: When every attempt gave an invalid answer.
        """
        prompt = self.PROMPT
        self.attempts = 0
        for _ in range(self.ATTEMPTS_MAX):
            self.attempts += 1
            run = AgentRunFactory(self.adapter, self._request(folder, prompt)).create()
            await run.execute()
            result = run.result
            try:
                if result is None or result.status != AgentStatus.DONE:
                    self.logger.error("The persona agent gave an invalid answer.")
                    raise self._invalid("The run did not end done.")
                drawn = self.parse(result.output.text)
            except SEPersonaOutputInvalid as error:
                self.logger.warning("Attempt %d gave an invalid answer.", self.attempts)
                prompt = self.RETRY.format(error=error.cause)
                continue
            records_count = len(drawn.personas) + len(drawn.refusals)
            self.logger.info("The persona agent drew %d records in %d runs.", records_count, self.attempts)
            return drawn
        self.logger.error("The persona agent gave an invalid answer.")
        raise self._invalid(f"{self.INVALID_REPORT}: no valid answer after {self.ATTEMPTS_MAX} attempts.")
