from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.file.text.text import TextFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.module.setup.state.state import SetupState
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from hscaffold.module.setup.generation.sequence.exception import (
    SESetupSequenceConfigUnreadable,
    SESetupSequenceStepFailed,
)
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from hscaffold.module.setup.generation.step.run.factory.factory import StepRunFactory


class SetupSequence:
    """The steps of a setup: planned from ``harness.yaml``, run in order and recorded, so that a stopped setup resumes.

    Attributes:
        CONFIG_FILE (str): The name of the configuration file whose hash the state keeps.
        GIT_INIT_TITLE (ClassVar[str]): The title of the repository step.
        VERIFY_TITLE (ClassVar[str]): The title of the last step.
        MODULE_NAMES (ClassVar[Tuple[str, ...]]): The modules that have a step, in order.
        project_root (Path): The project folder.
        packs (PackSet): The language packs of the configuration.
        lookup (AdapterLookup): The AI tool adapters of the configuration.
        clock (Callable[[], datetime]): The source of the times recorded.
        state_file (SetupStateFile): The file that holds the state.
        text_file (TextFile): Removes the leftover temporary files and hashes the configuration file.
        logger (Logger): The logger of the sequence.

    Notes:
        - **Planning writes nothing**, and the project-management tool has no step: the done screen lists it.
        - **A step is recorded running before it starts, and done or skipped only after its run returned**.
        - Each step is run by its own ``StepRun``: ``factory.for_step(step, root).create()``, then ``execute``.
        - Only ``SEException`` is caught from the run: any other exception leaves the step running.
        - No file content is logged.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    GIT_INIT_TITLE: ClassVar[str] = "Git repository"
    VERIFY_TITLE: ClassVar[str] = "Verify"
    MODULE_NAMES: ClassVar[Tuple[str, ...]] = ("tickets", "specs", "board", "rules", "qa")

    def __init__(
        self,
        project_root: Path,
        packs: Optional[PackSet] = None,
        lookup: Optional[AdapterLookup] = None,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create a sequence.

        Args:
            project_root (Path): The project folder.
            packs (Optional[PackSet]): The language packs, a default set when ``None``.
            lookup (Optional[AdapterLookup]): The AI tool adapters, a default lookup when ``None``.
            clock (Optional[Callable[[], datetime]]): The source of times, the current UTC time by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.project_root = project_root
        self.packs = packs if packs else PackSet()
        self.lookup = lookup if lookup else AdapterLookup()
        self.clock = clock if clock else self._now
        self.state_file = SetupStateFile()
        self.text_file = TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _row(self, step_id: str, title: str, files: List[str]) -> Dict[str, JsonValue]:
        """Build the data of one pending step, not yet numbered.

        Args:
            step_id (str): The id of the step.
            title (str): The title of the step.
            files (List[str]): The files the step will write.

        Returns:
            Dict[str, JsonValue]: The data, with its order set to ``0``.
        """
        return {"id": step_id, "title": title, "order": 0, "state": "pending", "files": list(files)}

    def _pack_files(self, config: HarnessConfig, pack: LanguagePack) -> List[SkeletonFile]:
        """List the skeleton files of the toolchain the configuration selects, as the render step writes them.

        Args:
            config (HarnessConfig): The configuration.
            pack (LanguagePack): The pack.

        Returns:
            List[SkeletonFile]: The files of the selected toolchain, the default skeleton when none is selected.
        """
        pack_id = pack.describe().id
        folders = self.packs.folders(config, pack)
        selected = [tc for entry_id, tc in self.packs.entries(config) if entry_id == pack_id and tc]
        by_toolchain = getattr(pack, "toolchain_skeleton", None)
        if selected and callable(by_toolchain):
            self.logger.debug("Planning the toolchain %s of %s.", selected[0], pack_id)
            files: List[SkeletonFile] = by_toolchain(config, folders, selected[0])
            return files
        return pack.skeleton(config, folders)

    def _skeleton_rows(self, config: HarnessConfig) -> List[Dict[str, JsonValue]]:
        """Build the data of the skeleton steps.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[Dict[str, JsonValue]]: One row per language pack.
        """
        rows: List[Dict[str, JsonValue]] = []
        for pack in self.packs.packs(config):
            description = pack.describe()
            files = self._pack_files(config, pack)
            targets = sorted({file.target_path for file in files})
            rows.append(self._row(f"skeleton:{description.id}", f"{description.name} skeleton", targets))
        self.logger.debug("Planned %d skeleton steps.", len(rows))
        return rows

    def _module_rows(self, config: HarnessConfig) -> List[Dict[str, JsonValue]]:
        """Build the data of the module steps.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[Dict[str, JsonValue]]: One row per module switched on.
        """
        rows = [
            self._row(f"module:{name}", f"Module: {name}", [])
            for name in self.MODULE_NAMES
            if getattr(config.modules, name)
        ]
        self.logger.debug("Planned %d module steps.", len(rows))
        return rows

    def _harness_row(self, config: HarnessConfig, entry: AiToolConfig) -> Dict[str, JsonValue]:
        """Build the data of the step of one AI tool.

        Args:
            config (HarnessConfig): The configuration.
            entry (AiToolConfig): The tool and its scope.

        Returns:
            Dict[str, JsonValue]: The row, with no file when no adapter has the tool's id.
        """
        scope = entry.scope.value
        for adapter in self.lookup.ai_tools(config, entry.scope, None):
            if entry.id.value == adapter.ID:
                paths = sorted({spec.path for spec in adapter.files(config, entry.scope)})
                self.logger.debug("Planned the %s step with %d files.", entry.id.value, len(paths))
                return self._row(f"harness:{entry.id.value}:{scope}", f"{adapter.DISPLAY_NAME} ({scope})", paths)
        self.logger.warning("No adapter has the id %s at scope %s.", entry.id.value, scope)
        return self._row(f"harness:{entry.id.value}:{scope}", f"{entry.id.value} ({scope})", [])

    def _now(self) -> datetime:
        """Give the current UTC time.

        Returns:
            datetime: The current time.
        """
        return datetime.now(UTC)

    def _record(self, state: SetupState, step: SetupStep) -> SetupState:
        """Replace a step in the state and save it.

        Args:
            state (SetupState): The current state.
            step (SetupStep): The step as it now is.

        Returns:
            SetupState: The new state, saved.
        """
        updated = state.with_step(step)
        self.state_file.save(updated, self.project_root)
        self.logger.info("Recorded step %s as %s.", step.id, step.state.value)
        return updated

    async def _play_step(self, state: SetupState, step: SetupStep, factory: StepRunFactory) -> SetupState:
        """Run one step and record its outcome.

        Args:
            state (SetupState): The current state.
            step (SetupStep): The step to run.
            factory (StepRunFactory): The factory that builds the run of the step.

        Returns:
            SetupState: The state after the step.

        Raises:
            SESetupSequenceStepFailed: If the run of the step raises an ``SEException``.
        """
        self.logger.debug("Starting step %s.", step.id)
        self.text_file.remove_leftovers(self.project_root, step.files)
        running = step.as_pending().as_running(self.clock())
        state = self._record(state, running)
        run = factory.for_step(running, self.project_root).create()
        try:
            await run.execute()
        except SEException as error:
            state = self._record(state, running.as_failed(self.clock(), error.cause))
            self.logger.error("Step %s failed: %s.", step.id, type(error).__name__)
            raise SESetupSequenceStepFailed(
                f"Step {step.order}, {step.title}, failed: {error.cause}",
                error.action,
            ) from error
        if run.reason is None:
            return self._record(state, running.as_done(self.clock()))
        return self._record(state, running.as_skipped(self.clock(), run.reason))

    ############################
    # Publicly Exposed Methods #
    ############################

    def steps(self, config: HarnessConfig) -> List[SetupStep]:
        """Plan the steps of the generation, all pending, and write nothing.

        Args:
            config (HarnessConfig): The validated configuration.

        Returns:
            List[SetupStep]: The steps in the order of the use case, numbered from 1.
        """
        host = config.git.host.value
        rows: List[Dict[str, JsonValue]] = [self._row("git-init", self.GIT_INIT_TITLE, [])]
        rows.extend(self._skeleton_rows(config))
        rows.extend(self._module_rows(config))
        rows.extend(self._harness_row(config, entry) for entry in config.ai_tools)
        rows.append(self._row(f"ci:{host}", f"CI for {host}", PipelineRender(self.lookup, self.packs).paths(config)))
        rows.append(self._row("verify", self.VERIFY_TITLE, []))
        steps: List[SetupStep] = []
        for order, row in enumerate(rows, start=1):
            row["order"] = order
            steps.append(SetupStep.model_validate(row))
        self.logger.info("Planned %d steps.", len(steps))
        return steps

    def config_hash(self) -> str:
        """Hash harness.yaml.

        Returns:
            str: The digest of the file, ``sha256:<hex>``.

        Raises:
            SESetupSequenceConfigUnreadable: If the file cannot be read.
        """
        path = self.project_root / self.CONFIG_FILE
        try:
            return self.text_file.digest_of(path)
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SESetupSequenceConfigUnreadable(
                f"Cannot read {path}.",
                "Check that the file exists and that you may read it.",
            ) from error

    def begin(self, steps: Sequence[SetupStep], engine_version: str) -> SetupState:
        """Create the setup state and save it.

        Args:
            steps (Sequence[SetupStep]): The steps of the setup.
            engine_version (str): The version of the engine.

        Returns:
            SetupState: The state saved.
        """
        state = SetupState.model_validate(
            {"config-hash": self.config_hash(), "engine-version": engine_version, "steps": list(steps)}
        )
        self.state_file.save(state, self.project_root)
        self.logger.info("Began a setup of %d steps.", len(state.steps))
        return state

    async def play(self, state: SetupState, factory: StepRunFactory) -> SetupState:
        """Run the steps not done, in order.

        Args:
            state (SetupState): The state to continue from.
            factory (StepRunFactory): The factory that builds the run of each step.

        Returns:
            SetupState: The final state.

        Raises:
            SESetupSequenceStepFailed: If a step fails.
        """
        for step in state.steps_to_run():
            state = await self._play_step(state, step, factory)
        if state.is_complete():
            self.state_file.remove(self.project_root)
            self.logger.info("The setup is complete.")
        return state
