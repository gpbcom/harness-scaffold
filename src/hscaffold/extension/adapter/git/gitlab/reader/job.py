from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class PipelineJobReader:
    """Read the jobs and the status of a GitLab pipeline into checks and a workflow run.

    Attributes:
        SUCCESS_STATUSES (Tuple[str, ...]): The job statuses that count as a success.
        FAILURE_STATUSES (Tuple[str, ...]): The job statuses that count as a failure.
        TIME_KEYS (Tuple[str, ...]): The job keys that give the run time, the first set one winning.
        logger (Logger): The logger of the class.
    """

    SUCCESS_STATUSES: ClassVar[Tuple[str, ...]] = ("success",)
    FAILURE_STATUSES: ClassVar[Tuple[str, ...]] = ("failed", "canceled")
    TIME_KEYS: ClassVar[Tuple[str, ...]] = ("finished_at", "started_at", "created_at")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create one pipeline job reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _run_at(self, job: Dict[str, JsonValue]) -> Optional[datetime]:
        """Read the time of a job's run.

        Args:
            job (Dict[str, JsonValue]): The job.

        Returns:
            Optional[datetime]: The first set of the time keys, parsed, or ``None``.
        """
        for key in self.TIME_KEYS:
            value = job.get(key)
            if isinstance(value, str) and value:
                self.logger.debug("Read the run time of job %s from %s.", job.get("name"), key)
                return datetime.fromisoformat(value)
        self.logger.debug("Job %s has no run time.", job.get("name"))
        return None

    def _address(self, body: Dict[str, JsonValue]) -> Optional[str]:
        """Read the web address of a job or a pipeline.

        Args:
            body (Dict[str, JsonValue]): The job or the pipeline.

        Returns:
            Optional[str]: The address, or ``None``.
        """
        value = body.get("web_url")
        self.logger.debug("Read the address %s.", value)
        return value if isinstance(value, str) else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def to_check_state(self, status: str) -> CheckState:
        """Turn a GitLab status into a check state.

        Args:
            status (str): The GitLab job or pipeline status.

        Returns:
            CheckState: The state, ``PENDING`` for any status that is neither a success nor a failure.
        """
        if status in self.SUCCESS_STATUSES:
            return CheckState.SUCCESS
        if status in self.FAILURE_STATUSES:
            return CheckState.FAILURE
        self.logger.debug("Status %s counts as pending.", status)
        return CheckState.PENDING

    def to_checks(self, jobs: List[JsonValue]) -> List[CheckRun]:
        """Turn the jobs of one pipeline into checks, each judged by its latest run.

        Args:
            jobs (List[JsonValue]): The jobs of the pipeline.

        Returns:
            List[CheckRun]: One check per job name, sorted by name.
        """
        latest: Dict[str, Dict[str, JsonValue]] = {}
        for job in jobs:
            if not isinstance(job, dict):
                continue
            name = str(job["name"])
            kept = latest.get(name)
            job_id = job.get("id")
            kept_id = kept.get("id") if kept is not None else None
            if kept is None or not isinstance(kept_id, int) or (isinstance(job_id, int) and job_id > kept_id):
                latest[name] = job
        checks = [
            CheckRun(
                name=name,
                state=self.to_check_state(str(job["status"])),
                address=self._address(job),
                run_at=self._run_at(job),
            )
            for name, job in latest.items()
        ]
        self.logger.info("Read %d checks from %d jobs.", len(checks), len(jobs))
        return sorted(checks, key=lambda check: check.name)

    def to_run(self, pipeline: Dict[str, JsonValue], workflow: str) -> WorkflowRun:
        """Turn a pipeline into a workflow run.

        Args:
            pipeline (Dict[str, JsonValue]): The pipeline.
            workflow (str): The workflow the pipeline belongs to.

        Returns:
            WorkflowRun: The run.
        """
        run = WorkflowRun(
            id=str(pipeline["id"]),
            workflow=workflow,
            state=self.to_check_state(str(pipeline["status"])),
            address=self._address(pipeline),
        )
        self.logger.info("Read pipeline %s as a run of %s.", run.id, workflow)
        return run
