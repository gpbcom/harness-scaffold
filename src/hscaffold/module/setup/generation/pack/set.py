from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.company.company import CompanyLevelFile
from hscaffold.engine.managed.override.company.company import CompanyOverrideFolder
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.engine.managed.override.report import OverrideReport
from hscaffold.model.extension.pack.lack.lack import PackLack
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.setup.generation.pack.exception import SEPackSetPackInvalid, SEPackSetPackUnknown


class PackSet:
    """The language packs a configuration lists, with their toolchains and folders.

    Attributes:
        registry (Registry): The registry the pack classes come from.
        logger (Logger): Logger instance.
    """

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the set.

        Args:
            registry (Optional[Registry]): The registry. ``None`` means a default registry.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.registry = registry if registry else Registry()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _comment_styles(self, config: HarnessConfig) -> Dict[str, CommentStyle]:
        """Give the comment style of each file type of the languages of a configuration.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            Dict[str, CommentStyle]: The style of each extension.

        Raises:
            SEPackSetPackInvalid: When a registered class is no language pack.
        """
        styles: Dict[str, CommentStyle] = {}
        for pack in self.packs(config):
            styles.update((entry.extension, entry.style) for entry in pack.describe().comment_styles)
        self.logger.debug("Read the comment style of %d extensions.", len(styles))
        return styles

    ############################
    # Publicly Exposed Methods #
    ############################

    def entries(self, config: HarnessConfig) -> List[Tuple[str, Optional[str]]]:
        """List the languages of a configuration with their toolchains.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[Tuple[str, Optional[str]]]: The id and the toolchain of each entry, ``None`` for a bare id.
        """
        items = config.model_dump(mode="json", by_alias=True)["languages"]
        result: List[Tuple[str, Optional[str]]] = []
        for item in items:
            if isinstance(item, str):
                result.append((item, None))
            else:
                result.append((item["id"], item.get("toolchain")))
        self.logger.debug("Read %d language entries.", len(result))
        return result

    def packs(self, config: HarnessConfig) -> List[LanguagePack]:
        """Build one new pack per language of a configuration.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[LanguagePack]: The packs, in order, each one configured by its entry.

        Raises:
            SEPackSetPackInvalid: When a registered class is no language pack.
            SELanguagePackCommandsRefusedError: When an entry gives commands to a pack that takes none.
        """
        packs: List[LanguagePack] = []
        for pack_id, _ in self.entries(config):
            implementation = self.registry.get(RegistryKind.LANGUAGE_PACK, pack_id)
            if not (isinstance(implementation, type) and issubclass(implementation, LanguagePack)):
                self.logger.error("The class of language pack %s is no LanguagePack.", pack_id)
                raise SEPackSetPackInvalid(
                    f"The class registered for language pack {pack_id!r} is no language pack.",
                    f"Fix or reinstall the package that provides {pack_id!r}.",
                )
            packs.append(implementation().configured(config))
        self.logger.info("Built %d language packs.", len(packs))
        return packs

    def lacks(self, config: HarnessConfig) -> List[PackLack]:
        """List what each pack of a configuration lacks.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[PackLack]: The lacks of each pack, in order.
        """
        found: List[PackLack] = []
        for pack in self.packs(config):
            for lack in pack.lacks():
                self.logger.warning("%s", lack.message)
                found.append(lack)
        self.logger.debug("Found %d lacks.", len(found))
        return found

    def pack(self, config: HarnessConfig, pack_id: str) -> LanguagePack:
        """Find the pack of a language the configuration lists.

        Args:
            config (HarnessConfig): The configuration.
            pack_id (str): The id of the pack.

        Returns:
            LanguagePack: The pack.

        Raises:
            SEPackSetPackUnknown: When the configuration does not list the id.
        """
        for pack in self.packs(config):
            if pack.describe().id == pack_id:
                return pack
        self.logger.error("The configuration lists no language pack %s.", pack_id)
        raise SEPackSetPackUnknown(
            f"The configuration lists no language pack {pack_id!r}.",
            "Use one of the languages of harness.yaml.",
        )

    def overrides(self, config: HarnessConfig, root: Path) -> OverrideFolder:
        """Give the overrides folder of a scope, with the comment styles of the configuration's languages.

        Args:
            config (HarnessConfig): The configuration.
            root (Path): The root folder of the scope.

        Returns:
            OverrideFolder: The overrides folder of the scope, over the company's one when the configuration extends a
                company that has overrides.

        Raises:
            SEPackSetPackInvalid: When a registered class is no language pack.
            SECompanyLevelError: When the company level the configuration extends cannot be read.
        """
        styles = self._comment_styles(config)
        if config.company:
            company = CompanyLevelFile(root).read(config.company)
            if company.overrides is not None:
                self.logger.debug("Gave the overrides folders of %s and of its company.", root)
                return CompanyOverrideFolder(root, company_folder=company.overrides, comment_styles=styles)
        self.logger.debug("Gave the overrides folder of %s.", root)
        return OverrideFolder(root, comment_styles=styles)

    def project_override(self, report: OverrideReport, path: str) -> Optional[str]:
        """Give the project's own override file that was merged into a target.

        Args:
            report (OverrideReport): The report of the merge.
            path (str): The target path.

        Returns:
            Optional[str]: The path of the project's override relative to the root, ``None`` when none was merged.
        """
        override = f"{OverrideFolder.DEFAULT_FOLDER}/{path}"
        layers = report.layers_for(path)
        if path not in report.applied or (layers is not None and all(layer.path != override for layer in layers)):
            self.logger.debug("No override of the project was merged into %s.", path)
            return None
        self.logger.debug("The override of the project was merged into %s.", path)
        return override

    def toolchain(self, config: HarnessConfig, pack: LanguagePack) -> str:
        """Give the toolchain of a pack, the default one for a bare id.

        Args:
            config (HarnessConfig): The configuration.
            pack (LanguagePack): The pack.

        Returns:
            str: The toolchain of the entry, else the first one the pack describes.
        """
        description = pack.describe()
        for pack_id, toolchain in self.entries(config):
            if pack_id == description.id and toolchain:
                self.logger.debug("Language %s uses the toolchain %s of its entry.", pack_id, toolchain)
                return toolchain
        self.logger.debug("Language %s uses its default toolchain.", description.id)
        return description.toolchains[0]

    def folders(self, config: HarnessConfig, pack: LanguagePack) -> List[str]:
        """Give the folders a pack owns.

        Args:
            config (HarnessConfig): The configuration.
            pack (LanguagePack): The pack.

        Returns:
            List[str]: ``['.']`` for a single language, else the id of the pack.
        """
        if len(self.entries(config)) == 1:
            self.logger.debug("A single language owns the root folder.")
            return ["."]
        folder = pack.describe().id
        self.logger.debug("Language %s owns its own folder.", folder)
        return [folder]
