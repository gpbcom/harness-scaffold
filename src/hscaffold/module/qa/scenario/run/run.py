from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.module.qa.enums import ContractName, FindingKind
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.release.delta.delta import ReleaseDelta
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.model.module.qa.scenario.ambiguity.ambiguity import ScenarioAmbiguity
from hscaffold.model.module.qa.scenario.answer.answer import ScenarioAnswer
from hscaffold.model.module.qa.scenario.compilation.compilation import ScenarioCompilation
from hscaffold.model.module.qa.scenario.finding.finding import ScenarioFinding
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid
from hscaffold.module.qa.scenario.agent.agent import ScenarioCompilerAgent
from hscaffold.module.qa.scenario.check.check import ScenarioCheck
from hscaffold.module.qa.scenario.delta.delta import ReleaseDeltaBuilder
from hscaffold.module.qa.scenario.exception import (
    SEScenarioAnswerInvalid,
    SEScenarioCompileFailed,
    SEScenarioRefused,
)
from hscaffold.module.qa.scenario.persona.persona import ScenarioPersonas
from hscaffold.module.qa.scenario.source.source import SpecSource
from hscaffold.module.qa.scenario.store.store import ScenarioStore


class ScenarioCompileRun(AsyncRunnable):
    """Compile the scenarios of one release (UC-F8-02).

    Attributes:
        RETRIES (ClassVar[int]): The times an item is asked again after a refused answer.
        FAILURE_LIMIT_PCT (ClassVar[int]): The default share of compile-failed items that fails the run, in percent.
        ID_FORMAT (ClassVar[str]): The format of a scenario ID.
        config (HarnessConfig): The validated ``harness.yaml``.
        spec_folder (Path): The folder of the specifications of the release.
        manifest_path (Path): The manifest of the release.
        personas_folder (Path): The folder of the persona files.
        previous_manifest_path (Optional[Path]): The manifest of the previous release.
        previous_spec_folder (Optional[Path]): The specifications of the previous release.
        agent (ScenarioCompilerAgent): The compiler agent.
        failure_limit_pct (int): The share of compile-failed items above which the run fails, in percent.
        store (ScenarioStore): The scenario files.
        check (ScenarioCheck): The check each scenario goes through.
        current (Optional[ReleaseManifest]): The manifest of the release, set by ``initialize``.
        previous (Optional[ReleaseManifest]): The manifest of the previous release, if any.
        delta (Optional[ReleaseDelta]): The delta of the release, set by ``initialize``.
        personas (List[QaPersona]): The personas of the project.
        known_ids (List[str]): The specification IDs that exist.
        texts (Dict[str, str]): The specification texts of the items to compile, by ID.
        scenarios (List[QaScenario]): The scenarios written.
        compilation (Optional[ScenarioCompilation]): The result, set by ``run``.
        logger (Logger): Logger instance.

    Notes:
        - Agents run in parallel, at most ``max_agents`` at once, and every output is ordered by ID.
        - **No specification text, prompt or answer is ever logged.**
    """

    RETRIES: ClassVar[int] = 2
    FAILURE_LIMIT_PCT: ClassVar[int] = 20
    ID_FORMAT: ClassVar[str] = "SC-{release}-{spec_id}-{number:02d}"

    def __init__(
        self,
        config: HarnessConfig,
        spec_folder: Path,
        manifest: Path,
        personas_folder: Path,
        scenarios_folder: Path,
        previous_manifest: Optional[Path] = None,
        previous_spec_folder: Optional[Path] = None,
        agent: Optional[ScenarioCompilerAgent] = None,
        failure_limit_pct: Optional[int] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            spec_folder (Path): The folder of the specifications of the release.
            manifest (Path): The manifest of the release.
            personas_folder (Path): The folder of the persona files.
            scenarios_folder (Path): The folder the scenarios are written to.
            previous_manifest (Optional[Path]): The manifest of the previous release, none for the first.
            previous_spec_folder (Optional[Path]): The specifications of the previous release.
            agent (Optional[ScenarioCompilerAgent]): The compiler agent, built on ``spec_folder`` by default.
            failure_limit_pct (Optional[int]): The compile-failed limit in percent, ``FAILURE_LIMIT_PCT`` by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.config = config
        self.spec_folder = spec_folder
        self.manifest_path = manifest
        self.personas_folder = personas_folder
        self.previous_manifest_path = previous_manifest
        self.previous_spec_folder = previous_spec_folder
        self.agent = agent if agent else ScenarioCompilerAgent(spec_folder)
        self.failure_limit_pct = self.FAILURE_LIMIT_PCT if failure_limit_pct is None else failure_limit_pct
        self.store = ScenarioStore(scenarios_folder)
        self.check = ScenarioCheck()
        self.current: Optional[ReleaseManifest] = None
        self.previous: Optional[ReleaseManifest] = None
        self.delta: Optional[ReleaseDelta] = None
        self.personas: List[QaPersona] = []
        self.known_ids: List[str] = []
        self.texts: Dict[str, str] = {}
        self.scenarios: List[QaScenario] = []
        self.compilation: Optional[ScenarioCompilation] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _manifest(self, path: Path) -> ReleaseManifest:
        """Read and validate one release manifest.

        Args:
            path (Path): The manifest file.

        Returns:
            ReleaseManifest: The manifest.

        Raises:
            SEQaContractInvalid: If the file is no release manifest.
        """
        loaded = FleetContract(ContractName.RELEASE_MANIFEST).read(path, self.known_ids)
        if not isinstance(loaded, ReleaseManifest):
            self.logger.error("The file %s is not a release manifest.", path.name)
            raise SEQaContractInvalid(
                f"Invalid release manifest: {path.name}.",
                "Must be a release manifest.",
            )
        return loaded

    def _mappings(self, answer: ScenarioAnswer, spec_id: str) -> List[Dict[str, JsonValue]]:
        """Build the scenario mappings of an answer, the positive then the negative of each rule.

        Args:
            answer (ScenarioAnswer): The answer of the agent.
            spec_id (str): The specification the answer is for.

        Returns:
            List[Dict[str, JsonValue]]: The mappings, numbered from 01, with the engine's own fields set.
        """
        assert self.current is not None
        mappings: List[Dict[str, JsonValue]] = []
        for rule in sorted(answer.rules, key=lambda item: item.rule):
            for source in (rule.positive, rule.negative):
                if source is None:
                    continue
                data: Dict[str, JsonValue] = {entry.key: entry.value for entry in source}
                data["id"] = self.ID_FORMAT.format(
                    release=self.current.release, spec_id=spec_id, number=len(mappings) + 1
                )
                data["release"] = self.current.release
                data["status"] = "draft"
                data.pop("script", None)
                if answer.ambiguity is not None:
                    data["ambiguity"] = answer.ambiguity.model_dump(mode="json", by_alias=True)
                else:
                    data.pop("ambiguity", None)
                mappings.append(data)
        self.logger.debug("Built %d scenario mappings for %s.", len(mappings), spec_id)
        return mappings

    def _checked(self, answer: ScenarioAnswer, spec_id: str, offered: List[QaPersona]) -> List[QaScenario]:
        """Check every scenario of an answer.

        Args:
            answer (ScenarioAnswer): The answer of the agent.
            spec_id (str): The specification the answer is for.
            offered (List[QaPersona]): The personas offered to the agent.

        Returns:
            List[QaScenario]: The valid scenarios, in order.

        Raises:
            SEQaContractInvalid: If a scenario is refused by its contract.
            SEScenarioRefused: If a scenario fails the engine's own checks.
        """
        assert self.current is not None
        slugs = [persona.id for persona in offered]
        checked: List[QaScenario] = []
        for data in self._mappings(answer, spec_id):
            source = str(data["id"])
            checked.append(self.check.check(data, source, spec_id, self.current.delivers, slugs))
        self.logger.debug("Checked %d scenarios for %s.", len(checked), spec_id)
        return checked

    def _kept(self) -> List[str]:
        """List the accepted scenarios of the previous release whose specifications did not change.

        Returns:
            List[str]: The IDs, sorted, empty for a first release.
        """
        if self.previous is None or self.delta is None:
            return []
        unchanged = set(self.delta.unchanged)
        kept = [
            scenario.id
            for scenario in self.store.read(self.previous.release, self.known_ids)
            if scenario.status.value == "accepted" and set(scenario.spec_refs) <= unchanged
        ]
        self.logger.info("Kept %d accepted scenarios of the release %s.", len(kept), self.previous.release)
        return sorted(kept)

    async def _compile_item(
        self, gate: asyncio.Semaphore, spec_id: str
    ) -> Tuple[List[QaScenario], Optional[ScenarioAmbiguity]]:
        """Ask the agent about one item, again after a refused answer, and check what it gave.

        Args:
            gate (asyncio.Semaphore): The semaphore that bounds the agents running at once.
            spec_id (str): The specification ID of the item.

        Returns:
            Tuple[List[QaScenario], Optional[ScenarioAmbiguity]]: The valid scenarios and the ambiguity, or an empty
                list and ``None`` when the item is compile-failed.
        """
        assert self.current is not None
        offered = ScenarioPersonas(self.personas_folder).for_item(self.personas, spec_id)
        async with gate:
            for attempt in range(self.RETRIES + 1):
                try:
                    answer = await self.agent.ask(
                        self.config, self.current.release, spec_id, self.texts.get(spec_id, ""), offered
                    )
                    return self._checked(answer, spec_id, offered), answer.ambiguity
                except (SEScenarioAnswerInvalid, SEQaContractInvalid, SEScenarioRefused) as error:
                    self.logger.warning(
                        "The answer for %s was refused at attempt %d: %s.", spec_id, attempt + 1, type(error).__name__
                    )
        self.logger.warning("The item %s is compile-failed.", spec_id)
        return [], None

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Read the specifications, the manifests and the personas, and compute the delta.

        Raises:
            SEQaContractInvalid: If a manifest or a persona is refused.
            SEQaContractUnreadable: If a file cannot be read.
            SEScenarioSpecUnreadable: If a specification folder cannot be read.
            SEScenarioPersonaMissing: If the personas folder is missing or empty.
        """
        self.known_ids = SpecSource(self.spec_folder).known_ids()
        self.current = self._manifest(self.manifest_path)
        self.previous = self._manifest(self.previous_manifest_path) if self.previous_manifest_path else None
        self.personas = ScenarioPersonas(self.personas_folder).read(self.known_ids)
        wanted = sorted(set(self.current.delivers) | (set(self.previous.delivers) if self.previous else set()))
        current_texts = {item.spec_id: item.text for item in SpecSource(self.spec_folder).texts(wanted)}
        previous = SpecSource(self.previous_spec_folder).texts(wanted) if self.previous_spec_folder else []
        previous_texts = {item.spec_id: item.text for item in previous}
        self.delta = ReleaseDeltaBuilder().build(self.current, self.previous, current_texts, previous_texts)
        self.texts = {spec_id: current_texts[spec_id] for spec_id in self.delta.to_compile if spec_id in current_texts}
        self.logger.info("Initialised the compile of the release %s.", self.current.release)

    async def run(self) -> None:
        """Compile the items of the delta, write the valid scenarios and check the failure limit.

        Raises:
            SEScenarioCompileFailed: If the compile-failed share passed the limit.
            SEScenarioToolMissing: If no AI tool can run the agents.
            SEScenarioUnwritable: If a scenario file cannot be written.
        """
        assert self.current is not None
        assert self.delta is not None
        orchestrator = self.config.orchestrator if self.config.orchestrator else OrchestratorConfig()
        gate = asyncio.Semaphore(orchestrator.max_agents)
        ids = self.delta.to_compile
        results = await asyncio.gather(*(self._compile_item(gate, spec_id) for spec_id in ids))
        failed: List[str] = []
        findings: List[ScenarioFinding] = []
        valid: List[QaScenario] = []
        for spec_id, (scenarios, ambiguity) in zip(ids, results, strict=True):
            if not scenarios and ambiguity is None:
                failed.append(spec_id)
                continue
            valid.extend(scenarios)
            if ambiguity is not None:
                findings.append(
                    ScenarioFinding(
                        kind=FindingKind.AMBIGUITY,
                        spec_id=spec_id,
                        scenarios=[scenario.id for scenario in scenarios],
                        question=ambiguity.question,
                    )
                )
        valid.sort(key=lambda item: item.id)
        for scenario in valid:
            self.store.write(scenario)
        self.scenarios = valid
        self.compilation = ScenarioCompilation(
            release=self.current.release,
            attempted=len(ids),
            written=[scenario.id for scenario in valid],
            kept=self._kept(),
            failed=failed,
            not_yet_delivered=self.delta.not_yet_delivered,
            findings=findings,
        )
        self.logger.info("Compiled %d items: %d scenarios written, %d failed.", len(ids), len(valid), len(failed))
        if self.compilation.failure_pct > self.failure_limit_pct:
            self.logger.error("The compile-failed share is %.1f percent.", self.compilation.failure_pct)
            raise SEScenarioCompileFailed(
                f"Compile failed for {len(failed)} of {len(ids)} items: {', '.join(failed)}.",
                f"Must stay at or below {self.failure_limit_pct} percent, so run the command again.",
            )

    async def close(self) -> None:
        """Release nothing, as the run holds no resource, and stay safe after a failed ``initialize``."""
        self.logger.debug("Closed the scenario compile run.")
