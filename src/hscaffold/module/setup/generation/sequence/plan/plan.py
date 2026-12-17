from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.pack.set import PackSet


class SetupPlan:
    """The steps of the generation, built from ``harness.yaml`` before anything is written.

    Attributes:
        GIT_INIT_TITLE (ClassVar[str]): The title of the repository step.
        VERIFY_TITLE (ClassVar[str]): The title of the last step.
        MODULE_NAMES (ClassVar[Tuple[str, ...]]): The modules that have a step, in order.
        packs (PackSet): The language packs of the configuration.
        lookup (AdapterLookup): The AI tool adapters of the configuration.
        logger (Logger): Logger instance.

    Notes:
        - **It writes nothing.**
        - The project-management tool has no step: the done screen lists it.
    """

    GIT_INIT_TITLE: ClassVar[str] = "Git repository"
    VERIFY_TITLE: ClassVar[str] = "Verify"
    MODULE_NAMES: ClassVar[Tuple[str, ...]] = ("tickets", "specs", "board", "rules", "qa")

    def __init__(
        self,
        packs: Optional[PackSet] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the plan.

        Args:
            packs (Optional[PackSet]): The packs. ``None`` means a default set.
            lookup (Optional[AdapterLookup]): The lookup. ``None`` means a default lookup.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.packs = packs if packs else PackSet()
        self.lookup = lookup if lookup else AdapterLookup()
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

    ############################
    # Publicly Exposed Methods #
    ############################

    def steps(self, config: HarnessConfig) -> List[SetupStep]:
        """Build the steps of the generation, all pending.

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
        rows.append(self._row(f"ci:{host}", f"CI for {host}", []))
        rows.append(self._row("verify", self.VERIFY_TITLE, []))
        steps: List[SetupStep] = []
        for order, row in enumerate(rows, start=1):
            row["order"] = order
            steps.append(SetupStep.model_validate(row))
        self.logger.info("Planned %d steps.", len(steps))
        return steps
