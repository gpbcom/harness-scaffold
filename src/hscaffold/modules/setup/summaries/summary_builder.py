from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, TypeVar

# First-party imports
from hscaffold.adapters.ai.agent_output import AgentOutputReader
from hscaffold.adapters.ai.ai_tool import AiToolAdapter
from hscaffold.models.config.ai_tools.ai_tool_config import AiToolConfig
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.setup.summaries.clashes.summary_clash import SummaryClash
from hscaffold.models.setup.summaries.enums import SummaryGroupKind, SummaryStep
from hscaffold.models.setup.summaries.file_groups.summary_file_group import SummaryFileGroup
from hscaffold.models.setup.summaries.summary import SetupSummary
from hscaffold.packs.language_pack import LanguagePack

ReaderT = TypeVar("ReaderT", bound=AgentOutputReader)


class SummaryBuilder:
    """Build the summary of what the setup will write, from the answers, the packs and the adapters.

    Attributes:
        HARNESS_FILE (ClassVar[str]): The file the setup always writes.
        HARNESS_SOURCE (ClassVar[str]): The source of the harness group.
        logger (Logger): The logger of the builder.

    Notes:
        - **The builder reads and writes nothing on disk**: it works in memory.
    """

    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    HARNESS_SOURCE: ClassVar[str] = "harness"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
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

    def _answers(self, config: HarnessConfig) -> Dict[str, str]:
        """Write the answer line of each key of harness.yaml, in file order.

        Args:
            config (HarnessConfig): The answers.

        Returns:
            Dict[str, str]: The answer lines.
        """
        git = config.git
        tools = [f"{tool.id.value} ({tool.scope.value})" for tool in config.ai_tools]
        self.logger.debug("Writing the answers of %s.", config.project.name)
        return {
            "project": config.project.name,
            "languages": self._languages_line(config),
            "git": f"{git.host.value}, main: {git.main_branch}, development: {git.development_branch}",
            "project-management": config.project_management.tool.value,
            "ai-tools": ", ".join(tools) if tools else "none",
            "modules": self._modules_line(config),
        }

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

    ############################
    # Publicly Exposed Methods #
    ############################

    def toolchains(self, packs: Sequence[LanguagePack]) -> Dict[str, List[str]]:
        """List the toolchains of each language pack.

        Args:
            packs (Sequence[LanguagePack]): The packs.

        Returns:
            Dict[str, List[str]]: The toolchains of each pack id, the default first.
        """
        result: Dict[str, List[str]] = {}
        for pack in packs:
            description = pack.describe()
            result[description.id] = list(description.toolchains)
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
