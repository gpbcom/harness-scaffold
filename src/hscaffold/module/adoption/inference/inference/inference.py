"""The inference of the code conventions of a project by a read-only agent (UC-F2-05)."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentOutputUnreadable,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.worktree.scratch.digest.digest import FolderDigest
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.module.adoption.inference.config.config import InferenceConfig
from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention
from hscaffold.model.module.adoption.inference.digest.digest import FileDigest
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.module.adoption.inference.answer.answer import InferenceAnswerReader
from hscaffold.module.adoption.inference.brief.brief import InferenceBrief
from hscaffold.module.adoption.inference.evidence.evidence import EvidenceCheck
from hscaffold.module.adoption.inference.exception import (
    SEInferenceAnswerUnreadableError,
    SEInferenceFolderChangedError,
)
from hscaffold.module.adoption.inference.request.request import InferenceRequest
from hscaffold.module.adoption.inference.rule.rule import InferredRuleMaker


class ConventionInference:
    """Asks a read-only agent for the conventions the code follows and makes proposed rules of them.

    Attributes:
        RETRIES (ClassVar[int]): How many times an answer that is not structured data is asked again.
        root (Path): The folder of the project.
        adapter (AiToolAdapter): The adapter of the AI coding tool that runs the agent.
        config (InferenceConfig): The configuration of the inference.
        skip_reason (Optional[str]): Why no rule was inferred, ``None`` when the answer was used.
        incomplete (bool): Whether the run timed out.
        logger (Logger): The logger of the inference.

    Notes:
        - **The prompt and the answer are never logged.**
        - **A file the agent changed is named and never reverted** (BR-F2-06).
    """

    RETRIES: ClassVar[int] = 1

    def __init__(
        self, root: Path, adapter: AiToolAdapter, config: InferenceConfig, logger: Optional[Logger] = None
    ) -> None:
        """Create the inference of one project.

        Args:
            root (Path): The folder of the project.
            adapter (AiToolAdapter): The adapter of the AI coding tool that runs the agent.
            config (InferenceConfig): The configuration of the inference.
            logger (Optional[Logger]): The logger of the inference.
        """
        self.root = root
        self.adapter = adapter
        self.config = config
        self.skip_reason: Optional[str] = None
        self.incomplete: bool = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_unchanged(self, digest: FolderDigest, before: Sequence[FileDigest]) -> None:
        """Refuse the run when the project folder differs from what it was.

        Args:
            digest (FolderDigest): The digest of the project folder.
            before (Sequence[FileDigest]): The snapshot taken before the run.

        Raises:
            SEInferenceFolderChangedError: If any file was added, removed or modified.
        """
        changed = digest.changed(before, digest.snapshot())
        if changed:
            names = ", ".join(changed)
            self.logger.error("The project folder changed during the inference: %s.", names)
            raise SEInferenceFolderChangedError(
                changed,
                f"The project folder changed while the agent only had to read it: {names}.",
                "Check these files, then run the inference again.",
            )
        self.logger.debug("The inference left the project folder unchanged.")

    async def _ask(self, request: AgentRequest) -> Optional[List[InferredConvention]]:
        """Run the agent until its answer is structured data, ``RETRIES`` times more at most.

        Args:
            request (AgentRequest): The read-only request of the inference.

        Returns:
            Optional[List[InferredConvention]]: The conventions of the answer, ``None`` when the step is skipped,
                ``skip_reason`` then saying why.
        """
        name = self.adapter.DISPLAY_NAME
        for attempt in range(1, self.RETRIES + 2):
            run = AgentRunFactory(self.adapter, request).create()
            try:
                await run.execute()
                result = run.result
                if result is None or result.status != AgentStatus.DONE:
                    self.skip_reason = f"The run of {name} failed, so its output was discarded."
                    return None
                conventions = InferenceAnswerReader().read(result.output)
            except SEAgentUnavailable:
                self.skip_reason = f"{name} is not available. Install {name} and sign in."
                return None
            except SEAgentTimeout:
                self.incomplete = True
                self.skip_reason = f"The run of {name} timed out."
                return None
            except (SEAgentOutputUnreadable, SEInferenceAnswerUnreadableError) as error:
                self.logger.warning("Attempt %d gave no structured answer: %s.", attempt, type(error).__name__)
                continue
            self.logger.debug("Attempt %d gave %d conventions.", attempt, len(conventions))
            return conventions
        self.skip_reason = f"The answer of {name} was not structured data."
        return None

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
            SEInferenceToolRefusedError: If the request holds a tool that is not read-only.
            SEInferenceFolderChangedError: If the project folder changed during the run.
            OSError: If the project folder cannot be read.
        """
        self.skip_reason = None
        self.incomplete = False
        prompt = InferenceBrief().build(scan, rules)
        request = InferenceRequest().build(self.root, prompt, self.config.timeout_s)
        digest = FolderDigest(self.root)
        before = digest.snapshot()
        conventions = await self._ask(request)
        self._check_unchanged(digest, before)
        if conventions is None:
            self.logger.warning("Skipped the inference of the conventions: %s", self.skip_reason)
            return list(rules)
        made = InferredRuleMaker(self.adapter.ID).make(EvidenceCheck(self.root).keep(conventions), rules)
        self.logger.info("Inferred the conventions of %s: %d rules.", self.root, len(made))
        return made
