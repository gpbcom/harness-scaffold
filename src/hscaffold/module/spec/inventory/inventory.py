from __future__ import annotations

# Standard library imports
import json
import os
import re
from fnmatch import fnmatchcase
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.spec.exception import SESpecOwnerFolderMissing
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.inventory.owner.owner import SpecInventoryOwner
from hscaffold.module.spec.tree.tree import SpecTree


class SpecInventory(SpecFlow):
    """List the routes, jobs, events, states and screens of the project's code with their owners.

    Attributes:
        KINDS (ClassVar[Tuple[CodeItemKind, ...]]): The kinds of item the inventory lists.
        UNREADABLE (ClassVar[str]): How the kind of a gap is printed.
        SKIPPED_FOLDERS (ClassVar[Tuple[str, ...]]): The folders that are never code.
        TEST_FOLDERS (ClassVar[Tuple[str, ...]]): The folders of test code.
        TEST_FILES (ClassVar[Tuple[str, ...]]): The patterns of the names of test files.
        HIDDEN (ClassVar[str]): The start of the name of a hidden folder.
        ROOT_FOLDER (ClassVar[str]): The folder that stands for the whole project.
        COMMENT_STARTS (ClassVar[Tuple[str, ...]]): The starts of a line that belongs to the item below it.
        OWNER_FOLDER (ClassVar[str]): The pattern of the name of the folder of an owner.
        packs (PackSet): The language packs of the project.
        citation (Optional[Pattern[str]]): The pattern of an ID, compiled once per run.
        logger (Logger): Logger instance.

    Notes:
        - No project code is run and nothing is written.
        - The specifications folder and ``specs.retro.folder`` are never code.
    """

    KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (
        CodeItemKind.ROUTE,
        CodeItemKind.JOB,
        CodeItemKind.EVENT,
        CodeItemKind.STATE,
        CodeItemKind.SCREEN,
    )
    UNREADABLE: ClassVar[str] = "unreadable"
    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = ("node_modules", "dist", "build", "__pycache__", "venv")
    TEST_FOLDERS: ClassVar[Tuple[str, ...]] = ("tests", "test", "e2e")
    TEST_FILES: ClassVar[Tuple[str, ...]] = ("test_*.py", "*_test.py", "conftest.py", "*.test.*", "*.spec.*")
    HIDDEN: ClassVar[str] = "."
    ROOT_FOLDER: ClassVar[str] = "."
    COMMENT_STARTS: ClassVar[Tuple[str, ...]] = ("#", "//", "/*", "*", "@")
    OWNER_FOLDER: ClassVar[str] = r"^([ft])(\d+)-"

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        packs: Optional[PackSet] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.packs = packs if packs else PackSet()
        self.citation: Optional[Pattern[str]] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _pattern(self) -> Pattern[str]:
        """Compile the pattern of an ID, once.

        Returns:
            Pattern[str]: The compiled pattern.
        """
        if self.citation is None:
            self.citation = re.compile(SpecTree(self.root / self.folder).citation_pattern())
            self.logger.debug("Compiled the citation pattern.")
        return self.citation

    def _excluded(self, config: HarnessConfig) -> Set[str]:
        """List the folders that are never code.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            Set[str]: The specifications folder and the retro-specs folder.
        """
        specs = config.specs if config.specs else SpecsConfig()
        self.logger.debug("Leaving out %s and %s.", self.folder, specs.retro.folder)
        return {self.folder, specs.retro.folder}

    def _test_file(self, name: str) -> bool:
        """Tell whether a file name is the name of a test file.

        Args:
            name (str): The file name.

        Returns:
            bool: ``True`` when it matches a pattern of ``TEST_FILES``.
        """
        return any(fnmatchcase(name, pattern) for pattern in self.TEST_FILES)

    def _skipped(self, name: str) -> bool:
        """Tell whether a folder name is skipped.

        Args:
            name (str): The folder name.

        Returns:
            bool: ``True`` for a hidden folder, a skipped one or a test one.
        """
        return name.startswith(self.HIDDEN) or name in self.SKIPPED_FOLDERS or name in self.TEST_FOLDERS

    def _starts(self, config: HarnessConfig, pack: LanguagePack) -> List[str]:
        """Give the folders to walk for a pack.

        Args:
            config (HarnessConfig): The configuration.
            pack (LanguagePack): The pack.

        Returns:
            List[str]: The folders of the pack that exist, else the whole project.
        """
        existing = [name for name in self.packs.folders(config, pack) if (self.root / name).is_dir()]
        if not existing:
            self.logger.debug("None of the folders of the pack exists, scanning the whole project.")
            return [self.ROOT_FOLDER]
        return existing

    def _files(self, config: HarnessConfig, pack: LanguagePack) -> List[str]:
        """List the source files of a pack, pruning the skipped folders while walking.

        Args:
            config (HarnessConfig): The configuration.
            pack (LanguagePack): The pack.

        Returns:
            List[str]: The files, relative to the project root with ``/``, sorted.
        """
        extensions = tuple(pack.describe().extensions)
        excluded = self._excluded(config)
        found: Set[str] = set()
        for start in self._starts(config, pack):
            for current, folders, names in os.walk(self.root / start):
                relative = Path(current).relative_to(self.root).as_posix()
                prefix = "" if relative == self.ROOT_FOLDER else relative + "/"
                folders[:] = sorted(
                    name for name in folders if not self._skipped(name) and prefix + name not in excluded
                )
                found.update(
                    prefix + name for name in names if name.endswith(extensions) and self.is_code(prefix + name)
                )
        self.logger.debug("Found %d source files for the pack %s.", len(found), pack.describe().id)
        return sorted(found)

    def _above(self, lines: List[str], line: int) -> int:
        """Find the first line of the comment directly above a line.

        Args:
            lines (List[str]): The lines of the file.
            line (int): The line of the item, from 1.

        Returns:
            int: The first line of the comment and decorators above, ``line`` when there are none.
        """
        first = line
        while first > 1 and lines[first - 2].strip().startswith(self.COMMENT_STARTS):
            first -= 1
        self.logger.debug("The comment above line %d starts at line %d.", line, first)
        return first

    def _citations_of(self, lines: List[str], item: CodeItem) -> List[str]:
        """List the IDs an item cites, in order and without repeats.

        Args:
            lines (List[str]): The lines of the file.
            item (CodeItem): The item.

        Returns:
            List[str]: The IDs of the comment above and of the lines of the item.
        """
        last = item.last_line if item.last_line is not None else item.line
        first = self._above(lines, min(item.line, len(lines)) if lines else 1)
        text = "\n".join(lines[first - 1 : min(last, len(lines))])
        found: List[str] = []
        for citation in self._pattern().findall(text):
            if citation not in found:
                found.append(citation)
        self.logger.debug("Found %d IDs near line %d of %s.", len(found), item.line, item.file)
        return found

    def _known_owners(self) -> List[str]:
        """List the owners that have a folder in the specifications.

        Returns:
            List[str]: The owners, ``F<n>`` and ``T<nn>``, sorted.
        """
        owners: Set[str] = set()
        base = self.root / self.folder
        for section in sorted(base.iterdir()) if base.is_dir() else []:
            for entry in sorted(section.iterdir()) if section.is_dir() else []:
                found = re.match(self.OWNER_FOLDER, entry.name)
                if found and entry.is_dir():
                    number = int(found.group(2))
                    owners.add(f"F{number}" if found.group(1) == "f" else f"T{number:02d}")
        self.logger.debug("Found %d owners with a folder.", len(owners))
        return sorted(owners)

    def _scan(
        self,
        packs: List[LanguagePack],
        owner: SpecInventoryOwner,
        file: str,
        source: str,
    ) -> Optional[List[SpecInventoryItem]]:
        """Scan one file with the packs that scan it.

        Args:
            packs (List[LanguagePack]): The packs of the project.
            owner (SpecInventoryOwner): The finder of owners.
            file (str): The file, relative to the project root.
            source (str): The text of the file.

        Returns:
            Optional[List[SpecInventoryItem]]: The items, ``None`` when no pack scans the file.
        """
        scanning = [pack for pack in packs if file.endswith(tuple(pack.describe().extensions))]
        if not scanning:
            self.logger.debug("No pack scans %s.", file)
            return None
        lines = source.splitlines()
        items: List[SpecInventoryItem] = []
        for pack in scanning:
            for found in pack.scan(file, source):
                if found.kind not in self.KINDS and found.kind != CodeItemKind.GAP:
                    continue
                citations = self._citations_of(lines, found)
                items.append(
                    SpecInventoryItem(
                        kind=found.kind,
                        name=found.name,
                        file=found.file,
                        line=found.line,
                        citations=citations,
                        owner=owner.owner_of(found.file, citations),
                        pack=pack.describe().id,
                    )
                )
        self.logger.debug("Found %d items in %s.", len(items), file)
        return items

    def _gap(self, packs: List[LanguagePack], file: str, reason: str) -> List[SpecInventoryItem]:
        """Give the gap of a file that cannot be read.

        Args:
            packs (List[LanguagePack]): The packs of the project.
            file (str): The file, relative to the project root.
            reason (str): Why it cannot be read.

        Returns:
            List[SpecInventoryItem]: One gap per pack that scans the file, named after the file, at line 1.
        """
        self.logger.warning("The file %s cannot be read: %s.", file, reason)
        return [
            SpecInventoryItem(
                kind=CodeItemKind.GAP,
                name=f"{file}: {reason}",
                file=file,
                line=1,
                pack=pack.describe().id,
            )
            for pack in packs
            if file.endswith(tuple(pack.describe().extensions))
        ]

    def _line(self, item: SpecInventoryItem) -> str:
        """Write the line of an item.

        Args:
            item (SpecInventoryItem): The item.

        Returns:
            str: The kind, name, place, owner and IDs, separated by tabs.
        """
        kind = self.UNREADABLE if item.kind == CodeItemKind.GAP else item.kind.value
        name = " ".join(item.name.split())
        self.logger.debug("Wrote the line of %s at %s.", name, item.file)
        return "\t".join([kind, name, f"{item.file}:{item.line}", item.owner, ", ".join(item.citations)])

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_code(self, file: str) -> bool:
        """Tell source code from skipped folders and test code.

        Args:
            file (str): The file, relative to the project root, with ``/``.

        Returns:
            bool: ``False`` below a hidden, skipped or test folder and for a test file.
        """
        segments = file.split("/")
        self.logger.debug("Read %s as source code or not.", file)
        return not any(self._skipped(name) for name in segments[:-1]) and not self._test_file(segments[-1])

    def scanned_kinds(self, config: HarnessConfig) -> List[CodeItemKind]:
        """List the kinds some pack of the project scans.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[CodeItemKind]: The kinds of ``KINDS`` that are scanned, in that order.
        """
        scanned: Set[CodeItemKind] = set()
        for pack in self.packs.packs(config):
            scanned.update(pack.scanned_kinds())
        kinds = [kind for kind in self.KINDS if kind in scanned]
        self.logger.debug("Some pack scans %d kinds.", len(kinds))
        return kinds

    def check_owner(self, owner: str) -> None:
        """Check that an owner is ``unowned`` or has a folder in the specifications.

        Args:
            owner (str): The owner, such as ``F4`` or ``T01``.

        Raises:
            SESpecOwnerFolderMissing: When no folder ``fNN-*`` or ``tNN-*`` of the owner exists.
        """
        if owner == SpecInventoryItem.UNOWNED:
            return
        self.folder = self._normalised_folder(self.folder)
        known = self._known_owners()
        if owner not in known:
            self.logger.error("The owner %s has no folder in %s.", owner, self.folder)
            raise SESpecOwnerFolderMissing(
                f"The owner {owner!r} has no folder in {self.folder}. "  # noqa: E501
                f"The known owners are {', '.join([*known, SpecInventoryItem.UNOWNED])}.",
                "Use one of the known owners.",
            )

    def items_of(self, config: HarnessConfig, file: str, source: str) -> Optional[List[SpecInventoryItem]]:
        """List the items of one file.

        Args:
            config (HarnessConfig): The configuration.
            file (str): The file, relative to the project root.
            source (str): The text of the file.

        Returns:
            Optional[List[SpecInventoryItem]]: The items, ``None`` when no pack of the project scans the file.
        """
        specs = config.specs if config.specs else SpecsConfig()
        self.logger.debug("Scanning %s alone.", file)
        owners = {entry.key: entry.value for entry in specs.owners}
        return self._scan(self.packs.packs(config), SpecInventoryOwner(owners), file, source)

    def items(self, config: HarnessConfig) -> List[SpecInventoryItem]:
        """List every item and every gap of the project.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[SpecInventoryItem]: The items, sorted by file, line, kind and name.
        """
        self.folder = self._normalised_folder(self.folder)
        specs = config.specs if config.specs else SpecsConfig()
        owner = SpecInventoryOwner({entry.key: entry.value for entry in specs.owners})
        packs = self.packs.packs(config)
        items: List[SpecInventoryItem] = []
        for pack in packs:
            for file in self._files(config, pack):
                try:
                    source = (self.root / file).read_bytes().decode("utf-8")
                except UnicodeDecodeError:
                    items.extend(self._gap([pack], file, "the file is not UTF-8"))
                    continue
                except OSError as error:
                    items.extend(self._gap([pack], file, type(error).__name__))
                    continue
                items.extend(self._scan([pack], owner, file, source) or [])
        items.sort(key=lambda item: (item.file, item.line, item.kind.value, item.name))
        self.logger.info("Listed %d items of the code.", len(items))
        return items

    def inventory(self, owner: Optional[str] = None, as_json: bool = False) -> ExitCode:
        """Print the items of the code, one line each or one JSON array.

        Args:
            owner (Optional[str]): Keep only the items of this owner.
            as_json (bool): Print one JSON array of objects instead of lines.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecOwnerFolderMissing: When the owner has no folder in the specifications.
        """
        config = self._spec_config()
        self.folder = self._normalised_folder(self.folder)
        if owner is not None:
            self.check_owner(owner)
        items = [item for item in self.items(config) if owner is None or item.owner == owner]
        if as_json:
            self.console.write(json.dumps([item.model_dump(mode="json") for item in items], ensure_ascii=False))
        else:
            for item in items:
                self.console.write(self._line(item))
        self.logger.info("Printed %d items.", len(items))
        return ExitCode.SUCCESS
