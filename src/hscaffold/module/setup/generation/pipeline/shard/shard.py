from __future__ import annotations

# Standard library imports
import json
import re
import shlex
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Pattern, Sequence, Tuple

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.pack.ci.step.step import CiStep


class ShardJobRender:
    """Render the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

    Attributes:
        SHARD_FOLDER (str): The folder of the shard parts, in the pipeline template's folder.
        JOB_PART (str): The part that holds one shard job.
        CHECK_PART (str): The part that holds the shard check.
        GROUP_PART (str): The part that gathers the shard jobs, for a host that has one.
        GATE_PART (str): The part that holds the automerge condition of one check, for a host that has one.
        RUNNER_FOLDER (str): The folder of the runner parts, in the shard folder.
        COLLECT_SUFFIX (str): The end of the name of a runner's collect part.
        RUN_SUFFIX (str): The end of the name of a runner's run part.
        SPLIT_STEP (str): The name of the step that is split.
        REPEATED_STEPS (Tuple[str, ...]): The names of the steps each shard job and the check repeat.
        REPORT_PREFIX (str): The start of the name of a report.
        LACK_OPERATION (str): The operation a host lacks when a pack cannot split its tests.
        RUNNER_PATTERN (Pattern[str]): An argument that may name a runner.
        logger (Logger): Logger instance.

    Notes:
        - A host differs only by the parts it has: the code has no branch on a host's name.
        - **No content of a file is logged**, only counts.
        - ``TemplateRenderer.fill`` raises for a placeholder with no value.
    """

    SHARD_FOLDER: ClassVar[str] = "shard"
    JOB_PART: ClassVar[str] = "job.yml"
    CHECK_PART: ClassVar[str] = "check.yml"
    GROUP_PART: ClassVar[str] = "group.yml"
    GATE_PART: ClassVar[str] = "gate.txt"
    RUNNER_FOLDER: ClassVar[str] = "runner"
    COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
    RUN_SUFFIX: ClassVar[str] = "-run.txt"
    SPLIT_STEP: ClassVar[str] = LanguageCommand.TEST.value
    REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (LanguageCommand.INSTALL.value,)
    REPORT_PREFIX: ClassVar[str] = "test-shard"
    LACK_OPERATION: ClassVar[str] = "test-shards"
    RUNNER_PATTERN: ClassVar[Pattern[str]] = re.compile(r"[a-z0-9][a-z0-9-]*")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the renderer.

        Args:
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _quoted(self, value: str) -> str:
        """Write a value as a YAML double-quoted scalar.

        Args:
            value (str): The value.

        Returns:
            str: The value in double quotes, escaped as JSON.
        """
        return json.dumps(value, ensure_ascii=False)

    def _filled(self, parts: Path, part: str, values: Dict[str, str]) -> str:
        """Fill one shard part and remove its trailing line feeds.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            part (str): The part's name, in the shard folder.
            values (Dict[str, str]): The value of each placeholder.

        Returns:
            str: The filled text.
        """
        self.logger.debug("Filling the shard part %s.", part)
        return TemplateRenderer().fill(parts / self.SHARD_FOLDER / part, values).rstrip("\n")

    def _values(
        self,
        config: HarnessConfig,
        parts: Path,
        job_id: str,
        image: str,
        steps: List[str],
        folder: str,
        step: CiStep,
        runner: str,
    ) -> Dict[str, str]:
        """Give the values of the placeholders the shard job and the check share.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            job_id (str): The id of the pack's job.
            image (str): The image, unquoted, empty when the host has none.
            steps (List[str]): The filled lines of the tool set-ups and the repeated steps.
            folder (str): The folder the test step runs in.
            step (CiStep): The test step.
            runner (str): The runner of the test step.

        Returns:
            Dict[str, str]: The image, the steps, the count, the collect command, the folder and the report.
        """
        command = {"command": shlex.join(step.arguments)}
        collect = f"{self.RUNNER_FOLDER}/{runner}{self.COLLECT_SUFFIX}"
        self.logger.debug("The test step runs the runner %s.", runner)
        return {
            "image": self._quoted(image),
            "steps": "\n".join(steps),
            "shards": str(self.count(config)),
            "collect": self._quoted(self._filled(parts, collect, command).strip()),
            "folder": self._quoted(folder),
            "report": self._quoted(self.report(job_id)),
        }

    ############################
    # Publicly Exposed Methods #
    ############################

    def count(self, config: HarnessConfig) -> int:
        """Give the number of parallel jobs the test step runs in.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            int: The value of ``git.test-shards``.
        """
        return config.git.test_shards

    def enabled(self, config: HarnessConfig) -> bool:
        """Tell whether the test step is split.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            bool: ``True`` when the count is above one.
        """
        return self.count(config) > 1

    def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]:
        """Find the step that is split.

        Args:
            steps (Sequence[CiStep]): The steps of a pack.

        Returns:
            Optional[CiStep]: The first step named ``test``, or ``None``.
        """
        return next((step for step in steps if step.name == self.SPLIT_STEP), None)

    def once(self, steps: Sequence[CiStep]) -> List[CiStep]:
        """Give the steps the pack's own job keeps.

        Args:
            steps (Sequence[CiStep]): The steps of a pack.

        Returns:
            List[CiStep]: The steps in order, without the test step.
        """
        test = self.test_step(steps)
        self.logger.debug("A test step was %s.", "not found" if test is None else "found")
        return [step for step in steps if step is not test]

    def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]:
        """Give the steps each shard job and the check run again.

        Args:
            steps (Sequence[CiStep]): The steps of a pack.

        Returns:
            List[CiStep]: The repeated steps, in order.
        """
        return [step for step in steps if step.name in self.REPEATED_STEPS]

    def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]:
        """Find the runner of the test step that the host has parts for.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            steps (Sequence[CiStep]): The steps of a pack.

        Returns:
            Optional[str]: The first argument that has a collect part and a run part, or ``None``.
        """
        test = self.test_step(steps)
        folder = parts / self.SHARD_FOLDER / self.RUNNER_FOLDER
        for argument in test.arguments if test else []:
            if (
                self.RUNNER_PATTERN.fullmatch(argument)
                and (folder / f"{argument}{self.COLLECT_SUFFIX}").is_file()
                and (folder / f"{argument}{self.RUN_SUFFIX}").is_file()
            ):
                self.logger.debug("Found the runner %s.", argument)
                return argument
        self.logger.debug("Found no runner.")
        return None

    def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]:
        """Give the ids of the shard jobs.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            job_id (str): The id of the pack's job.

        Returns:
            List[str]: One id per shard, numbered from one.
        """
        return [f"{job_id}-shard-{index}" for index in range(1, self.count(config) + 1)]

    def check_id(self, job_id: str) -> str:
        """Give the id of the shard check.

        Args:
            job_id (str): The id of the pack's job.

        Returns:
            str: The id of the check job.
        """
        return f"{job_id}-shards"

    def report(self, job_id: str) -> str:
        """Give the name of the report of the shards.

        Args:
            job_id (str): The id of the pack's job.

        Returns:
            str: The name of the report.
        """
        return f"{self.REPORT_PREFIX}-{job_id}"

    def jobs(
        self,
        config: HarnessConfig,
        parts: Path,
        job_id: str,
        name: str,
        image: str,
        steps: List[str],
        folder: str,
        step: CiStep,
        runner: str,
    ) -> List[str]:
        """Fill the shard jobs, gathered into one text when the host has a group part.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            job_id (str): The id of the pack's job.
            name (str): The display name of the pack.
            image (str): The image, unquoted, empty when the host has none.
            steps (List[str]): The filled lines of the tool set-ups and the repeated steps.
            folder (str): The folder the test step runs in.
            step (CiStep): The test step.
            runner (str): The runner of the test step.

        Returns:
            List[str]: The filled jobs, with no trailing line feed.
        """
        values = self._values(config, parts, job_id, image, steps, folder, step, runner)
        run = f"{self.RUNNER_FOLDER}/{runner}{self.RUN_SUFFIX}"
        values["run"] = self._quoted(self._filled(parts, run, {"command": shlex.join(step.arguments)}).strip())
        count = self.count(config)
        filled = [
            self._filled(
                parts,
                self.JOB_PART,
                {
                    **values,
                    "id": shard_id,
                    "name": self._quoted(f"{name} (shard {index} of {count})"),
                    "index": str(index),
                },
            )
            for index, shard_id in enumerate(self.job_ids(config, job_id), start=1)
        ]
        self.logger.info("Rendered %d shard jobs.", len(filled))
        if (parts / self.SHARD_FOLDER / self.GROUP_PART).is_file():
            self.logger.debug("The shard jobs are gathered into a group.")
            return [self._filled(parts, self.GROUP_PART, {"jobs": "\n".join(filled)})]
        self.logger.debug("The shard jobs have no group.")
        return filled

    def check(
        self,
        config: HarnessConfig,
        parts: Path,
        job_id: str,
        name: str,
        image: str,
        steps: List[str],
        folder: str,
        step: CiStep,
        runner: str,
    ) -> str:
        """Fill the shard check, which fails when a test ran in no shard or in two.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            job_id (str): The id of the pack's job.
            name (str): The display name of the pack.
            image (str): The image, unquoted, empty when the host has none.
            steps (List[str]): The filled lines of the tool set-ups and the repeated steps.
            folder (str): The folder the test step runs in.
            step (CiStep): The test step.
            runner (str): The runner of the test step.

        Returns:
            str: The filled job, with no trailing line feed.
        """
        values = self._values(config, parts, job_id, image, steps, folder, step, runner)
        values["id"] = self.check_id(job_id)
        values["name"] = self._quoted(f"{name} shards")
        values["needs"] = json.dumps(self.job_ids(config, job_id))
        filled = self._filled(parts, self.CHECK_PART, values)
        self.logger.info("Rendered the check of %d shards.", self.count(config))
        return filled

    def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str:
        """Fill the condition the automerge job puts on the shard checks.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            checks (List[str]): The ids of the check jobs.

        Returns:
            str: The condition, empty when there is no shard, no check or no gate part.
        """
        if not self.enabled(config) or not checks or not (parts / self.SHARD_FOLDER / self.GATE_PART).is_file():
            self.logger.debug("The automerge job has no shard gate.")
            return ""
        gate = "".join(self._filled(parts, self.GATE_PART, {"check": check}) for check in checks)
        self.logger.info("Rendered the shard gate of %d checks.", len(checks))
        return gate

    def lack(self, host: str, pack: str) -> Degradation:
        """Report that a host cannot split the tests of a pack.

        Args:
            host (str): The host's name.
            pack (str): The pack's display name.

        Returns:
            Degradation: What the host could not do and what happens instead.
        """
        self.logger.warning("The language pack %s cannot split its tests on %s.", pack, host)
        return Degradation(
            operation=self.LACK_OPERATION,
            reason=f"The language pack {pack} cannot split its tests on {host}.",
            instead="Its test step runs in one job.",
            off=False,
        )
