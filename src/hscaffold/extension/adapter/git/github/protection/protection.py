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


class GitHubProtectionReader(ProtectionReader):
    """Reads what GitHub enforces: the commands of the workflows under ``.github/workflows``.

    Attributes:
        HOST_ID (ClassVar[str]): The registered id of the GitHub adapter.
        CI_PATHS (ClassVar[Tuple[str, ...]]): The glob patterns of the workflow files.
        TOKEN_HINT (ClassVar[str]): The least-privilege token that reads branch protection.
        LOCAL_PREFIX (ClassVar[str]): The start of a ``uses:`` value that names a file of the project.
        logger (Logger): Logger of the reader.

    Notes:
        - A workflow is read as text and never run.
        - The environment of the workflow, the job and the step is merged in that order to mask a command.
    """

    HOST_ID: ClassVar[str] = "github"
    CI_PATHS: ClassVar[Tuple[str, ...]] = (".github/workflows/*.yml", ".github/workflows/*.yaml")
    TOKEN_HINT: ClassVar[str] = (
        "a classic token with the scope repo, or a fine-grained token with the permissions "
        "Administration: read and Metadata: read"
    )
    LOCAL_PREFIX: ClassVar[str] = "./"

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
            path (str): The relative path of the workflow.
            node (yaml.Node): The node found.
            expected (str): What the node should have been.

        Raises:
            SEPipelineReadUnparsableError: Always, naming the path and the line.
        """
        line = node.start_mark.line + 1
        self.logger.error("The workflow %s holds no %s at line %d.", path, expected, line)
        raise SEPipelineReadUnparsableError(
            f"The workflow {path} holds no {expected} at line {line}.",
            "Write the workflow in the shape GitHub expects.",
        )

    def _pairs(self, path: str, node: yaml.Node, expected: str) -> List[Tuple[str, yaml.Node]]:
        """List the entries of a mapping node, in the order of the file.

        Args:
            path (str): The relative path of the workflow.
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

    def _lines(self, node: yaml.ScalarNode, command: str) -> Tuple[int, Optional[int]]:
        """Find the first and last line of a run value.

        Args:
            node (yaml.ScalarNode): The scalar node of the ``run`` value.
            command (str): The command, stripped.

        Returns:
            Tuple[int, Optional[int]]: The 1-based first line, and the last line when the value spans several.
        """
        first = node.start_mark.line + (2 if node.style in ("|", ">") else 1)
        last = node.end_mark.line + (0 if node.style in ("|", ">") else 1)
        if node.style == "|":
            last = first + command.count("\n")
        self.logger.debug("A run value spans the lines %d to %d.", first, last)
        return (first, last) if last > first else (first, None)

    def _call(self, path: str, job: str, step: Optional[str], node: yaml.ScalarNode) -> Optional[PipelineJob]:
        """Build the job of a local ``uses:`` value.

        Args:
            path (str): The relative path of the workflow.
            job (str): The job id.
            step (Optional[str]): The step name.
            node (yaml.ScalarNode): The ``uses`` value.

        Returns:
            Optional[PipelineJob]: The call, ``None`` when the action is not a file of the project.
        """
        uses = str(node.value).strip()
        if not uses.startswith(self.LOCAL_PREFIX):
            self.logger.debug("Skipped the remote action of the job %s.", job)
            return None
        return PipelineJob(
            path=path,
            job=job,
            step=step,
            command=uses,
            line_start=node.start_mark.line + 1,
            calls=uses[len(self.LOCAL_PREFIX) :],
        )

    def _read_step(self, path: str, job: str, node: yaml.Node, environment: Dict[str, str]) -> Optional[PipelineJob]:
        """Read one step of a job.

        Args:
            path (str): The relative path of the workflow.
            job (str): The job id.
            node (yaml.Node): The step node.
            environment (Dict[str, str]): The environment of the workflow and the job.

        Returns:
            Optional[PipelineJob]: The step's command or call, ``None`` when it has neither.

        Raises:
            SEPipelineReadUnparsableError: When the step is not a mapping.
        """
        pairs = self._pairs(path, node, "step")
        name = self._scalar(self._entry(pairs, "name"))
        run = self._entry(pairs, "run")
        if isinstance(run, yaml.ScalarNode):
            command = str(run.value).strip()
            merged = {**environment, **self._environment(path, self._entry(pairs, "env"))}
            first, last = self._lines(run, command)
            self.logger.debug("Read the command of the step %s of the job %s.", name, job)
            return PipelineJob(
                path=path,
                job=job,
                step=name,
                command=self.mask(command, merged),
                line_start=first,
                line_end=last,
            )
        uses = self._entry(pairs, "uses")
        if isinstance(uses, yaml.ScalarNode):
            return self._call(path, job, name, uses)
        self.logger.debug("The step %s of the job %s has no command.", name, job)
        return None

    def _read_job(self, path: str, job: str, node: yaml.Node, environment: Dict[str, str]) -> List[PipelineJob]:
        """Read one job of the workflow.

        Args:
            path (str): The relative path of the workflow.
            job (str): The job id.
            node (yaml.Node): The job node.
            environment (Dict[str, str]): The environment of the workflow.

        Returns:
            List[PipelineJob]: The commands and calls of the job, in order.

        Raises:
            SEPipelineReadUnparsableError: When the job or its steps are not of the expected shape.
        """
        pairs = self._pairs(path, node, "job")
        uses = self._entry(pairs, "uses")
        if isinstance(uses, yaml.ScalarNode):
            call = self._call(path, job, None, uses)
            return [call] if call else []
        steps = self._entry(pairs, "steps")
        if steps is None:
            return []
        if not isinstance(steps, yaml.SequenceNode):
            self._refuse(path, steps, "list of steps")
        merged = {**environment, **self._environment(path, self._entry(pairs, "env"))}
        found = [self._read_step(path, job, step, merged) for step in steps.value]
        self.logger.debug("Read %d commands of the job %s of %s.", len(found), job, path)
        return [item for item in found if item]

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_jobs(self, root: Path, path: str) -> List[PipelineJob]:
        """Read one workflow as text and never run it.

        Args:
            root (Path): The project root.
            path (str): The relative POSIX path of the workflow.

        Returns:
            List[PipelineJob]: One job per step that runs a command or calls a local file, in the file's order.

        Raises:
            SEPipelineReadUnreadableError: When the file cannot be read.
            SEPipelineReadUnparsableError: When the file is no valid YAML or not a workflow.
        """
        top = self._pairs(path, self._compose(root, path), "workflow mapping")
        environment = self._environment(path, self._entry(top, "env"))
        jobs = self._entry(top, "jobs")
        if jobs is None:
            return []
        found: List[PipelineJob] = []
        for job, node in self._pairs(path, jobs, "mapping of jobs"):
            found.extend(self._read_job(path, job, node, environment))
        self.logger.info("Read %d commands from the workflow %s.", len(found), path)
        return found
