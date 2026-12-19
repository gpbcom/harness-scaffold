from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.rule.pack.exception import SERulePackRuleAmbiguousError
from hscaffold.module.setup.generation.pack.set import PackSet


class LanguageRuleFiles:
    """The enforcer files of a language pack's rule, found, listed and removed in a project.

    Attributes:
        SEPARATOR (ClassVar[str]): The character between a pack ID and a rule name in a key.
        root (Path): The root of the project.
        packs (PackSet): The language packs of a configuration.
        text (TextFile): The text file reader and writer.
        manifest (ManifestFile): The manifest of the project.
        logger (Logger): The logger of the class.

    Notes:
        - **A file that another rule of the pack names is never deleted.**
        - An absent file or manifest is ignored.
    """

    SEPARATOR: ClassVar[str] = ":"

    def __init__(
        self,
        root: Path,
        packs: Optional[PackSet] = None,
        text: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the class.

        Args:
            root (Path): The root of the project.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            text (Optional[TextFile]): The text file, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.packs = packs if packs else PackSet()
        self.text = text if text else TextFile()
        self.manifest = ManifestFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _files(self, config: HarnessConfig, language: str, rule: str) -> Tuple[List[Path], List[Path]]:
        """List the enforcer files of a rule, and those another rule of the pack names too.

        Args:
            config (HarnessConfig): The configuration of the project.
            language (str): The ID of the language pack.
            rule (str): The name of the rule.

        Returns:
            Tuple[List[Path], List[Path]]: The files of the rule, then the files of the other rules.
        """
        self.logger.debug("Listing the enforcer files of the rule %s of %s.", rule, language)
        mine: List[Path] = []
        others: List[Path] = []
        for pack in self.packs.packs(config):
            if pack.describe().id != language:
                continue
            for folder in self.packs.folders(config, pack):
                for candidate in pack.rules():
                    target = mine if candidate.name == rule else others
                    target.extend(self.root / folder / enforcer for enforcer in candidate.enforcers)
        return mine, others

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, config: HarnessConfig, rule: str) -> Optional[Tuple[str, str]]:
        """Find the language pack that has a rule.

        Args:
            config (HarnessConfig): The configuration of the project.
            rule (str): A rule name, or the key ``<pack>:<rule>``.

        Returns:
            Optional[Tuple[str, str]]: The pack ID and the rule name, ``None`` when no language pack has it.

        Raises:
            SERulePackRuleAmbiguousError: If several language packs have the name and no pack is named.
        """
        named: Optional[str] = None
        name = rule
        if self.SEPARATOR in rule:
            named, name = rule.split(self.SEPARATOR, 1)
        found: List[str] = []
        for pack in self.packs.packs(config):
            pack_id = pack.describe().id
            if named is not None and pack_id != named:
                continue
            if any(candidate.name == name for candidate in pack.rules()):
                found.append(pack_id)
        if not found:
            self.logger.debug("No language pack has the rule %s.", rule)
            return None
        if len(found) > 1:
            keys = ", ".join(f"{pack_id}{self.SEPARATOR}{name}" for pack_id in found)
            self.logger.error("Several language packs have the rule %s.", name)
            raise SERulePackRuleAmbiguousError(
                f"Several language packs have the rule {name!r}.",
                f"Name the pack: {keys}.",
            )
        self.logger.debug("The rule %s is in the language pack %s.", name, found[0])
        return found[0], name

    def paths(self, config: HarnessConfig, language: str, rule: str) -> List[Path]:
        """List the files a rule's removal touches.

        Args:
            config (HarnessConfig): The configuration of the project.
            language (str): The ID of the language pack.
            rule (str): The name of the rule.

        Returns:
            List[Path]: The enforcer files in each folder of the pack, then the manifest of the project.
        """
        mine, _ = self._files(config, language, rule)
        self.logger.debug("The rule %s of %s has %d enforcer files.", rule, language, len(mine))
        return [*mine, self.manifest.location(self.root)]

    def remove(self, config: HarnessConfig, language: str, rule: str) -> List[str]:
        """Delete the enforcer files of a rule and their entries in the manifest.

        Args:
            config (HarnessConfig): The configuration of the project.
            language (str): The ID of the language pack.
            rule (str): The name of the rule.

        Returns:
            List[str]: The project-relative POSIX paths deleted, sorted.
        """
        mine, others = self._files(config, language, rule)
        self.logger.debug("Removing the enforcer files of the rule %s of %s.", rule, language)
        shared: Set[Path] = set(others)
        targets = [path for path in mine if path not in shared]
        deleted: List[str] = []
        for path in targets:
            if path.is_file():
                path.unlink()
                deleted.append(path.relative_to(self.root).as_posix())
        manifest = self.manifest.read(self.root)
        if manifest is not None:
            gone = {path.relative_to(self.root).as_posix() for path in targets}
            kept = [entry for entry in manifest.files if entry.path not in gone]
            if len(kept) != len(manifest.files):
                self.manifest.save(manifest.model_copy(update={"files": kept}), self.manifest.location(self.root))
        self.logger.info("Removed %d enforcer files of the rule %s of %s.", len(deleted), rule, language)
        return sorted(deleted)
