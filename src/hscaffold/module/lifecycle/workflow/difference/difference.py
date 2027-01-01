from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple, Union

# First-party imports
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.extension.catalog.provider.provider import ProviderCatalogFile
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog
from hscaffold.model.extension.catalog.provider.reasoning.reasoning import ProviderReasoning
from hscaffold.model.extension.registry.source.enums import PackKind


class PackDifference:
    """What an update changes in a workflow pack or in a model catalogue pack (UC-F3-08, D43, REQ-T05-10).

    Attributes:
        MANIFEST (ClassVar[str]): The manifest file of a pack, which is no catalogue.
        engine_version (Optional[str]): The running engine's version, ``None`` to read the installed one.
        logger (Logger): The logger of the class.

    Notes:
        - It only reads, and writes nothing.
        - **No content of a pack is logged**, only kinds, names, paths and counts.
    """

    MANIFEST: ClassVar[str] = "hscaffold-pack.yaml"

    def __init__(self, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the comparison of the packs.

        Args:
            engine_version (Optional[str]): The running engine's version, the installed one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.engine_version = engine_version
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _counted(self, counts: List[Tuple[str, int, str]]) -> List[str]:
        """Write one line for each count that is not zero.

        Args:
            counts (List[Tuple[str, int, str]]): The subject, count and verb of each line, in order.

        Returns:
            List[str]: The lines of the counts that are not zero.
        """
        lines = [f"{subject}: {count} {verb}" for subject, count, verb in counts if count]
        self.logger.debug("%d of %d counts are not zero.", len(lines), len(counts))
        return lines

    def _text(self, value: Optional[Union[int, str]]) -> str:
        """Write a setting of a step.

        Args:
            value (Optional[Union[int, str]]): The number or enum value of the setting.

        Returns:
            str: The setting as written in a line.
        """
        return "none" if value is None else str(value)

    def _setting(self, reasoning: Optional[ProviderReasoning], level: ReasoningLevel) -> Optional[str]:
        """Give a provider's setting of a reasoning level.

        Args:
            reasoning (Optional[ProviderReasoning]): The settings of the provider, ``None`` when it has none.
            level (ReasoningLevel): The level wanted.

        Returns:
            Optional[str]: The setting, or ``None`` when the provider has no settings.
        """
        return reasoning.setting_for(level) if reasoning else None

    def _settings(self, before: WorkflowStep, after: WorkflowStep) -> List[str]:
        """Write the lines of the settings that differ between the two versions of one step.

        Args:
            before (WorkflowStep): The step before the update.
            after (WorkflowStep): The step after the update.

        Returns:
            List[str]: One line for each setting that differs.
        """
        settings: List[Tuple[str, Optional[Union[int, str]], Optional[Union[int, str]]]] = [
            ("turn limit", before.max_turns, after.max_turns),
            ("tier", before.tier, after.tier),
            ("reasoning", before.reasoning, after.reasoning),
        ]
        lines = [
            f"{label} of {after.name}: {self._text(old)} -> {self._text(new)}"
            for label, old, new in settings
            if old != new
        ]
        self.logger.debug("The step %s has %d changed settings.", after.name, len(lines))
        return lines

    def _workflows(self, name: str, before: Optional[Path], after: Path) -> List[str]:
        """Compare the workflow pack of two pack folders.

        Args:
            name (str): The name of the pack.
            before (Optional[Path]): The folder of the pack before the update, ``None`` for a new pack.
            after (Path): The folder of the pack after the update.

        Returns:
            List[str]: The lines of the differences.

        Notes:
            - The errors of ``WorkflowPackFile`` propagate unchanged.
        """
        self.logger.debug("Reading the workflow pack %s of both folders.", name)
        old = None
        if before is not None:
            old = WorkflowPackFile(folder=before, version=self.engine_version).read(name)
        new = WorkflowPackFile(folder=after, version=self.engine_version).read(name)
        return self.workflow(old, new)

    def _catalogues(self, before: Optional[Path], after: Path) -> List[str]:
        """Compare the catalogue of each provider of two pack folders.

        Args:
            before (Optional[Path]): The folder of the pack before the update, ``None`` for a new pack.
            after (Path): The folder of the pack after the update.

        Returns:
            List[str]: The lines of the differences, prefixed with the provider when there are several.

        Notes:
            - A catalogue that only the folder before holds is not compared.
            - The errors of ``ProviderCatalogFile`` propagate unchanged.
        """
        reader = ProviderCatalogFile(after)
        providers = [name for name in reader.providers() if reader.path(name).name != self.MANIFEST]
        self.logger.debug("Comparing %d catalogue files.", len(providers))
        lines: List[str] = []
        for provider in providers:
            old = None
            if before is not None:
                earlier = ProviderCatalogFile(before)
                if earlier.path(provider).exists():
                    old = earlier.read(provider)
            prefix = f"{provider}: " if len(providers) > 1 else ""
            lines.extend(f"{prefix}{line}" for line in self.catalogue(old, reader.read(provider)))
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def workflow(self, before: Optional[WorkflowPack], after: WorkflowPack) -> List[str]:
        """Compare two versions of a workflow pack.

        Args:
            before (Optional[WorkflowPack]): The pack before the update, ``None`` for a new pack.
            after (WorkflowPack): The pack after the update.

        Returns:
            List[str]: The steps added and removed, then the changed settings of the steps in both.
        """
        if before is None:
            self.logger.info("Counted the steps of a new workflow pack.")
            return [f"steps: {len(after.steps)} added"]
        old = {step.name: step for step in before.steps}
        new = {step.name for step in after.steps}
        lines = self._counted([("steps", len(new - set(old)), "added"), ("steps", len(set(old) - new), "removed")])
        for step in after.steps:
            if step.name in old:
                lines.extend(self._settings(old[step.name], step))
        self.logger.info("Compared two workflow packs: %d differences.", len(lines))
        return lines

    def catalogue(self, before: Optional[ProviderCatalog], after: ProviderCatalog) -> List[str]:
        """Compare two versions of the model catalogue of a provider.

        Args:
            before (Optional[ProviderCatalog]): The catalogue before the update, ``None`` for a new one.
            after (ProviderCatalog): The catalogue after the update.

        Returns:
            List[str]: The counts of what changed, those of zero left out.
        """
        if before is None:
            self.logger.info("Counted the entries of a new catalogue.")
            return [f"entries: {len(after.models)} added"]
        old = {entry.name: entry for entry in before.models}
        new = {entry.name: entry for entry in after.models}
        both = [(old[name], new[name]) for name in new if name in old]
        old_models, new_models = before.tiers.model_dump(), after.tiers.model_dump()
        lines = self._counted(
            [
                ("models", sum(old_models[key] != new_models[key] for key in old_models), "changed"),
                (
                    "reasoning",
                    sum(
                        self._setting(before.reasoning, level) != self._setting(after.reasoning, level)
                        for level in ReasoningLevel
                    ),
                    "changed",
                ),
                ("entries", len(set(new) - set(old)), "added"),
                ("entries", len(set(old) - set(new)), "removed"),
                ("turn limits", sum(a.turn_limit != b.turn_limit for a, b in both), "changed"),
                (
                    "prices",
                    sum(
                        (a.input_usd_per_token, a.output_usd_per_token)
                        != (b.input_usd_per_token, b.output_usd_per_token)
                        for a, b in both
                    ),
                    "changed",
                ),
            ]
        )
        self.logger.info("Compared two catalogues: %d differences.", len(lines))
        return lines

    def of(self, kind: PackKind, name: str, before: Optional[Path], after: Path) -> List[str]:
        """Compare what two folders of a pack hold.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.
            before (Optional[Path]): The folder of the pack before the update, ``None`` for a new pack.
            after (Path): The folder of the pack after the update.

        Returns:
            List[str]: The lines of the differences, empty for a kind that is not compared.

        Raises:
            SEWorkflowPackMissing: If a folder lacks the file of the workflow pack.
            SEWorkflowPackUnreadable: If a workflow file cannot be read, is not UTF-8 or is not YAML.
            SEWorkflowPackStepKindUnknown: If a step names a kind the engine does not know.
            SEWorkflowPackInvalid: If a workflow file does not validate or names another pack.
            SEWorkflowPackEngineExcluded: If a workflow pack does not run on this engine.
            SECatalogMissing: If a catalogue file does not exist.
            SECatalogUnreadable: If a catalogue file cannot be read or is not UTF-8.
            SECatalogUnparsable: If a catalogue file is not valid YAML.
            SECatalogInvalid: If a catalogue file does not validate or names another provider.
        """
        match kind:
            case PackKind.WORKFLOW:
                lines = self._workflows(name, before, after)
            case PackKind.CATALOGUE:
                lines = self._catalogues(before, after)
            case _:
                self.logger.debug("A pack of kind %s is not compared.", kind.value)
                lines = []
        self.logger.info("Compared the %s pack %s: %d differences.", kind.value, name, len(lines))
        return lines
