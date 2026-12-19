from __future__ import annotations

# Standard library imports
import time
from logging import Logger, getLogger
from typing import Callable, ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.check.verification.exception import SESetupVerificationProblems
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.sequence.exception import SESetupSequenceStepFailed
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer
from hscaffold.module.setup.generation.step.run.performed.factory.factory import PerformedStepFactory


class SetupGeneration:
    """The generation ``hscaffold init`` runs once the summary is confirmed, up to its done screen.

    Attributes:
        COMMAND (ClassVar[str]): The command that shows the screens.
        CONFIG_FILE (ClassVar[str]): The configuration file read from the project, which a replay reads again.
        MANIFEST_FOLDER (ClassVar[str]): The folder of the manifest of the managed files.
        REPLAY_PURPOSE (ClassVar[str]): What the replay file is for.
        MANIFEST_PURPOSE (ClassVar[str]): What the manifest folder is for.
        COMMIT_STEP (ClassVar[str]): The commit advice, which the tool never runs.
        COMMIT_PURPOSE (ClassVar[str]): What the commit advice means.
        CREDENTIALS_STEP (ClassVar[str]): The step that sets the credentials.
        DOCTOR_STEP (ClassVar[str]): The command that checks the installation.
        DOCTOR_PURPOSE (ClassVar[str]): What the check command is for.
        roots (ScopeRoots): The project and home folders.
        engine_version (str): The version of the engine that generates the files.
        packs (PackSet): The language packs.
        lookup (AdapterLookup): The adapters.
        console (TerminalConsole): The writer of the screens.
        clock (Callable[[], float]): Gives the time in seconds.
        logger (Logger): The logger of the generation.

    Notes:
        - ``harness.yaml`` is read first: without it, nothing is written or printed (BR-F1-01).
        - The done screen (S-F1-05) is the result, the key files, the problems and the next steps.
        - ``KeyboardInterrupt`` is never caught, so that the setup state stays for a resume.
    """

    COMMAND: ClassVar[str] = "init"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    MANIFEST_FOLDER: ClassVar[str] = ".hscaffold/"
    REPLAY_PURPOSE: ClassVar[str] = "your answers: replay them with `hscaffold init --config harness.yaml`"
    MANIFEST_PURPOSE: ClassVar[str] = "the manifest of the managed files"
    COMMIT_STEP: ClassVar[str] = 'git add -A && git commit -m "Set up the harness"'
    COMMIT_PURPOSE: ClassVar[str] = "the first commit is yours"
    CREDENTIALS_STEP: ClassVar[str] = "Set the credentials your adapters need: see the manual, Credentials."
    DOCTOR_STEP: ClassVar[str] = "hscaffold doctor"
    DOCTOR_PURPOSE: ClassVar[str] = "check the installation at any time"

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: Optional[str] = None,
        packs: Optional[PackSet] = None,
        lookup: Optional[AdapterLookup] = None,
        console: Optional[TerminalConsole] = None,
        clock: Optional[Callable[[], float]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the generation.

        Args:
            roots (ScopeRoots): The project and home folders.
            engine_version (Optional[str]): The engine version, the installed one when ``None``.
            packs (Optional[PackSet]): The language packs, ``PackSet()`` when ``None``.
            lookup (Optional[AdapterLookup]): The adapters, ``AdapterLookup()`` when ``None``.
            console (Optional[TerminalConsole]): The writer, ``TerminalConsole()`` when ``None``.
            clock (Optional[Callable[[], float]]): The time source, ``time.monotonic`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.roots = roots
        self.engine_version = engine_version if engine_version else PackageVersion().read()
        self.packs = packs if packs else PackSet()
        self.lookup = lookup if lookup else AdapterLookup()
        self.console = console if console else TerminalConsole()
        self.clock = clock if clock else time.monotonic
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _result_line(self, written: int, seconds: float, skipped: int, healthy: bool) -> str:
        """Build the result line.

        Args:
            written (int): The number of files written.
            seconds (float): The duration of the setup, in seconds.
            skipped (int): The number of steps skipped.
            healthy (bool): Whether the check found no problem.

        Returns:
            str: The result line.
        """
        noun = "step" if skipped == 1 else "steps"
        verdict = "healthy" if healthy else "with problems"
        self.logger.debug("Built the result line for %d skipped %s.", skipped, noun)
        return f"{written} files written in {seconds:.1f} s, {skipped} {noun} skipped. `hscaffold doctor`: {verdict}."

    def _next_steps(self, commands: Sequence[Tuple[str, str]]) -> List[Tuple[str, str]]:
        """List the next steps, in order.

        Args:
            commands (Sequence[Tuple[str, str]]): The commands of the chosen toolchains, with their purposes.

        Returns:
            List[Tuple[str, str]]: Each step with its purpose, empty when it has none.
        """
        self.logger.debug("Listing the next steps after %d commands.", len(commands))
        return [
            (f"cd {self.roots.project}", ""),
            *commands,
            (self.COMMIT_STEP, self.COMMIT_PURPOSE),
            (self.CREDENTIALS_STEP, ""),
            (self.DOCTOR_STEP, self.DOCTOR_PURPOSE),
        ]

    ############################
    # Publicly Exposed Methods #
    ############################

    def next_commands(self, config: HarnessConfig) -> List[Tuple[str, str]]:
        """List the install-and-test command of each pack, with its purpose.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[Tuple[str, str]]: The command and its purpose, a pack lacking ``install`` or ``test`` left out.
        """
        rows: List[Tuple[str, str]] = []
        for pack in self.packs.packs(config):
            commands = {item.name: item for item in pack.commands(self.packs.toolchain(config, pack))}
            install = commands.get("install")
            test = commands.get("test")
            if install is None or test is None:
                self.logger.debug("Pack %s has no install and test commands.", pack.describe().name)
                continue
            line = " ".join(install.arguments) + " && " + " ".join(test.arguments)
            rows.append((line, f"check the {pack.describe().name} skeleton"))
        return rows

    def key_files(self, config: HarnessConfig) -> List[Tuple[str, str]]:
        """List the key files and folders of each AI tool.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[Tuple[str, str]]: The names and the purpose, one row per AI tool.
        """
        rows: List[Tuple[str, str]] = []
        for entry in config.ai_tools:
            scope = entry.scope
            adapters = self.lookup.ai_tools(config, scope, None)
            adapter = next(item for item in adapters if entry.id.value == item.ID)
            names = [spec.path for spec in adapter.files(config, scope) if spec.kind == FileKind.INSTRUCTIONS]
            names.extend(f"{folder}/" for folder in adapter.tool_folders(scope))
            rows.append((", ".join(names), f"the harness of {adapter.DISPLAY_NAME} ({scope.value} scope)"))
        self.logger.debug("Listed the key files of %d AI tools.", len(rows))
        return rows

    def show_done(
        self,
        project: str,
        written: int,
        seconds: float,
        skipped: Sequence[Tuple[str, str]],
        files: Sequence[Tuple[str, str]],
        commands: Sequence[Tuple[str, str]],
        problems: Sequence[Tuple[str, str]],
    ) -> ExitCode:
        """Print the done screen (S-F1-05).

        Args:
            project (str): The name of the project.
            written (int): The number of files written.
            seconds (float): The duration of the setup, in seconds.
            skipped (Sequence[Tuple[str, str]]): The title and the reason of each step skipped.
            files (Sequence[Tuple[str, str]]): The names and the purpose of each key file.
            commands (Sequence[Tuple[str, str]]): The command and the purpose of each next step of the toolchains.
            problems (Sequence[Tuple[str, str]]): The problems with their fixes, a fix being empty when there is none.

        Returns:
            ExitCode: ``SUCCESS`` when there is no problem, else ``FAILURE``.
        """
        healthy = not problems
        title = f"Setup finished: {project}" if healthy else f"Setup finished with problems: {project}"
        self.console.header(self.COMMAND, "Done and next steps")
        self.console.line(LineKind.DONE if healthy else LineKind.FAILED, title)
        self.console.write(self._result_line(written, seconds, len(skipped), healthy))
        self.console.text("Files", ThemeRole.ACCENT)
        rows = [(self.CONFIG_FILE, self.REPLAY_PURPOSE), (self.MANIFEST_FOLDER, self.MANIFEST_PURPOSE), *files]
        self.console.table(rows, ("File", "What it is for"))
        if skipped:
            self.console.text("Skipped", ThemeRole.ACCENT)
            for step, reason in skipped:
                self.console.line(LineKind.SKIPPED, f"{step}: {reason}.")
        if problems:
            self.console.text("Problems", ThemeRole.ACCENT)
            for problem, fix in problems:
                self.console.line(LineKind.FAILED, problem)
                if fix:
                    self.console.line(LineKind.NEXT_STEP, fix)
        self.console.text("Next steps", ThemeRole.ACCENT)
        for number, (step, purpose) in enumerate(self._next_steps(commands), start=1):
            self.console.write(f"{number}. {step}: {purpose}" if purpose else f"{number}. {step}")
        self.logger.info(
            "Showed the done screen of %s with %d skipped steps and %d problems.", project, len(skipped), len(problems)
        )
        return ExitCode.SUCCESS if healthy else ExitCode.FAILURE

    def finish(
        self,
        config: HarnessConfig,
        performer: StepPerformer,
        started: float,
        problems: Sequence[Tuple[str, str]],
    ) -> ExitCode:
        """Show the done screen of a generation, fresh or resumed.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            performer (StepPerformer): The performer that ran the steps.
            started (float): The time the generation started, from ``clock``.
            problems (Sequence[Tuple[str, str]]): The problems the verification found.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when there are problems.
        """
        skipped = list(performer.skipped)
        if config.project_management.tool != ProjectManagementTool.NONE:
            skipped.append((config.project_management.tool.value, StepPerformer.ADAPTER_UNAVAILABLE))
        for lack in self.packs.lacks(config):
            skipped.append((f"{lack.pack} {lack.command}", f"no command is declared, {lack.replacement}"))
        code = self.show_done(
            project=config.project.name,
            written=performer.written,
            seconds=self.clock() - started,
            skipped=skipped,
            files=self.key_files(config),
            commands=self.next_commands(config),
            problems=list(problems),
        )
        self.logger.debug("Showed the done screen of %s.", config.project.name)
        return code

    async def generate(self) -> ExitCode:
        """Generate the project and show the done screen.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when the verification found problems.

        Raises:
            SEHarnessFileMissing: When ``harness.yaml`` is missing, before anything is written.
            SESetupSequenceStepFailed: When a step failed for another reason than verification problems.
        """
        config = HarnessConfigFile().load(self.roots.project / self.CONFIG_FILE)
        sequence = SetupSequence(self.roots.project, self.packs, self.lookup)
        steps = sequence.steps(config)
        start = self.clock()
        self.console.header(self.COMMAND, f"Generating {config.project.name}")
        tracker = ProgressTracker(self.console, len(steps), self.clock)
        performer = StepPerformer(config, self.roots, self.engine_version, tracker, self.packs, self.lookup)
        try:
            await sequence.play(sequence.begin(steps, self.engine_version), PerformedStepFactory(performer))
        except SESetupSequenceStepFailed as error:
            if not isinstance(error.__cause__, SESetupVerificationProblems):
                self.logger.error("A setup step failed: %s.", type(error).__name__)
                raise
            self.logger.warning("The verification found problems.")
        problems: List[Tuple[str, str]] = []
        if performer.diagnostic is not None:
            problems = performer.verification.problems(performer.diagnostic)
        code = self.finish(config, performer, start, problems)
        self.logger.info("Generated the project %s.", config.project.name)
        return code
