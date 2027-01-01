from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, TypeVar

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileUnwritable
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.extension.adapter.ai.output import AgentOutputReader
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigCredential
from hscaffold.model.core.config.language.exception import SELanguageConfigUnknownToolchain
from hscaffold.model.core.config.language.toolchain.toolchain import PackToolchains
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.setup.summary.clash.clash import SummaryClash
from hscaffold.model.module.setup.summary.enums import SummaryChoice, SummaryGroupKind, SummaryStep
from hscaffold.model.module.setup.summary.file.group.group import SummaryFileGroup
from hscaffold.model.module.setup.summary.summary import SetupSummary
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from hscaffold.module.setup.init.replay.exception import SESetupReplayClashError

ReaderT = TypeVar("ReaderT", bound=AgentOutputReader)


class SummaryFlow(TerminalView[SetupSummary]):
    """The summary of what the setup will write (S-F1-03): built, shown, then confirmed or printed without a question.

    Attributes:
        HARNESS_FILE (ClassVar[str]): The file the setup always writes, which holds the answers.
        HARNESS_SOURCE (ClassVar[str]): The source of the harness group.
        COMMAND (ClassVar[str]): The name of the command, written in the header.
        TITLE (ClassVar[str]): The title of the header.
        LABELS (ClassVar[Dict[str, str]]): The label of each answer key.
        PATHS_SHOWN (ClassVar[int]): The count of paths shown for each group.
        CLASH_ACTION (ClassVar[str]): The next step offered when files clash.
        QUESTION (ClassVar[str]): The question asked after the summary.
        STEP_QUESTION (ClassVar[str]): The question asked to choose a step to change.
        ANSWER_FROM (ClassVar[str]): The option that answers the questions without a terminal.
        NOTHING_WRITTEN (ClassVar[str]): The line printed on no.
        KEYS (ClassVar[Dict[str, SummaryChoice]]): The choice of each key.
        console (TerminalConsole): The console everything is printed through.
        packs (PackSet): The language packs of a configuration.
        lookup (AdapterLookup): The AI tool adapters of a configuration.
        config_file (HarnessConfigFile): The file that writes ``harness.yaml``.
        logger (Logger): The logger of the flow.

    Notes:
        - **Nothing is written before a yes** (BR-F1-01): building and showing the summary works in memory.
        - An interactive init calls ``summarise`` then ``confirm`` (UC-F1-06), which saves ``harness.yaml`` on yes.
        - A replay calls ``display_unattended``, which asks nothing, because the file is the confirmation.
        - **No answer, value or YAML text is ever logged**: only paths, choices and exception type names.
    """

    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    HARNESS_SOURCE: ClassVar[str] = "harness"
    COMMAND: ClassVar[str] = "init"
    TITLE: ClassVar[str] = "Summary"
    LABELS: ClassVar[Dict[str, str]] = {
        "project": "Project",
        "languages": "Languages",
        "git": "Git host",
        "project-management": "Management",
        "ai-tools": "AI tools",
        "modules": "Modules",
    }
    PATHS_SHOWN: ClassVar[int] = 3
    CLASH_ACTION: ClassVar[str] = "Choose one source for it or change the answers of the step that chose them."
    QUESTION: ClassVar[str] = "Write these files? y yes, n no, e edit an answer, default n"
    STEP_QUESTION: ClassVar[str] = "Which step do you want to change?"
    ANSWER_FROM: ClassVar[str] = "--config harness.yaml"
    NOTHING_WRITTEN: ClassVar[str] = "Nothing was written."
    KEYS: ClassVar[Dict[str, SummaryChoice]] = {"y": SummaryChoice.YES, "n": SummaryChoice.NO, "e": SummaryChoice.EDIT}

    def __init__(
        self,
        console: Optional[TerminalConsole] = None,
        packs: Optional[PackSet] = None,
        lookup: Optional[AdapterLookup] = None,
        config_file: Optional[HarnessConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow of the summary.

        Args:
            console (Optional[TerminalConsole]): The console, a new one by default.
            packs (Optional[PackSet]): The pack set. ``None`` means a default one.
            lookup (Optional[AdapterLookup]): The lookup. ``None`` means a default one.
            config_file (Optional[HarnessConfigFile]): The file writer, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.packs = packs if packs else PackSet()
        self.lookup = lookup if lookup else AdapterLookup()
        self.config_file = config_file if config_file else HarnessConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _languages_line(self, config: HarnessConfig) -> str:
        """Write the languages answer.

        Args:
            config (HarnessConfig): The answers.

        Returns:
            str: The languages, each with its toolchain when it has one, or ``none``.
        """
        items = [
            f"{item.id} ({item.toolchain})" if item.toolchain is not None else item.id for item in config.languages
        ]
        self.logger.debug("Wrote the languages answer for %d languages.", len(items))
        return ", ".join(items) if items else "none"

    def _modules_line(self, config: HarnessConfig) -> str:
        """Write the modules answer.

        Args:
            config (HarnessConfig): The answers.

        Returns:
            str: The modules that are on, then those that are off.
        """
        states = {name: bool(getattr(config.modules, name)) for name in type(config.modules).model_fields}
        on = [name for name, state in states.items() if state]
        off = [name for name, state in states.items() if not state]
        self.logger.debug("Wrote the modules answer with %d modules on.", len(on))
        return f"on: {', '.join(on)}; off: {', '.join(off) if off else 'none'}"

    def _answers(self, config: HarnessConfig) -> List[TextEntry]:
        """Write the answer line of each key of harness.yaml, in file order.

        Args:
            config (HarnessConfig): The answers.

        Returns:
            List[TextEntry]: The answer lines.
        """
        git = config.git
        tools = [f"{tool.id.value} ({tool.scope.value})" for tool in config.ai_tools]
        self.logger.debug("Writing the answers of %s.", config.project.name)
        return [
            TextEntry(key="project", value=config.project.name),
            TextEntry(key="languages", value=self._languages_line(config)),
            TextEntry(
                key="git", value=f"{git.host.value}, main: {git.main_branch}, development: {git.development_branch}"
            ),
            TextEntry(key="project-management", value=config.project_management.tool.value),
            TextEntry(key="ai-tools", value=", ".join(tools) if tools else "none"),
            TextEntry(key="modules", value=self._modules_line(config)),
        ]

    def _clashes(self, groups: Sequence[SummaryFileGroup]) -> List[SummaryClash]:
        """Find the paths that two or more sources claim.

        Args:
            groups (Sequence[SummaryFileGroup]): The groups, in order.

        Returns:
            List[SummaryClash]: One clash per path, in the order of the first claim.
        """
        claims: Dict[str, List[SummaryFileGroup]] = {}
        for group in groups:
            for path in group.paths:
                claims.setdefault(path, []).append(group)
        clashes: List[SummaryClash] = []
        for path, claimants in claims.items():
            sources: List[str] = []
            steps: List[SummaryStep] = []
            for group in claimants:
                if group.source not in sources:
                    sources.append(group.source)
                if group.step not in steps:
                    steps.append(group.step)
            if len(sources) < 2:
                continue
            self.logger.warning("Two sources claim %s: %s.", path, ", ".join(sources))
            clashes.append(SummaryClash(path=path, sources=sources, steps=steps))
        return clashes

    def _show_groups(self, summary: SetupSummary) -> None:
        """Print one line per group of files.

        Args:
            summary (SetupSummary): The summary.
        """
        for group in summary.groups:
            count = len(group.paths)
            label = "1 file" if count == 1 else f"{count} files"
            paths = ", ".join(group.paths[: self.PATHS_SHOWN])
            more = " ..." if count > self.PATHS_SHOWN else ""
            self.console.text(f"{group.source}  {label}  {paths}{more}")
        self.logger.debug("Printed %d group lines.", len(summary.groups))

    def _show_notices(self, summary: SetupSummary) -> None:
        """Print the skipped choices, the warnings and the clashes.

        Args:
            summary (SetupSummary): The summary.
        """
        for item in summary.skipped:
            self.console.line(LineKind.SKIPPED, item)
        for warning in summary.warnings:
            self.console.line(LineKind.WARNING, warning)
        for clash in summary.clashes:
            self.console.line(LineKind.FAILED, f"{' and '.join(clash.sources)} both write {clash.path}")
        if summary.clashes:
            self.console.line(LineKind.NEXT_STEP, self.CLASH_ACTION)
        self.logger.debug("Printed %d clashes.", len(summary.clashes))

    def _check_toolchains(self, config: HarnessConfig, toolchains: Sequence[PackToolchains]) -> None:
        """Check the chosen toolchains before anything is shown.

        Args:
            config (HarnessConfig): The answers.
            toolchains (Sequence[PackToolchains]): The declared toolchains of each pack.

        Raises:
            SELanguageConfigUnknownToolchain: If a toolchain is not declared by its pack.
        """
        try:
            config.check_toolchains(toolchains)
        except SELanguageConfigUnknownToolchain as error:
            self.logger.error("Refused a toolchain: %s.", type(error).__name__)
            raise

    def _save(self, summary: SetupSummary, config: HarnessConfig, toolchains: Sequence[PackToolchains]) -> None:
        """Write ``harness.yaml`` in the folder of the summary.

        Args:
            summary (SetupSummary): The summary, which names the folder.
            config (HarnessConfig): The answers.
            toolchains (Sequence[PackToolchains]): The declared toolchains of each pack.

        Raises:
            SEHarnessFileUnwritable: If the file cannot be written.
            SEHarnessConfigCredential: If the answers hold a credential.
        """
        path = Path(summary.folder) / self.HARNESS_FILE
        try:
            self.config_file.write(config.without_default_toolchains(toolchains), path)
        except (SEHarnessFileUnwritable, SEHarnessConfigCredential) as error:
            self.logger.error("Could not write %s: %s.", path, type(error).__name__)
            raise
        self.console.line(LineKind.DONE, f"Wrote {path}.")
        self.logger.info("Wrote %s.", path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def toolchains(self, config: HarnessConfig) -> List[PackToolchains]:
        """List the declared toolchains of each chosen pack.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[PackToolchains]: One entry per pack, in order, its default toolchain first.
        """
        result: List[PackToolchains] = []
        for pack in self.packs.packs(config):
            description = pack.describe()
            result.append(PackToolchains(pack_id=description.id, toolchains=list(description.toolchains)))
        self.logger.debug("Listed the toolchains of %d packs.", len(result))
        return result

    def pack_group(self, pack: LanguagePack, config: HarnessConfig, folders: Sequence[str]) -> SummaryFileGroup:
        """Group the skeleton files of one language pack.

        Args:
            pack (LanguagePack): The pack.
            config (HarnessConfig): The answers.
            folders (Sequence[str]): The folders of the project.

        Returns:
            SummaryFileGroup: The skeleton group of the pack.
        """
        source = pack.describe().id
        paths = [file.target_path for file in pack.skeleton(config, folders)]
        self.logger.debug("Pack %s lists %d files.", source, len(paths))
        return SummaryFileGroup(kind=SummaryGroupKind.SKELETON, source=source, step=SummaryStep.LANGUAGES, paths=paths)

    def ai_tool_group(
        self, adapter: AiToolAdapter[ReaderT], tool: AiToolConfig, config: HarnessConfig
    ) -> SummaryFileGroup:
        """Group the files of one AI tool adapter.

        Args:
            adapter (AiToolAdapter[ReaderT]): The adapter.
            tool (AiToolConfig): The tool chosen, with its scope.
            config (HarnessConfig): The answers.

        Returns:
            SummaryFileGroup: The AI tool group of the adapter.
        """
        paths = [spec.path for spec in adapter.files(config, tool.scope)]
        self.logger.debug("AI tool %s lists %d files.", tool.id.value, len(paths))
        return SummaryFileGroup(
            kind=SummaryGroupKind.AI_TOOL, source=tool.id.value, step=SummaryStep.AI_TOOLS, paths=paths
        )

    def pipeline_groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
        """Group the files of the CI pipeline of the Git host.

        Args:
            config (HarnessConfig): The answers.

        Returns:
            List[SummaryFileGroup]: One group, or none when the pipeline has no file.
        """
        paths = PipelineRender(self.lookup, self.packs).paths(config)
        if not paths:
            self.logger.debug("The pipeline of %s has no file.", config.git.host.value)
            return []
        self.logger.debug("The pipeline of %s lists %d files.", config.git.host.value, len(paths))
        return [
            SummaryFileGroup(kind=SummaryGroupKind.CI, source=config.git.host.value, step=SummaryStep.GIT, paths=paths)
        ]

    def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
        """Gather the groups of files the packs and the AI tool adapters will write, in the order of the answers.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[SummaryFileGroup]: The pack groups, the AI tool groups, then the pipeline group, no harness group.
        """
        groups: List[SummaryFileGroup] = []
        for pack in self.packs.packs(config):
            groups.append(self.pack_group(pack, config, self.packs.folders(config, pack)))
        for tool in config.ai_tools:
            adapters = [
                adapter for adapter in self.lookup.ai_tools(config, tool.scope, None) if tool.id.value == adapter.ID
            ]
            if not adapters:
                self.logger.warning("No adapter for the AI tool %s.", tool.id.value)
                continue
            groups.append(self.ai_tool_group(adapters[0], tool, config))
        groups.extend(self.pipeline_groups(config))
        self.logger.debug("Gathered %d groups.", len(groups))
        return groups

    def groups_by_scope(self, config: HarnessConfig) -> List[SummaryFileGroup]:
        """List the file groups of the packs, then of the AI tools, those of the project scope first.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[SummaryFileGroup]: One group per pack, one per AI tool, then the pipeline group.
        """
        groups: List[SummaryFileGroup] = []
        for pack in self.packs.packs(config):
            groups.append(self.pack_group(pack, config, self.packs.folders(config, pack)))
        for scope in self.lookup.scopes(config, None):
            tools = [tool for tool in config.ai_tools if tool.scope == scope]
            for adapter, tool in zip(self.lookup.ai_tools(config, scope, None), tools, strict=False):
                groups.append(self.ai_tool_group(adapter, tool, config))
        groups.extend(self.pipeline_groups(config))
        self.logger.debug("Listed %d file groups.", len(groups))
        return groups

    def build(
        self,
        config: HarnessConfig,
        folder: Path,
        groups: Sequence[SummaryFileGroup],
        skipped: Sequence[str] = (),
        warnings: Sequence[str] = (),
    ) -> SetupSummary:
        """Build the summary of what the setup will write.

        Args:
            config (HarnessConfig): The answers.
            folder (Path): The project folder.
            groups (Sequence[SummaryFileGroup]): The groups of files, in order.
            skipped (Sequence[str]): The choices skipped.
            warnings (Sequence[str]): The warnings to show.

        Returns:
            SetupSummary: The summary, with the harness group last and the clashes found.
        """
        self.logger.debug("Building the summary for %s.", folder)
        harness = SummaryFileGroup(
            kind=SummaryGroupKind.HARNESS,
            source=self.HARNESS_SOURCE,
            step=SummaryStep.PROJECT,
            paths=[self.HARNESS_FILE],
        )
        all_groups = [*groups, harness]
        summary = SetupSummary(
            folder=str(folder),
            answers=self._answers(config),
            groups=all_groups,
            clashes=self._clashes(all_groups),
            skipped=list(skipped),
            warnings=list(warnings),
        )
        self.logger.info("Built a summary of %d files with %d clashes.", summary.file_count, len(summary.clashes))
        return summary

    def summarise(self, config: HarnessConfig, folder: Path) -> SetupSummary:
        """Build the summary of what an init will write.

        Args:
            config (HarnessConfig): The configuration.
            folder (Path): The project folder, which is only read.

        Returns:
            SetupSummary: The summary, with the harness group last.
        """
        summary = self.build(config, folder, self.groups(config))
        self.logger.debug("Summarised %d groups and %d files.", len(summary.groups), summary.file_count)
        return summary

    def display(self, summary: SetupSummary) -> None:
        """Print the summary: the answers, the files, the skipped choices, the warnings and the clashes.

        Args:
            summary (SetupSummary): The summary to print.
        """
        self.console.header(self.COMMAND, self.TITLE)
        self.console.text(f"Folder {summary.folder}")
        rows = [(self.LABELS.get(entry.key, entry.key), entry.value) for entry in summary.answers]
        self.console.table(rows, ("Answer", "Value"))
        self.console.text(f"Will write {summary.file_count} files in {len(summary.folders)} folders")
        self._show_groups(summary)
        self._show_notices(summary)
        self.logger.info("Showed the summary of %d files.", summary.file_count)

    def ask(self) -> SummaryChoice:
        """Ask whether to write the files.

        Returns:
            SummaryChoice: The choice, no for an empty line.

        Raises:
            SETerminalNonInteractiveError: If nobody can answer.
        """
        key = ChoicePrompt(self.console, self.QUESTION, self.ANSWER_FROM, list(self.KEYS), default="n").ask()
        choice = self.KEYS[key]
        self.logger.debug("Chose %s.", choice.value)
        return choice

    def ask_step(self) -> SummaryStep:
        """Ask which step to change.

        Returns:
            SummaryStep: The step chosen.

        Raises:
            SETerminalNonInteractiveError: If nobody can answer.
        """
        choices = [step.value for step in SummaryStep]
        value = ChoicePrompt(self.console, self.STEP_QUESTION, self.ANSWER_FROM, choices).ask()
        step = SummaryStep(value)
        self.logger.debug("Chose the step %s.", step.value)
        return step

    def confirm(self, summary: SetupSummary, config: HarnessConfig) -> Tuple[SummaryChoice, Optional[SummaryStep]]:
        """Show the summary, ask for the confirmation and act on the answer.

        Args:
            summary (SetupSummary): The summary to show.
            config (HarnessConfig): The answers to save on yes.

        Returns:
            Tuple[SummaryChoice, Optional[SummaryStep]]: The choice and, for edit, the step to go back to.

        Raises:
            SELanguageConfigUnknownToolchain: If a toolchain is not declared by its pack.
            SEHarnessFileUnwritable: If ``harness.yaml`` cannot be written.
            SEHarnessConfigCredential: If the answers hold a credential.
            SETerminalNonInteractiveError: If nobody can answer.
        """
        toolchains = self.toolchains(config)
        self._check_toolchains(config, toolchains)
        self.display(summary)
        if summary.is_clashing:
            step = summary.clashes[0].steps[0]
            self.logger.warning("Files clash, back to the step %s.", step.value)
            return SummaryChoice.EDIT, step
        choice = self.ask()
        if choice == SummaryChoice.NO:
            self.console.line(LineKind.INFORMATION, self.NOTHING_WRITTEN)
            self.logger.info("Wrote nothing.")
            return SummaryChoice.NO, None
        if choice == SummaryChoice.EDIT:
            return SummaryChoice.EDIT, self.ask_step()
        self._save(summary, config, toolchains)
        return SummaryChoice.YES, None

    def display_unattended(self, config: HarnessConfig, folder: Path) -> SetupSummary:
        """Print the summary without asking to confirm it.

        Args:
            config (HarnessConfig): The configuration.
            folder (Path): The project folder.

        Returns:
            SetupSummary: The summary that was printed.

        Raises:
            SESetupReplayClashError: When two sources write the same path.
        """
        summary = self.build(config, folder, self.groups_by_scope(config))
        self.display(summary)
        if summary.is_clashing:
            clash = summary.clashes[0]
            cause = f"{clash.path} is written by both " + " and ".join(clash.sources) + "."
            self.logger.error("The replay summary clashes on %s.", clash.path)
            raise SESetupReplayClashError(
                cause,
                "Change harness.yaml so that one source writes it, "  # noqa: E501
                "then run `hscaffold init --config harness.yaml` again.",
            )
        self.logger.info("Showed the summary of %d files.", summary.file_count)
        return summary
