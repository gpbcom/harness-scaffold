from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.qa.scenario.agent.agent import ScenarioCompilerAgent
from hscaffold.module.qa.scenario.run.run import ScenarioCompileRun


class ScenarioCompileRunFactory(RunnableFactory[ScenarioCompileRun]):
    """Factory that builds the scenario compile run of one release.

    Attributes:
        config (HarnessConfig): The validated ``harness.yaml``.
        spec_folder (Path): The folder of the specifications of the release.
        manifest (Path): The manifest of the release.
        personas_folder (Path): The folder of the persona files.
        scenarios_folder (Path): The folder the scenarios are written to.
        previous_manifest (Optional[Path]): The manifest of the previous release.
        previous_spec_folder (Optional[Path]): The specifications of the previous release.
        agent (Optional[ScenarioCompilerAgent]): The compiler agent, built by the run when ``None``.
        failure_limit_pct (Optional[int]): The compile-failed limit in percent, the default of the run when ``None``.
        logger (Logger): Logger instance.
    """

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
        """Create the factory.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            spec_folder (Path): The folder of the specifications of the release.
            manifest (Path): The manifest of the release.
            personas_folder (Path): The folder of the persona files.
            scenarios_folder (Path): The folder the scenarios are written to.
            previous_manifest (Optional[Path]): The manifest of the previous release.
            previous_spec_folder (Optional[Path]): The specifications of the previous release.
            agent (Optional[ScenarioCompilerAgent]): The compiler agent, built by the run by default.
            failure_limit_pct (Optional[int]): The compile-failed limit in percent, the run's default when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.config = config
        self.spec_folder = spec_folder
        self.manifest = manifest
        self.personas_folder = personas_folder
        self.scenarios_folder = scenarios_folder
        self.previous_manifest = previous_manifest
        self.previous_spec_folder = previous_spec_folder
        self.agent = agent
        self.failure_limit_pct = failure_limit_pct
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ScenarioCompileRun:
        """Build a new scenario compile run.

        Returns:
            ScenarioCompileRun: A new run with the same arguments, not yet initialised.
        """
        self.logger.debug("Creating the scenario compile run of %s.", self.manifest.name)
        return ScenarioCompileRun(
            self.config,
            self.spec_folder,
            self.manifest,
            self.personas_folder,
            self.scenarios_folder,
            previous_manifest=self.previous_manifest,
            previous_spec_folder=self.previous_spec_folder,
            agent=self.agent,
            failure_limit_pct=self.failure_limit_pct,
        )
