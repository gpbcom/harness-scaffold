from __future__ import annotations

# Standard library imports
import re
from abc import ABC, abstractmethod
from fnmatch import fnmatchcase
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Mapping, Optional, Tuple, Union

# Third-party imports
import yaml

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEPipelineReadUnparsableError,
    SEPipelineReadUnreadableError,
)
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class ProtectionReader(ABC):
    """Reads what one Git host enforces: the commands of its CI files and the protection of a branch.

    Attributes:
        HOST_ID (ClassVar[str]): The registered id of the Git host adapter it serves.
        CI_PATHS (ClassVar[Tuple[str, ...]]): The glob patterns of its CI files, relative to the project root.
        TOKEN_HINT (ClassVar[str]): The least-privilege token to give so that branch protection can be read.
        SECRET_PLACEHOLDER (ClassVar[str]): What a secret found in a command is replaced by.
        OPERATION (ClassVar[str]): The adapter operation that reads branch protection.
        logger (Logger): Logger of the reader.

    Notes:
        - **A command is masked before it is kept, and no environment value is logged.**
        - A CI file is read as text and never run.
    """

    HOST_ID: ClassVar[str]
    CI_PATHS: ClassVar[Tuple[str, ...]]
    TOKEN_HINT: ClassVar[str]
    SECRET_PLACEHOLDER: ClassVar[str] = "${SECRET}"
    OPERATION: ClassVar[str] = "read_branch_protection"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _compose(self, root: Path, path: str) -> yaml.Node:
        """Read one CI file as YAML, keeping the line marks of its nodes.

        Args:
            root (Path): The project root.
            path (str): The relative POSIX path of the CI file.

        Returns:
            yaml.Node: The root node of the document.

        Raises:
            SEPipelineReadUnreadableError: When the file cannot be read.
            SEPipelineReadUnparsableError: When the file is no valid YAML or is empty.
        """
        try:
            text = (root / path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read the CI file %s: %s.", path, type(error).__name__)
            raise SEPipelineReadUnreadableError(
                f"The CI file {path} cannot be read.",
                "Check that the file exists and can be read.",
            ) from error
        try:
            node = yaml.compose(text, Loader=yaml.SafeLoader)
        except yaml.YAMLError as error:
            line = getattr(getattr(error, "problem_mark", None), "line", None)
            where = f" at line {line + 1}" if isinstance(line, int) else ""
            self.logger.error("The CI file %s is no valid YAML%s.", path, where)
            raise SEPipelineReadUnparsableError(
                f"The CI file {path} is no valid YAML{where}.",
                "Fix the YAML syntax of the file.",
            ) from error
        if node is None:
            self.logger.error("The CI file %s is empty.", path)
            raise SEPipelineReadUnparsableError(
                f"The CI file {path} is empty at line 1.",
                "Write the pipeline in the file.",
            )
        self.logger.debug("Composed the CI file %s.", path)
        return node

    ############################
    # Publicly Exposed Methods #
    ############################

    def claims(self, path: str) -> bool:
        """Tell whether a path is one of this host's CI files.

        Args:
            path (str): The relative POSIX path.

        Returns:
            bool: True when the whole path matches one of ``CI_PATHS``.
        """
        return any(fnmatchcase(path, pattern) for pattern in self.CI_PATHS)

    def resource(self, branch: str) -> str:
        """Name the resource whose protection is read.

        Args:
            branch (str): The branch.

        Returns:
            str: The host id and the branch, as ``github:branch-protection/main``.
        """
        return f"{self.HOST_ID}:branch-protection/{branch}"

    def mask(self, command: str, environment: Mapping[str, str]) -> str:
        """Hide every secret of a command.

        Args:
            command (str): The command as written in the CI file.
            environment (Mapping[str, str]): The environment variables of the job.

        Returns:
            str: The command with each secret environment value replaced by its variable name, and each other
                word that looks like a secret replaced by ``SECRET_PLACEHOLDER``.
        """
        checker = SecretText()
        masked = command
        for name, value in environment.items():
            if value and checker.holds_secret(value):
                masked = masked.replace(value, "${" + name + "}")
        parts = re.split(f"({SecretText.WORD_SEPARATORS})", masked)
        words = [self.SECRET_PLACEHOLDER if checker.holds_secret(part) else part for part in parts]
        self.logger.debug("Masked a command of %d characters.", len(command))
        return "".join(words)

    @abstractmethod
    def read_jobs(self, root: Path, path: str) -> List[PipelineJob]:
        """Read one CI file of this host as text and never run it.

        Args:
            root (Path): The project root.
            path (str): The relative POSIX path of the CI file.

        Returns:
            List[PipelineJob]: One job per command, with its 1-based line, each command masked.

        Raises:
            SEPipelineReadUnreadableError: When the file cannot be read.
            SEPipelineReadUnparsableError: When the file is no valid YAML or not of the host's shape.
        """

    async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]:
        """Read the protection of one branch, degrading when the host refuses.

        Args:
            adapter (GitHostAdapter): The adapter of the host.
            branch (str): The branch.

        Returns:
            Union[BranchProtection, Degradation]: The protection, or the degradation naming the token to give.
        """
        try:
            return await adapter.read_branch_protection(branch)
        except SEGitHostError as error:
            self.logger.warning(
                "Branch protection of %s is not readable: %s.", self.resource(branch), type(error).__name__
            )
            return adapter.degrade(self.OPERATION, error.cause, f"Give {self.TOKEN_HINT}.")
