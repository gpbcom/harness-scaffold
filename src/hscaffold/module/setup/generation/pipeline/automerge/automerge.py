from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.shard.shard import ShardJobRender


class AutomergeJobRender:
    """Render the pull request check and the automerge job of a Git host.

    Attributes:
        AUTOMERGE_PART (str): The part that holds the automerge job, in the pipeline template's folder.
        PULL_PART (str): The part that holds the pull request check, in the same folder.
        PULL_JOB (str): The id of the pull request check, which the automerge job waits for.
        DEFAULT_LABEL (str): The automerge label when ``git.automerge-label`` is not set.
        PERSON_LABEL (str): The label of a pull request that a person must merge.
        logger (Logger): Logger instance.

    Notes:
        - A host differs only by its templates: the code has no branch on a host's name.
        - **No content of a file is logged**, only counts.
        - ``TemplateRenderer.fill`` raises for a placeholder with no value.
    """

    AUTOMERGE_PART: ClassVar[str] = "automerge.yml"
    PULL_PART: ClassVar[str] = "pull.yml"
    PULL_JOB: ClassVar[str] = "pull-request"
    DEFAULT_LABEL: ClassVar[str] = "automerge"
    PERSON_LABEL: ClassVar[str] = "needs-person"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the renderer.

        Args:
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _values(self, config: HarnessConfig, parts: Path, needs: List[str], checks: List[str]) -> Dict[str, str]:
        """Give the value of each placeholder of the parts.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            needs (List[str]): The ids of the jobs the automerge job waits for.
            checks (List[str]): The ids of the shard check jobs.

        Returns:
            Dict[str, str]: The branches, the labels, the ids as a JSON list and the shard gate.
        """
        label = config.git.automerge_label
        self.logger.debug("The automerge job waits for %d jobs.", len(needs))
        return {
            "main-branch": config.git.main_branch,
            "development-branch": config.git.development_branch,
            "automerge-label": label if label is not None else self.DEFAULT_LABEL,
            "person-label": self.PERSON_LABEL,
            "needs": json.dumps(needs),
            "shard-gate": ShardJobRender().gate(config, parts, checks),
        }

    ############################
    # Publicly Exposed Methods #
    ############################

    def jobs(
        self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None
    ) -> List[str]:
        """Fill the pull request check, then the automerge job, of the parts the host has.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            needs (List[str]): The ids of the jobs the automerge job waits for.
            checks (Optional[List[str]]): The ids of the shard check jobs, none when ``None``.

        Returns:
            List[str]: The filled jobs, with no trailing line feed. Empty when the host has neither part.
        """
        values = self._values(config, parts, needs, checks or [])
        filled = [
            TemplateRenderer().fill(parts / part, values).rstrip("\n")
            for part in (self.PULL_PART, self.AUTOMERGE_PART)
            if (parts / part).is_file()
        ]
        self.logger.info("Rendered %d pull request jobs.", len(filled))
        return filled
