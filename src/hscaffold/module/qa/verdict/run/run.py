from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.qa.enums import PersonaVerdict, ReleaseStatus
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.judge.enums import FindingSource, MissionOutcome, RerunOutcome
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome
from hscaffold.model.module.qa.judge.rerun.rerun import ScriptRerun
from hscaffold.model.module.qa.persona.enums import PersonaStatus
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.model.module.qa.runner.enums import RunStatus
from hscaffold.model.module.qa.runner.run.record.record import RunRecord
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts
from hscaffold.model.module.qa.verdict.entry.entry import PersonaVerdictEntry
from hscaffold.model.module.qa.verdict.result.result import ScriptResult
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.verdict.exception import SEVerdictInputMissing, SEVerdictRestoreFailed
from hscaffold.module.qa.verdict.quarantine.quarantine import ScriptQuarantine
from hscaffold.module.qa.verdict.rerun.rerun import ScriptRerunner
from hscaffold.module.qa.verdict.rule.persona.persona import PersonaVerdictRule
from hscaffold.module.qa.verdict.rule.release.release import ReleaseStatusRule
from hscaffold.module.qa.verdict.rule.tally.tally import VerdictTally
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner
from hscaffold.module.qa.verdict.store.store import VerdictStore
from hscaffold.module.qa.verdict.triage.agent.agent import TriageAgent
from hscaffold.module.qa.verdict.triage.triage import TriageStep


class JudgeRun(AsyncRunnable):
    """Judge one recorded run of the fleet from end to end (UC-F8-04).

    Attributes:
        config (HarnessConfig): The validated ``harness.yaml``.
        record (RunRecord): The record of the run.
        folder (Path): The run folder, where ``verdicts.json`` is written.
        attempts (List[ScriptAttempt]): The first attempt of each scenario, as played by the run.
        findings (List[TriageCandidate]): The findings of the persona agents.
        scenarios (List[QaScenario]): The scenarios of the release.
        personas (List[QaPersona]): The personas of the project.
        manifest (ReleaseManifest): The manifest of the release.
        missions (Dict[str, MissionOutcome]): The mission outcome by persona ID.
        runner (ScriptRunner): The runner that restores the environment and plays a script.
        workarounds (List[str]): The persona IDs with workaround friction.
        flaky_history (Dict[str, List[bool]]): By scenario ID, oldest first, ``True`` meaning flaky in that run.
        agent (Optional[TriageAgent]): The triage agent, built on ``folder`` by ``initialize`` when ``None``.
        retries (Optional[int]): The number of replays of a failed script, the re-runner's default when ``None``.
        known_ids (Optional[List[str]]): The specification IDs that exist, unchecked when ``None``.
        rerunner (Optional[ScriptRerunner]): The re-runner, set by ``initialize``.
        quarantine (Optional[ScriptQuarantine]): The quarantine rule, set by ``initialize``.
        step (Optional[TriageStep]): The triage step, set by ``initialize``.
        persona_rule (Optional[PersonaVerdictRule]): The persona verdict rule, set by ``initialize``.
        release_rule (Optional[ReleaseStatusRule]): The release status rule, set by ``initialize``.
        tally (Optional[VerdictTally]): The tally, set by ``initialize``.
        store (Optional[VerdictStore]): The verdict file, set by ``initialize``.
        verdict (Optional[RunVerdict]): The verdict, ``None`` before ``run``.
        outcomes (List[TriageOutcome]): The triage outcomes, set by ``run``.
        results (List[ScriptResult]): The result of each script, set by ``run``.
        path (Optional[Path]): The ``verdicts.json`` written, set by ``run``.
        logger (Logger): Logger instance.

    Notes:
        - The run never changes its inputs, and the same inputs give the same file.
        - **A record aborted by the environment or the isolation, or a runner that cannot restore, aborts the judging.**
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
        """Create the run.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            record (RunRecord): The record of the run.
            folder (Path): The run folder.
            attempts (Sequence[ScriptAttempt]): The first attempt of each scenario.
            findings (Sequence[TriageCandidate]): The findings of the persona agents, with source ``AGENT``.
            scenarios (Sequence[QaScenario]): The scenarios of the release.
            personas (Sequence[QaPersona]): The personas of the project.
            manifest (ReleaseManifest): The manifest of the release.
            missions (Mapping[str, MissionOutcome]): The mission outcome by persona ID.
            runner (ScriptRunner): The runner that plays the scripts.
            workarounds (Sequence[str]): The persona IDs with workaround friction.
            flaky_history (Optional[Mapping[str, Sequence[bool]]]): By scenario ID, oldest first, ``True`` for flaky.
            agent (Optional[TriageAgent]): The triage agent, built on ``folder`` by default.
            retries (Optional[int]): The replays of a failed script, the re-runner's default when ``None``.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.config = config
        self.record = record
        self.folder = folder
        self.attempts = list(attempts)
        self.findings = list(findings)
        self.scenarios = list(scenarios)
        self.personas = list(personas)
        self.manifest = manifest
        self.missions = dict(missions)
        self.runner = runner
        self.workarounds = list(workarounds)
        self.flaky_history: Dict[str, List[bool]] = {key: list(value) for key, value in (flaky_history or {}).items()}
        self.agent = agent
        self.retries = retries
        self.known_ids = list(known_ids) if known_ids is not None else None
        self.rerunner: Optional[ScriptRerunner] = None
        self.quarantine: Optional[ScriptQuarantine] = None
        self.step: Optional[TriageStep] = None
        self.persona_rule: Optional[PersonaVerdictRule] = None
        self.release_rule: Optional[ReleaseStatusRule] = None
        self.tally: Optional[VerdictTally] = None
        self.store: Optional[VerdictStore] = None
        self.verdict: Optional[RunVerdict] = None
        self.outcomes: List[TriageOutcome] = []
        self.results: List[ScriptResult] = []
        self.path: Optional[Path] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _scenarios_by_id(self) -> Dict[str, QaScenario]:
        """Index the scenarios by ID.

        Returns:
            Dict[str, QaScenario]: The scenarios.
        """
        return {scenario.id: scenario for scenario in self.scenarios}

    def _ordered(self) -> List[ScriptAttempt]:
        """Take the attempts in scenario order.

        Returns:
            List[ScriptAttempt]: The attempts, sorted by scenario ID.
        """
        return sorted(self.attempts, key=lambda attempt: attempt.scenario)

    def _candidate(self, scenario: QaScenario, rerun: ScriptRerun) -> TriageCandidate:
        """Build the candidate of a failed script.

        Args:
            scenario (QaScenario): The scenario that failed.
            rerun (ScriptRerun): Its re-run.

        Returns:
            TriageCandidate: The candidate, from the script.
        """
        return TriageCandidate(
            id=scenario.id,
            source=FindingSource.SCRIPT,
            persona=scenario.persona,
            scenario=scenario.id,
            spec_refs=list(scenario.spec_refs),
            severity=scenario.severity_if_failed,
            reproduced=rerun.outcome in (RerunOutcome.REAL_FAILURE, RerunOutcome.INTERMITTENT),
            intermittent=rerun.outcome is RerunOutcome.INTERMITTENT,
            evidence=list(rerun.result.evidence),
        )

    def _aborted(self) -> RunVerdict:
        """Build the verdict of an aborted judging, from the attempts as played.

        Returns:
            RunVerdict: The verdict, with no persona verdict, no count and the status ``ABORTED``.
        """
        assert self.rerunner is not None
        assert self.tally is not None
        self.outcomes = []
        self.results = sorted(
            (self.rerunner.result([attempt]) for attempt in self._ordered()), key=lambda result: result.id
        )
        self.logger.debug("Built the aborted verdict of %d scripts.", len(self.results))
        return RunVerdict(
            run_id=self.record.run_id,
            run_key=self.record.run_key,
            script_results=self.results,
            persona_verdicts=[],
            provisional=[],
            release_status=ReleaseStatus.ABORTED,
            degraded=self.record.degraded,
            counts=FindingCounts(),
            coverage=self.tally.coverage(self.scenarios, self.manifest),
        )

    def _counts(self, outcomes: Sequence[TriageOutcome]) -> FindingCounts:
        """Arrange the counts of the outcomes as the verdict file writes them.

        Args:
            outcomes (Sequence[TriageOutcome]): The triage outcomes.

        Returns:
            FindingCounts: The counts, by kind then by rating.
        """
        assert self.tally is not None
        counts: Dict[str, Dict[str, int]] = {}
        for item in self.tally.counts(outcomes):
            counts.setdefault(item.kind.value, {})[item.rating] = item.count
        self.logger.debug("Arranged the counts of %d kinds of finding.", len(counts))
        return FindingCounts.model_validate(counts)

    async def _replay(self) -> Tuple[List[ScriptResult], List[TriageCandidate]]:
        """Re-run the failed scripts and reproduce the agent findings.

        Returns:
            Tuple[List[ScriptResult], List[TriageCandidate]]: The results and the candidates, in order.

        Raises:
            SEVerdictRestoreFailed: If the runner cannot restore the environment.
        """
        assert self.rerunner is not None
        assert self.quarantine is not None
        by_id = self._scenarios_by_id()
        results: List[ScriptResult] = []
        candidates: List[TriageCandidate] = []
        reruns = 0
        for attempt in self._ordered():
            if attempt.passed:
                results.append(self.rerunner.result([attempt]))
                continue
            rerun = await self.rerunner.rerun(attempt)
            reruns += 1
            results.append(rerun.result)
            if self.quarantine.quarantined(self.flaky_history.get(attempt.scenario, [])):
                self.logger.info("The script %s is quarantined: no candidate.", attempt.scenario)
                continue
            candidates.append(self._candidate(by_id[attempt.scenario], rerun))
        for finding in self.findings:
            if finding.scenario is None:
                candidates.append(finding)
                continue
            reproduction = await self.rerunner.reproduce(finding.scenario)
            reruns += 1
            reproduced = reproduction is not None and reproduction.outcome in (
                RerunOutcome.REAL_FAILURE,
                RerunOutcome.INTERMITTENT,
            )
            intermittent = reproduction is not None and reproduction.outcome is RerunOutcome.INTERMITTENT
            candidates.append(finding.model_copy(update={"reproduced": reproduced, "intermittent": intermittent}))
        self.logger.info("Re-ran %d scripts: %d candidates.", reruns, len(candidates))
        return results, candidates

    async def _judge(self) -> RunVerdict:
        """Judge the run in full: re-runs, triage, persona verdicts and release status.

        Returns:
            RunVerdict: The verdict.

        Raises:
            SEVerdictInputMissing: If an applicable persona has no mission outcome.
            SEVerdictRestoreFailed: If the runner cannot restore the environment.
        """
        assert self.step is not None
        assert self.persona_rule is not None
        assert self.release_rule is not None
        assert self.tally is not None
        results, candidates = await self._replay()
        outcomes = await self.step.triage(self.config, candidates, self.manifest.delivers, self.known_ids)
        verdicts: Dict[str, PersonaVerdict] = {}
        for persona in sorted(self.personas, key=lambda item: item.id):
            verdicts[persona.id] = self.persona_rule.verdict(
                persona, self.manifest, self.missions.get(persona.id), persona.id in self.workarounds, outcomes
            )
        provisional = sorted(persona.id for persona in self.personas if persona.status is not PersonaStatus.APPROVED)
        status = self.release_rule.status(verdicts, outcomes, self.record.degraded, aborted=False)
        self.results = sorted(results, key=lambda result: result.id)
        self.outcomes = outcomes
        self.logger.info("The release status is %s.", status.value)
        return RunVerdict(
            run_id=self.record.run_id,
            run_key=self.record.run_key,
            script_results=self.results,
            persona_verdicts=[PersonaVerdictEntry(persona_id=key, verdict=value) for key, value in verdicts.items()],
            provisional=provisional,
            release_status=status,
            degraded=self.record.degraded,
            counts=self._counts(outcomes),
            coverage=self.tally.coverage(self.scenarios, self.manifest),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Build the collaborators and check the attempts.

        Raises:
            SEVerdictInputMissing: If an attempt names a scenario missing from the scenarios.
        """
        known = self._scenarios_by_id()
        for attempt in self.attempts:
            if attempt.scenario not in known:
                self.logger.error("The attempt names the scenario %s, which is missing.", attempt.scenario)
                raise SEVerdictInputMissing(
                    f"Missing scenario {attempt.scenario!r} of an attempt.",  # noqa: E501
                    "Give every attempt a scenario of the release.",
                )
        self.rerunner = ScriptRerunner(self.runner, self.retries)
        self.quarantine = ScriptQuarantine()
        self.step = TriageStep(self.agent if self.agent else TriageAgent(self.folder))
        self.persona_rule = PersonaVerdictRule()
        self.release_rule = ReleaseStatusRule()
        self.tally = VerdictTally()
        self.store = VerdictStore()
        self.logger.debug("Initialised the judging of the run %s.", self.record.run_id)

    async def run(self) -> None:
        """Judge the run and write ``verdicts.json``.

        Raises:
            SEVerdictInputMissing: If an applicable persona has no mission outcome.
            SEVerdictToolMissing: If no AI tool can run the triage agent.
            SEVerdictUnwritable: If the verdict file cannot be written.
        """
        assert self.store is not None
        if self.record.status in (RunStatus.ABORTED_ENV, RunStatus.ABORTED_ISOLATION):
            self.logger.warning("The run %s is %s: the judging is aborted.", self.record.run_id, self.record.status)
            verdict = self._aborted()
        else:
            try:
                verdict = await self._judge()
            except SEVerdictRestoreFailed:
                self.logger.warning("The environment cannot be restored: the judging is aborted.")
                verdict = self._aborted()
        self.verdict = verdict
        self.path = self.store.write(self.folder, verdict)
        self.logger.info("Judged the run %s: %s.", self.record.run_id, verdict.release_status.value)

    async def close(self) -> None:
        """Release nothing, as the run holds no resource, and stay safe after a failed ``initialize``."""
        self.logger.debug("Closed the judge run.")
