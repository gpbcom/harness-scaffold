"""The head-to-head run: every contender through the same steps on both samples (REQ-T11-06)."""

from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from tests.e2e.benchmark.agent.usage import UsageLog
from tests.e2e.benchmark.catalog.catalog import HeadToHeadCatalog
from tests.e2e.benchmark.contender.command import PlannedCommand
from tests.e2e.benchmark.contender.contender import ContenderPlan
from tests.e2e.benchmark.measure.ambiguity.ambiguity import AmbiguityCount
from tests.e2e.benchmark.measure.defect.defect import DefectCount
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.measure.minute import PersonMinutes
from tests.e2e.benchmark.probe.probe import ProbeRunner
from tests.e2e.benchmark.sample.sample import SampleProject
from tests.e2e.benchmark.step.result import MeasuredStep
from tests.e2e.benchmark.step.step import StepRunner


class HeadToHead:
    """The orchestration of the head-to-head, one set of measures for each plan and sample.

    Attributes:
        VERSION_TIMEOUT_S (ClassVar[int]): The time the version command may run, in seconds.
        UNKNOWN_VERSION (ClassVar[str]): The version recorded when the version command fails.
        SEARCHED_CHECKS (ClassVar[Tuple[str, ...]]): The checks read from the outputs when no probe proves them.
        catalog (HeadToHeadCatalog): The catalogue of the head-to-head.
        plans (Sequence[ContenderPlan]): The plans of the contenders that run.
        work (Path): The folder the samples are copied under.
        environment (Dict[str, str]): The environment of every command.
        engine (Path): The ``hscaffold`` script installed from the built wheel.
        minutes (PersonMinutes): The person's minutes.
        usage (UsageLog): The usage log the agent's wrapper appends to.
        samples (Sequence[SampleProject]): The sample projects.
    """

    VERSION_TIMEOUT_S: ClassVar[int] = 600
    UNKNOWN_VERSION: ClassVar[str] = "unknown"
    SEARCHED_CHECKS: ClassVar[Tuple[str, ...]] = ("contradictions", "terminology-drift", "corpus-meaning")

    def __init__(
        self,
        catalog: HeadToHeadCatalog,
        plans: Sequence[ContenderPlan],
        work: Path,
        environment: Dict[str, str],
        engine: Path,
        minutes: PersonMinutes,
        usage: UsageLog,
        samples: Optional[Sequence[SampleProject]] = None,
    ) -> None:
        """Keep what the run is made of.

        Args:
            catalog (HeadToHeadCatalog): The catalogue of the head-to-head.
            plans (Sequence[ContenderPlan]): The plans of the contenders that run.
            work (Path): The folder the samples are copied under.
            environment (Dict[str, str]): The environment of every command.
            engine (Path): The ``hscaffold`` script installed from the built wheel.
            minutes (PersonMinutes): The person's minutes.
            usage (UsageLog): The usage log the agent's wrapper appends to.
            samples (Optional[Sequence[SampleProject]]): The samples, those of the catalogue when not given.
        """
        self.catalog = catalog
        self.plans = plans
        self.work = work.absolute()
        self.environment = environment
        self.engine = engine.absolute()
        self.minutes = minutes
        self.usage = usage
        self.samples = [SampleProject(name) for name in catalog.samples()] if samples is None else samples

    ############################
    # Internal Helpers Methods #
    ############################

    def _placeholders(self, plan: ContenderPlan, sample: SampleProject, project: Path) -> Dict[str, str]:
        """Give the value of each placeholder of a plan's commands.

        Args:
            plan (ContenderPlan): The plan.
            sample (SampleProject): The sample.
            project (Path): The folder of the sample's copy.

        Returns:
            Dict[str, str]: The values, by placeholder name.
        """
        return {
            "version": plan.version,
            "project": str(project),
            "engine": str(self.engine),
            "sample": sample.name,
            "brief": str(project / SampleProject.BRIEF),
            "plan": str(plan.folder.absolute()),
        }

    def _version(self, plan: ContenderPlan, runner: StepRunner, project: Path) -> str:
        """Ask a contender for the version that actually runs.

        Args:
            plan (ContenderPlan): The plan.
            runner (StepRunner): The runner that replaces the placeholders.
            project (Path): The folder the command runs in.

        Returns:
            str: The last non-empty line of the standard output, ``UNKNOWN_VERSION`` when the command fails.

        Raises:
            ValueError: When a placeholder has no value.
        """
        command = PlannedCommand("version", "command", plan.version_command(), 0)
        try:
            completed = subprocess.run(
                runner.arguments(command),
                cwd=project,
                env=self.environment,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
                timeout=self.VERSION_TIMEOUT_S,
            )
        except (subprocess.TimeoutExpired, OSError):
            return self.UNKNOWN_VERSION
        lines = [line.strip() for line in completed.stdout.splitlines() if line.strip()]
        return lines[-1] if completed.returncode == 0 and lines else self.UNKNOWN_VERSION

    def _steps(
        self, plan: ContenderPlan, sample: SampleProject, runner: StepRunner, project: Path
    ) -> List[MeasuredStep]:
        """Run every step of the catalogue in order, whatever each one answers.

        Args:
            plan (ContenderPlan): The plan.
            sample (SampleProject): The sample.
            runner (StepRunner): The runner of the commands.
            project (Path): The folder of the sample's copy.

        Returns:
            List[MeasuredStep]: One measured step for each command.

        Raises:
            ValueError: When a placeholder has no value, or a usage line cannot be read.
        """
        return [
            runner.run(plan.contender, sample.name, command, project)
            for step in self.catalog.steps()
            for command in plan.step_commands(step, sample.name)
        ]

    def _measures(
        self, plan: ContenderPlan, sample: SampleProject, steps: Sequence[MeasuredStep], project: Path
    ) -> Dict[str, float]:
        """Give every measure of the catalogue for one plan and sample.

        Args:
            plan (ContenderPlan): The plan.
            sample (SampleProject): The sample.
            steps (Sequence[MeasuredStep]): The measured steps.
            project (Path): The project after the last step.

        Returns:
            Dict[str, float]: The measures, by name.
        """
        interventions = sum(step.interventions for step in steps)
        acceptance = DefectCount(sample.acceptance(), self.environment)
        found = AmbiguityCount(sample.seeded()).found(self._joined(steps))
        return {
            "tokens": float(sum(step.input_tokens + step.output_tokens for step in steps)),
            "cost-usd": sum((step.cost_usd for step in steps), 0.0),
            "time-s": sum((step.time_s for step in steps), 0.0),
            "person-minutes": self.minutes.minutes(plan.contender, sample.name, interventions),
            "defects-after-merge": float(acceptance.count(project, project.parent / "acceptance")),
            "ambiguities-found": float(len(found)),
        }

    def _joined(self, steps: Sequence[MeasuredStep]) -> str:
        """Join the outputs of the steps.

        Args:
            steps (Sequence[MeasuredStep]): The measured steps.

        Returns:
            str: Every output, one after the other on new lines.
        """
        return "\n".join(step.output for step in steps)

    def _checks(
        self,
        plan: ContenderPlan,
        sample: SampleProject,
        steps: Sequence[MeasuredStep],
        values: Dict[str, str],
        project: Path,
    ) -> Dict[str, float]:
        """Give every check of the catalogue for one plan and sample.

        Args:
            plan (ContenderPlan): The plan.
            sample (SampleProject): The sample.
            steps (Sequence[MeasuredStep]): The measured steps.
            values (Dict[str, str]): The value of each placeholder.
            project (Path): The project after the last step.

        Returns:
            Dict[str, float]: The checks, by name: the probe's value, else the items the outputs name, else 0.0.

        Raises:
            ValueError: When a placeholder of a probe has no value.
        """
        probes = plan.probes()
        runner = ProbeRunner(self.environment, values)
        named = AmbiguityCount(sample.seeded()).by_kind(self._joined(steps))
        checks: Dict[str, float] = {}
        for check in self.catalog.checks():
            if check in probes:
                checks[check] = runner.value(probes[check], project)
            else:
                checks[check] = float(named[check]) if check in self.SEARCHED_CHECKS else 0.0
        return checks

    def _measure(self, plan: ContenderPlan, sample: SampleProject) -> ContenderMeasures:
        """Take one contender through every step on one sample and measure it.

        Args:
            plan (ContenderPlan): The plan.
            sample (SampleProject): The sample.

        Returns:
            ContenderMeasures: The measures of the pair.

        Raises:
            ValueError: If the plan does not match the catalogue, or a placeholder has no value.
        """
        plan.check(self.catalog.steps(), self.catalog.samples())
        project = sample.copy(self.work / plan.contender / sample.name / "project")
        values = self._placeholders(plan, sample, project)
        runner = StepRunner(self.environment, values, self.usage)
        version = self._version(plan, runner, project)
        steps = self._steps(plan, sample, runner, project)
        measured = self._measures(plan, sample, steps, project)
        measured.update(self._checks(plan, sample, steps, values, project))
        return ContenderMeasures(plan.contender, sample.name, version, measured, steps)

    ############################
    # Publicly Exposed Methods #
    ############################

    def run(self) -> List[ContenderMeasures]:
        """Run every plan on every sample.

        Returns:
            List[ContenderMeasures]: One for each plan and sample, plans in order, then samples in order.

        Raises:
            ValueError: If a plan does not match the catalogue, or a placeholder has no value.
        """
        return [self._measure(plan, sample) for plan in self.plans for sample in self.samples]
