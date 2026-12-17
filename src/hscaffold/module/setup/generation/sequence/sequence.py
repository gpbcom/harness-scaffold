from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.file.text.digest.digest import ContentDigest
from hscaffold.core.file.text.write import AtomicWrite
from hscaffold.model.module.setup.state.state import SetupState
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.sequence.exception import (
    SESetupSequenceConfigUnreadable,
    SESetupSequenceStepFailed,
)
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from hscaffold.module.setup.generation.step.run.factory.factory import StepRunFactory


class SetupSequence:
    """Run the steps of a setup in order, recording each one so that a stopped setup can resume.

    Attributes:
        CONFIG_FILE (str): The name of the configuration file whose hash the state keeps.
        project_root (Path): The project folder.
        factory (StepRunFactory): The factory that builds the run of each step.
        clock (Callable[[], datetime]): The source of the times recorded.
        state_file (SetupStateFile): The file that holds the state.
        atomic_write (AtomicWrite): The writer, used to remove leftover temporary files.
        digest (ContentDigest): The hasher of the configuration file.
        logger (Logger): The logger of the sequence.

    Notes:
        - **A step is recorded running before it starts, and done or skipped only after its run returned**.
        - Each step is run by its own ``StepRun``: ``factory.for_step(step, root).create()``, then ``execute``.
        - Only ``SEException`` is caught from the run: any other exception leaves the step running.
        - No file content is logged.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self,
        project_root: Path,
        factory: StepRunFactory,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create a sequence.

        Args:
            project_root (Path): The project folder.
            factory (StepRunFactory): The factory that builds the run of each step.
            clock (Optional[Callable[[], datetime]]): The source of times, the current UTC time by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.project_root = project_root
        self.factory = factory
        self.clock = clock if clock else self._now
        self.state_file = SetupStateFile()
        self.atomic_write = AtomicWrite()
        self.digest = ContentDigest()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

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

    async def _play_step(self, state: SetupState, step: SetupStep) -> SetupState:
        """Run one step and record its outcome.

        Args:
            state (SetupState): The current state.
            step (SetupStep): The step to run.

        Returns:
            SetupState: The state after the step.

        Raises:
            SESetupSequenceStepFailed: If the run of the step raises an ``SEException``.
        """
        self.logger.debug("Starting step %s.", step.id)
        self.atomic_write.remove_leftovers(self.project_root, step.files)
        running = step.as_pending().as_running(self.clock())
        state = self._record(state, running)
        run = self.factory.for_step(running, self.project_root).create()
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

    def config_hash(self) -> str:
        """Hash harness.yaml.

        Returns:
            str: The digest of the file, ``sha256:<hex>``.

        Raises:
            SESetupSequenceConfigUnreadable: If the file cannot be read.
        """
        path = self.project_root / self.CONFIG_FILE
        try:
            return self.digest.of_file(path)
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

    async def play(self, state: SetupState) -> SetupState:
        """Run the steps not done, in order.

        Args:
            state (SetupState): The state to continue from.

        Returns:
            SetupState: The final state.

        Raises:
            SESetupSequenceStepFailed: If a step fails.
        """
        for step in state.steps_to_run():
            state = await self._play_step(state, step)
        if state.is_complete():
            self.state_file.remove(self.project_root)
            self.logger.info("The setup is complete.")
        return state
