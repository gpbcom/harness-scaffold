from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, NoReturn, Optional, Sequence, Set

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.pack.backlog.backlog import RuleBacklog
from hscaffold.model.module.rule.pack.pack import RulePack
from hscaffold.model.module.rule.pack.rule.rule import RulePackRule
from hscaffold.model.module.rule.pack.snapshot.snapshot import RulePackSnapshot
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.rule.index.page.page import RulePageFile
from hscaffold.module.rule.pack.backlog.backlog import RuleBacklogFile
from hscaffold.module.rule.pack.exception import SERulePackContentInvalidError


class RulePackFiles:
    """The files a rule pack writes in a project and takes away, with what is needed to put them back.

    Attributes:
        FOLDER (ClassVar[str]): The folder of the packs, below the folder of the rules.
        CONFIG (ClassVar[str]): The configuration file of the project, relative to its root.
        KEY (ClassVar[str]): The key of ``harness.yaml`` that lists the packs.
        root (Path): The root of the project.
        text (TextFile): The writer of the files.
        index (RuleIndexFile): The index of the rules.
        pages (RulePageFile): The pages and the rule files.
        registry (EnforcementRegistryFile): The enforcement registry.
        backlogs (RuleBacklogFile): The backlogs.
        config (HarnessConfigFile): The configuration file.
        logger (Logger): The logger of the class.

    Notes:
        - **No text of a rule, a page or a reason is logged**, only paths, IDs and counts.
        - **The class never rolls back**: its caller does, with ``saved`` and ``restore``.
        - A payload path that is absolute, holds ``..`` or leaves the pack through a link is refused.
    """

    FOLDER: ClassVar[str] = "packs"
    CONFIG: ClassVar[str] = "harness.yaml"
    KEY: ClassVar[str] = "rules.packs"

    def __init__(self, root: Path, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the pack files.

        Args:
            root (Path): The root of the project.
            text (Optional[TextFile]): The writer of the files, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.text = text if text else TextFile()
        self.pages = RulePageFile(self.text)
        self.index = RuleIndexFile(root, pages=self.pages, text=self.text)
        self.registry = EnforcementRegistryFile(self.text)
        self.backlogs = RuleBacklogFile(root, text=self.text)
        self.config = HarnessConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, name: str, cause: str) -> NoReturn:
        """Log a refused payload and raise its error.

        Args:
            name (str): The payload path at fault.
            cause (str): What is wrong with it.

        Raises:
            SERulePackContentInvalidError: Always.
        """
        self.logger.error("Refused the payload path %s: %s.", name, cause)
        raise SERulePackContentInvalidError(
            f"Invalid payload path {name!r}: {cause}.",
            "Name each file of the pack by a path inside the pack's folder.",
        )

    def _inside(self, name: str, folder: Path) -> Path:
        """Check a payload path and give its place below a folder.

        Args:
            name (str): The POSIX path, relative to the pack.
            folder (Path): The folder it is written in.

        Returns:
            Path: ``folder`` and the path.

        Raises:
            SERulePackContentInvalidError: If the path is empty, absolute, holds ``..`` or leaves the folder.
        """
        pure = PurePosixPath(name)
        if not name.strip() or pure.is_absolute() or "\\" in name or ".." in pure.parts:
            self._refuse(name, "it is empty, absolute or holds '..'")
        target = folder / Path(*pure.parts)
        if not target.resolve().is_relative_to(folder.resolve()):
            self._refuse(name, "it leaves the folder through a link")
        self.logger.debug("Checked the payload path %s.", name)
        return target

    def _prune(self, path: Path, stop: Path) -> None:
        """Remove a folder and its parents while they are empty, never the stop folder or above.

        Args:
            path (Path): The folder to start from.
            stop (Path): The folder that stays.
        """
        current = path
        while current != stop and stop in current.parents and current.is_dir() and not any(current.iterdir()):
            current.rmdir()
            self.logger.debug("Removed the empty folder %s.", current)
            current = current.parent

    def _files(self, folder: Path) -> List[Path]:
        """List the files and links below a folder.

        Args:
            folder (Path): The folder.

        Returns:
            List[Path]: Each file or link, sorted, empty when the folder does not exist.
        """
        if not folder.is_dir():
            return []
        found = sorted(item for item in folder.rglob("*") if item.is_file() or item.is_symlink())
        self.logger.debug("Found %d files in %s.", len(found), folder)
        return found

    def _delete(self, path: Path) -> None:
        """Remove a file and the folders it leaves empty.

        Args:
            path (Path): The file.
        """
        self.logger.debug("Removing %s.", path)
        self.text.remove(path)
        self._prune(path.parent, self.root)

    def _named(self, definition: Optional[RuleDefinition], prefix: str) -> Set[Path]:
        """Give the files of the pack's folder that a rule names.

        Args:
            definition (Optional[RuleDefinition]): The rule file, ``None`` when it is absent.
            prefix (str): The folder of the pack, with its final slash.

        Returns:
            Set[Path]: The examples and the enforcer paths below the folder, inside the project.
        """
        if definition is None:
            self.logger.debug("A rule has no rule file.")
            return set()
        names = [definition.examples.broken, definition.examples.clean]
        names += [item.path for item in definition.enforcers if item.path]
        names = [name for name in names if name]
        found = {PurePosixPath(name).as_posix() for name in names}
        inside = {self.root / name for name in found if name.startswith(prefix) and ".." not in name.split("/")}
        self.logger.debug("A rule names %d files of the pack.", len(inside))
        return inside

    def _definitions(self, settings: RulesConfig) -> Dict[str, Optional[RuleDefinition]]:
        """Read the rule files of the project.

        Args:
            settings (RulesConfig): The configuration of the rules.

        Returns:
            Dict[str, Optional[RuleDefinition]]: The rule file of each page.
        """
        self.logger.debug("Reading the rule files of %s.", settings.pages_dir)
        pages_dir = self.root / settings.pages_dir
        return {
            rule_id: self.pages.read_definition(self.pages.definition_path(pages_dir, rule_id))
            for rule_id in self.pages.ids(pages_dir)
        }

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self, settings: RulesConfig, name: str) -> str:
        """Give the folder of the files of a pack.

        Args:
            settings (RulesConfig): The configuration of the rules.
            name (str): The pack.

        Returns:
            str: The project-relative POSIX folder, ``<rules folder>/packs/<name>``.
        """
        return f"{PurePosixPath(settings.rules_dir).as_posix()}/{self.FOLDER}/{name}"

    def paths(self, settings: RulesConfig, name: str, rule_ids: Sequence[str]) -> List[Path]:
        """List every file a change of the pack may touch.

        Args:
            settings (RulesConfig): The configuration of the rules.
            name (str): The pack.
            rule_ids (Sequence[str]): The rules of the change.

        Returns:
            List[Path]: ``harness.yaml``, the index, the registry, the page, the rule file and the backlog of each
                rule, and the files now in the folder of the pack, without duplicates.
        """
        pages_dir = self.root / settings.pages_dir
        found = [self.root / self.CONFIG, self.root / settings.index_path, self.root / settings.registry_path]
        for rule_id in rule_ids:
            found.append(self.pages.page_path(pages_dir, rule_id))
            found.append(self.pages.definition_path(pages_dir, rule_id))
            found.append(self.backlogs.path(settings, rule_id))
        found += self._files(self.root / self.folder(settings, name))
        unique = list(dict.fromkeys(found))
        self.logger.debug("A change of the pack %s may touch %d files.", name, len(unique))
        return unique

    def saved(self, paths: Sequence[Path]) -> List[RulePackSnapshot]:
        """Read the bytes of files.

        Args:
            paths (Sequence[Path]): The files.

        Returns:
            List[RulePackSnapshot]: One snapshot for each path, in order, its content ``None`` when it is absent.
        """
        kept = [RulePackSnapshot(path=path, content=path.read_bytes() if path.is_file() else None) for path in paths]
        self.logger.debug("Saved %d files.", len(kept))
        return kept

    def restore(self, settings: RulesConfig, name: str, saved: Sequence[RulePackSnapshot]) -> None:
        """Put the files back as they were saved.

        Args:
            settings (RulesConfig): The configuration of the rules.
            name (str): The pack.
            saved (Sequence[RulePackSnapshot]): Each file as it was.

        Notes:
            - The files of the pack's folder that ``saved`` does not hold are removed, with the folders left empty.
        """
        for snapshot in saved:
            if snapshot.content is None:
                self._delete(snapshot.path)
            else:
                self.text.replace(snapshot.path, snapshot.content)
        folder = self.root / self.folder(settings, name)
        held = {snapshot.path for snapshot in saved}
        for path in self._files(folder):
            if path not in held:
                self._delete(path)
        self._prune(folder, self.root)
        self.logger.info("Restored %d files of the pack %s.", len(saved), name)

    def write(
        self,
        settings: RulesConfig,
        name: str,
        source: Path,
        payload: Sequence[str],
        rules: Sequence[RulePackRule],
        backlogs: Sequence[RuleBacklog],
    ) -> None:
        """Write the files of a pack in the project.

        Args:
            settings (RulesConfig): The configuration of the rules.
            name (str): The pack.
            source (Path): The folder the payload is read from.
            payload (Sequence[str]): The POSIX paths, relative to ``source``, of the files to copy.
            rules (Sequence[RulePackRule]): The rules of the pack.
            backlogs (Sequence[RuleBacklog]): The backlogs to write.

        Raises:
            SERulePackContentInvalidError: If a payload path is unsafe or its file cannot be read.

        Notes:
            - What was in the pack's folder and is not in the payload is removed.
            - The page, the rule file and the entry of an existing rule are replaced.
        """
        folder = self.root / self.folder(settings, name)
        origin = source.resolve()
        copies: Dict[Path, Path] = {}
        for item in payload:
            target = self._inside(item, folder)
            origin_file = self._inside(item, source)
            if not origin_file.resolve().is_relative_to(origin) or not origin_file.is_file():
                self._refuse(item, "it is no file of the pack")
            copies[target] = origin_file
        for existing in self._files(folder):
            if existing not in copies:
                self._delete(existing)
        for target, origin_file in copies.items():
            self.text.replace(target, origin_file.read_bytes())
        pages_dir = self.root / settings.pages_dir
        index_path = self.root / settings.index_path
        registry = self.registry.load(self.root / settings.registry_path)
        for rule in rules:
            rule_id = rule.id
            if index_path.is_file():
                current = self.text.read(index_path)
                self.text.replace_text(index_path, self.index.without(current, rule_id, str(index_path)))
            page_path = self.pages.page_path(pages_dir, rule_id)
            self.text.replace(page_path, rule.page.encode("utf-8"))
            self.text.replace_text(
                self.pages.definition_path(pages_dir, rule_id), self.pages.render_definition(rule.definition)
            )
            self.index.append(index_path, rule.entry, self.index.link(index_path, page_path))
            registry = registry.without_rule(rule_id)
            for enforcer in rule.definition.enforcers:
                if enforcer.path:
                    registry = registry.with_enforcer(rule_id, enforcer)
        self.registry.save(self.root / settings.registry_path, registry)
        for backlog in backlogs:
            self.text.replace_text(self.backlogs.path(settings, backlog.rule), self.backlogs.render(backlog))
        self.logger.info("Wrote the pack %s: %d files and %d rules.", name, len(copies), len(rules))

    def remove(self, settings: RulesConfig, name: str, rule_ids: Sequence[str], whole: bool = False) -> None:
        """Remove the files of rules, and of the whole pack when asked.

        Args:
            settings (RulesConfig): The configuration of the rules.
            name (str): The pack.
            rule_ids (Sequence[str]): The rules to remove.
            whole (bool): Whether the pack's folder goes too.

        Notes:
            - A file of the pack that another rule still names stays, and so does one no removed rule named.
            - An absent file is ignored, and a folder goes only when it is empty.
        """
        pages_dir = self.root / settings.pages_dir
        index_path = self.root / settings.index_path
        registry_path = self.root / settings.registry_path
        prefix = f"{self.folder(settings, name)}/"
        removed = set(rule_ids)
        definitions = self._definitions(settings)
        gone: Set[Path] = set()
        kept: Set[Path] = set()
        for rule_id, definition in definitions.items():
            (gone if rule_id in removed else kept).update(self._named(definition, prefix))
        for rule_id in rule_ids:
            if index_path.is_file():
                current = self.text.read(index_path)
                self.text.replace_text(index_path, self.index.without(current, rule_id, str(index_path)))
            self._delete(self.pages.page_path(pages_dir, rule_id))
            self._delete(self.pages.definition_path(pages_dir, rule_id))
            self._delete(self.backlogs.path(settings, rule_id))
        if registry_path.is_file():
            registry = self.registry.load(registry_path)
            for rule_id in rule_ids:
                registry = registry.without_rule(rule_id)
            self.registry.save(registry_path, registry)
        folder = self.root / self.folder(settings, name)
        doomed = self._files(folder) if whole else sorted(gone - kept)
        for path in doomed:
            if path.is_file() or path.is_symlink():
                self._delete(path)
        if whole:
            self._prune(folder, self.root)
        self.logger.info("Removed %d rules and %d files of the pack %s.", len(removed), len(doomed), name)

    def record(self, packs: Sequence[RulePack]) -> bool:
        """Write the packs in ``harness.yaml``.

        Args:
            packs (Sequence[RulePack]): The packs of the project.

        Returns:
            bool: ``True`` when the file changed.
        """
        data: List[JsonValue] = [
            pack.model_dump(mode="json", exclude_none=True) for pack in sorted(packs, key=lambda pack: pack.name)
        ]
        changed = self.config.write_keys({self.KEY: data}, self.root / self.CONFIG)
        self.logger.info("Recorded %d packs, changed: %s.", len(data), changed)
        return changed
