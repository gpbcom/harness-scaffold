from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.judge.enums import MissionOutcome
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.model.module.qa.runner.run.record.record import RunRecord
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.verdict.run.run import JudgeRun
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner
from hscaffold.module.qa.verdict.triage.agent.agent import TriageAgent


class JudgeRunFactory(RunnableFactory[JudgeRun]):
    """Factory that builds the judge run of one recorded run.

    Attributes:
        config (HarnessConfig): The validated ``harness.yaml``.
        record (RunRecord): The record of the run.
        folder (Path): The run folder.
        attempts (Sequence[ScriptAttempt]): The first attempt of each scenario.
        findings (Sequence[TriageCandidate]): The findings of the persona agents.
        scenarios (Sequence[QaScenario]): The scenarios of the release.
        personas (Sequence[QaPersona]): The personas of the project.
        manifest (ReleaseManifest): The manifest of the release.
        missions (Mapping[str, MissionOutcome]): The mission outcome by persona ID.
        runner (ScriptRunner): The runner that plays the scripts.
        workarounds (Sequence[str]): The persona IDs with workaround friction.
        flaky_history (Optional[Mapping[str, Sequence[bool]]]): By scenario ID, oldest first, ``True`` for flaky.
        agent (Optional[TriageAgent]): The triage agent, built by the run when ``None``.
        retries (Optional[int]): The replays of a failed script, the run's default when ``None``.
        known_ids (Optional[Sequence[str]]): The specification IDs that exist.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        config: HarnessConfig,
        record: RunRecord,
        folder: Path,
        attempts: Sequence[ScriptAttempt],
        findings: Sequence[TriageCandidate],
        scenarios: Sequence[QaScenario],
        personas: Sequence[QaPersona],
        manifest: ReleaseManifest,
        missions: Mapping[str, MissionOutcome],
        runner: ScriptRunner,
        workarounds: Sequence[str] = (),
        flaky_history: Optional[Mapping[str, Sequence[bool]]] = None,
        agent: Optional[TriageAgent] = None,
        retries: Optional[int] = None,
        known_ids: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            record (RunRecord): The record of the run.
            folder (Path): The run folder.
            attempts (Sequence[ScriptAttempt]): The first attempt of each scenario.
            findings (Sequence[TriageCandidate]): The findings of the persona agents.
            scenarios (Sequence[QaScenario]): The scenarios of the release.
            personas (Sequence[QaPersona]): The personas of the project.
            manifest (ReleaseManifest): The manifest of the release.
            missions (Mapping[str, MissionOutcome]): The mission outcome by persona ID.
            runner (ScriptRunner): The runner that plays the scripts.
            workarounds (Sequence[str]): The persona IDs with workaround friction.
            flaky_history (Optional[Mapping[str, Sequence[bool]]]): By scenario ID, oldest first, ``True`` for flaky.
            agent (Optional[TriageAgent]): The triage agent, built by the run by default.
            retries (Optional[int]): The replays of a failed script, the run's default when ``None``.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.config = config
        self.record = record
        self.folder = folder
        self.attempts = attempts
        self.findings = findings
        self.scenarios = scenarios
        self.personas = personas
        self.manifest = manifest
        self.missions = missions
        self.runner = runner
        self.workarounds = workarounds
        self.flaky_history = flaky_history
        self.agent = agent
        self.retries = retries
        self.known_ids = known_ids
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> JudgeRun:
        """Build a new judge run.

        Returns:
            JudgeRun: A new run with the same arguments, not yet initialised.
        """
        self.logger.debug("Creating the judge run of %s.", self.record.run_id)
        return JudgeRun(
            self.config,
            self.record,
            self.folder,
            self.attempts,
            self.findings,
            self.scenarios,
            self.personas,
            self.manifest,
            self.missions,
            self.runner,
            workarounds=self.workarounds,
            flaky_history=self.flaky_history,
            agent=self.agent,
            retries=self.retries,
            known_ids=self.known_ids,
        )
