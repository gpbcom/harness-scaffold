from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.module.adoption.inference.exception import SEInferenceToolRefusedError


class InferenceRequest:
    """Builder of the request of the inference agent, which only reads the code (BR-F2-06).

    Attributes:
        TASK_ID (ClassVar[str]): The id of the task of the request.
        TIER (ClassVar[AgentTier]): The tier of the model that runs it.
        READ_TOOLS (ClassVar[Tuple[AgentTool, ...]]): The only tools the request may hold.
        logger (Logger): The logger of the builder.
    """

    TASK_ID: ClassVar[str] = "adoption-inference"
    TIER: ClassVar[AgentTier] = AgentTier.MID
    READ_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): The logger of the builder.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(self, root: Path, prompt: str, timeout_s: int) -> AgentRequest:
        """Build the read-only request of the inference.

        Args:
            root (Path): The folder of the project.
            prompt (str): The prompt of the agent.
            timeout_s (int): How long the agent may run, in seconds.

        Returns:
            AgentRequest: The request, checked to be read-only.

        Raises:
            SEInferenceToolRefusedError: If the request holds a tool that is not read-only.
        """
        request = AgentRequest(
            task_id=self.TASK_ID,
            tier=self.TIER,
            prompt=prompt,
            tools=list(self.READ_TOOLS),
            worktree=root.as_posix(),
            timeout_s=timeout_s,
        )
        self.check(request)
        self.logger.debug("Built the request of the inference with a time limit of %d s.", timeout_s)
        return request

    def check(self, request: AgentRequest) -> None:
        """Refuse a request that holds a tool that is not read-only.

        Args:
            request (AgentRequest): The request to check.

        Raises:
            SEInferenceToolRefusedError: If any tool of the request is not in ``READ_TOOLS``.
        """
        refused = [tool.value for tool in request.tools if tool not in self.READ_TOOLS]
        if refused:
            names = ", ".join(refused)
            self.logger.error("The inference request holds tools that are not read-only: %s.", names)
            raise SEInferenceToolRefusedError(
                f"The inference request holds tools that are not read-only: {names}.",
                "Give the inference agent only the tools that read and search.",
            )
        self.logger.debug("The inference request is read-only.")
