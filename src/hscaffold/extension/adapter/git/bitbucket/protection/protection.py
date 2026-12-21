from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, NoReturn, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.extension.adapter.git.protection import ProtectionReader
from hscaffold.model.extension.adapter.git.exception import SEPipelineReadUnparsableError
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob


class BitbucketProtectionReader(ProtectionReader):
    """Reads what Bitbucket enforces: the script lines of the steps of ``bitbucket-pipelines.yml``.

    Attributes:
        HOST_ID (ClassVar[str]): The registered id of the adapter.
        CI_PATHS (ClassVar[Tuple[str, ...]]): The glob patterns of the CI files.
        TOKEN_HINT (ClassVar[str]): The least-privilege token that reads branch protection.
        logger (Logger): Logger of the reader.

    Notes:
        - The pipeline is read as text and never run.
    """

    HOST_ID: ClassVar[str] = "bitbucket"
    CI_PATHS: ClassVar[Tuple[str, ...]] = ("bitbucket-pipelines.yml",)
    TOKEN_HINT: ClassVar[str] = "an access token with the scope repository:admin"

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

    def _read_step(self, path: str, job: str, node: yaml.Node) -> List[PipelineJob]:
        """Read the script lines of one ``step`` mapping.

        Args:
            path (str): The relative path of the pipeline.
            job (str): The dotted path of the pipeline.
            node (yaml.Node): The step node.

        Returns:
            List[PipelineJob]: One job per script item, in order.

        Raises:
            SEPipelineReadUnparsableError: When the step or its script is of a wrong shape.
        """
        pairs = self._pairs(path, node, "step")
        script = self._entry(pairs, "script")
        if script is None:
            return []
        if not isinstance(script, yaml.SequenceNode):
            self._refuse(path, script, "list of script lines")
        name = self._scalar(self._entry(pairs, "name"))
        found: List[PipelineJob] = []
        for item in script.value:
            if not isinstance(item, yaml.ScalarNode):
                continue
            line = item.start_mark.line + (2 if item.style in ("|", ">") else 1)
            found.append(
                PipelineJob(
                    path=path,
                    job=job,
                    step=name,
                    command=self.mask(str(item.value).strip(), {}),
                    line_start=line,
                )
            )
        self.logger.debug("Read %d script lines of a step of %s in %s.", len(found), job, path)
        return found

    def _read_items(self, path: str, job: str, node: yaml.Node) -> List[PipelineJob]:
        """Read the list of a pipeline: steps and parallel groups of steps.

        Args:
            path (str): The relative path of the pipeline.
            job (str): The dotted path of the pipeline.
            node (yaml.Node): The list node.

        Returns:
            List[PipelineJob]: The script lines of every step, in order.

        Raises:
            SEPipelineReadUnparsableError: When the node is not a list of mappings.
        """
        if not isinstance(node, yaml.SequenceNode):
            self._refuse(path, node, "list of steps")
        found: List[PipelineJob] = []
        for item in node.value:
            pairs = self._pairs(path, item, "step entry")
            step = self._entry(pairs, "step")
            if step is not None:
                found.extend(self._read_step(path, job, step))
            parallel = self._entry(pairs, "parallel")
            if isinstance(parallel, yaml.MappingNode):
                parallel = self._entry(self._pairs(path, parallel, "parallel group"), "steps")
            if parallel is not None:
                found.extend(self._read_items(path, job, parallel))
        self.logger.debug("Read %d script lines of the pipeline %s of %s.", len(found), job, path)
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
            List[PipelineJob]: One job per script line of each step, in the file's order.

        Raises:
            SEPipelineReadUnreadableError: When the file cannot be read.
            SEPipelineReadUnparsableError: When the file is no valid YAML or not a pipeline.
        """
        top = self._pairs(path, self._compose(root, path), "pipeline mapping")
        pipelines = self._entry(top, "pipelines")
        if pipelines is None:
            return []
        found: List[PipelineJob] = []
        for kind, node in self._pairs(path, pipelines, "mapping of pipelines"):
            if kind == "default":
                found.extend(self._read_items(path, kind, node))
                continue
            for name, items in self._pairs(path, node, "mapping of " + kind):
                found.extend(self._read_items(path, f"{kind}.{name}", items))
        self.logger.info("Read %d script lines from the pipeline %s.", len(found), path)
        return found
