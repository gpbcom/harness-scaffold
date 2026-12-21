from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.extension.adapter.git.protection import ProtectionReader
from hscaffold.model.extension.adapter.git.exception import SEPipelineReadUnparsableError
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob


class GitLabProtectionReader(ProtectionReader):
    """Reads what GitLab enforces: the script lines of the jobs of ``.gitlab-ci.yml``.

    Attributes:
        HOST_ID (ClassVar[str]): The registered id of the adapter.
        CI_PATHS (ClassVar[Tuple[str, ...]]): The glob patterns of the CI files.
        TOKEN_HINT (ClassVar[str]): The least-privilege token that reads branch protection.
        RESERVED (ClassVar[Tuple[str, ...]]): The top-level keys that are never a job.
        logger (Logger): Logger of the reader.

    Notes:
        - The pipeline is read as text and never run.
    """

    HOST_ID: ClassVar[str] = "gitlab"
    CI_PATHS: ClassVar[Tuple[str, ...]] = (".gitlab-ci.yml",)
    TOKEN_HINT: ClassVar[str] = "a token with the scope api and the Maintainer role on the project"
    RESERVED: ClassVar[Tuple[str, ...]] = (
        "default",
        "include",
        "stages",
        "variables",
        "workflow",
        "image",
        "services",
        "cache",
        "before_script",
        "after_script",
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, path: str, node: yaml.Node, expected: str) -> NoReturn:
        """Log, then refuse a node that is not of the expected shape.

        Args:
            path (str): The relative path of the pipeline.
            node (yaml.Node): The node found.
            expected (str): What the node should have been.

        Raises:
            SEPipelineReadUnparsableError: Always, naming the path and the line.
        """
        line = node.start_mark.line + 1
        self.logger.error("The pipeline %s holds no %s at line %d.", path, expected, line)
        raise SEPipelineReadUnparsableError(
            f"The pipeline {path} holds no {expected} at line {line}.",
            "Write the pipeline in the shape the host expects.",
        )

    def _pairs(self, path: str, node: yaml.Node, expected: str) -> List[Tuple[str, yaml.Node]]:
        """List the entries of a mapping node, in the order of the file.

        Args:
            path (str): The relative path of the pipeline.
            node (yaml.Node): The node that must be a mapping.
            expected (str): What the node is, for the error.

        Returns:
            List[Tuple[str, yaml.Node]]: Each key with its value node.

        Raises:
            SEPipelineReadUnparsableError: When the node is not a mapping.
        """
        if not isinstance(node, yaml.MappingNode):
            self._refuse(path, node, expected)
        pairs = [(str(key.value), value) for key, value in node.value if isinstance(key, yaml.ScalarNode)]
        self.logger.debug("Read %d entries of the %s of %s.", len(pairs), expected, path)
        return pairs

    def _entry(self, pairs: List[Tuple[str, yaml.Node]], key: str) -> Optional[yaml.Node]:
        """Find the value node of a key.

        Args:
            pairs (List[Tuple[str, yaml.Node]]): The entries of a mapping.
            key (str): The key to find.

        Returns:
            Optional[yaml.Node]: The value node, ``None`` when the key is absent.
        """
        return next((value for name, value in pairs if name == key), None)

    def _scalar(self, node: Optional[yaml.Node]) -> Optional[str]:
        """Read a node as text.

        Args:
            node (Optional[yaml.Node]): The node, possibly absent.

        Returns:
            Optional[str]: The text of a scalar node, else ``None``.
        """
        return str(node.value) if isinstance(node, yaml.ScalarNode) else None

    def _environment(self, path: str, node: Optional[yaml.Node]) -> Dict[str, str]:
        """Read an ``env`` mapping.

        Args:
            path (str): The relative path of the workflow.
            node (Optional[yaml.Node]): The ``env`` node, possibly absent.

        Returns:
            Dict[str, str]: The variables with a text value.

        Raises:
            SEPipelineReadUnparsableError: When ``env`` is not a mapping.
        """
        if node is None:
            return {}
        pairs = self._pairs(path, node, "mapping of variables")
        variables = {name: text for name, value in pairs if (text := self._scalar(value)) is not None}
        self.logger.debug("Read %d variables of %s.", len(variables), path)
        return variables

    def _read_job(self, path: str, job: str, node: yaml.Node, environment: Dict[str, str]) -> List[PipelineJob]:
        """Read the script lines of one job.

        Args:
            path (str): The relative path of the pipeline.
            job (str): The job key.
            node (yaml.Node): The job node.
            environment (Dict[str, str]): The global variables.

        Returns:
            List[PipelineJob]: One job per script item, in order, empty when the node holds no script.

        Raises:
            SEPipelineReadUnparsableError: When the script is not a list.
        """
        pairs = self._pairs(path, node, "job")
        script = self._entry(pairs, "script")
        if script is None:
            return []
        if not isinstance(script, yaml.SequenceNode):
            self._refuse(path, script, "list of script lines")
        merged = {**environment, **self._environment(path, self._entry(pairs, "variables"))}
        found: List[PipelineJob] = []
        for item in script.value:
            if not isinstance(item, yaml.ScalarNode):
                continue
            line = item.start_mark.line + (2 if item.style in ("|", ">") else 1)
            found.append(
                PipelineJob(
                    path=path,
                    job=job,
                    command=self.mask(str(item.value).strip(), merged),
                    line_start=line,
                )
            )
        self.logger.debug("Read %d script lines of the job %s of %s.", len(found), job, path)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_jobs(self, root: Path, path: str) -> List[PipelineJob]:
        """Read the pipeline as text and never run it.

        Args:
            root (Path): The project root.
            path (str): The relative POSIX path of the pipeline.

        Returns:
            List[PipelineJob]: One job per script line of each job, in the file's order.

        Raises:
            SEPipelineReadUnreadableError: When the file cannot be read.
            SEPipelineReadUnparsableError: When the file is no valid YAML or not a pipeline.
        """
        top = self._pairs(path, self._compose(root, path), "pipeline mapping")
        environment = self._environment(path, self._entry(top, "variables"))
        found: List[PipelineJob] = []
        for key, node in top:
            if key.startswith(".") or key in self.RESERVED or not isinstance(node, yaml.MappingNode):
                continue
            found.extend(self._read_job(path, key, node, environment))
        self.logger.info("Read %d script lines from the pipeline %s.", len(found), path)
        return found
