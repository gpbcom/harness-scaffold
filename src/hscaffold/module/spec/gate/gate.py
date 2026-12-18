from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.coverage.row.row import SpecCoverageRow
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.spec.coverage.cell.cell import SpecCoverageCell
from hscaffold.module.spec.coverage.file.file import SpecCoverageFile
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.gate.base.base import SpecGateBase
from hscaffold.module.spec.inventory.inventory import SpecInventory
from hscaffold.module.spec.tree.tree import SpecTree


class SpecGate(SpecFlow):
    """Refuse a change that adds an item no specification covers, the flow behind ``hscaffold spec retro gate``.

    Attributes:
        MARKDOWN (ClassVar[str]): The extension of the files that are never code.
        SKIP_TEXT (ClassVar[str]): The text of a file no pack scans.
        UNPARSABLE_TEXT (ClassVar[str]): The reason a file cannot be parsed.
        REMOTE (ClassVar[str]): The remote the default base is read from.
        GATE_PACK (ClassVar[str]): The pack named by the gap of a file that is not UTF-8.
        base (SpecGateBase): The reader of the Git base.
        packs (PackSet): The language packs of the project.
        logger (Logger): Logger instance.

    Notes:
        - Only the changed files are read, and nothing is written.
        - An item is added when the file at the base defines no item of the same kind and name.
        - The legacy code is never judged.
    """

    MARKDOWN: ClassVar[str] = ".md"
    SKIP_TEXT: ClassVar[str] = "no scanner for this file"
    UNPARSABLE_TEXT: ClassVar[str] = "the file cannot be parsed."
    REMOTE: ClassVar[str] = "origin"
    GATE_PACK: ClassVar[str] = "gate"

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        packs: Optional[PackSet] = None,
        base: Optional[SpecGateBase] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            base (Optional[SpecGateBase]): The reader of the Git base, a new one when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.packs = packs if packs else PackSet()
        self.base = base if base else SpecGateBase(roots.project)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reference(self, config: HarnessConfig) -> str:
        """Give the default base.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            str: The local development branch on plain Git, else its branch on the remote.
        """
        branch = config.git.development_branch
        self.logger.debug("The development branch is %s.", branch)
        if config.git.host == GitHost.PLAIN:
            return branch
        return f"{self.REMOTE}/{branch}"

    def _tree(self) -> SpecTree:
        """Read every page of the specifications folder.

        Returns:
            SpecTree: The tree, empty when the folder does not exist.
        """
        tree = SpecTree(self.root / self.folder)
        if (self.root / self.folder).is_dir():
            for path in tree.paths():
                tree.add(path)
        self.logger.debug("Read %d pages.", len(tree.pages()))
        return tree

    def _silent(self, file: str, retro: str, inventory: SpecInventory) -> bool:
        """Tell whether a file is never judged and never named.

        Args:
            file (str): The file, relative to the root.
            retro (str): The retro-specs folder.
            inventory (SpecInventory): The inventory, which knows the code from the rest.

        Returns:
            bool: ``True`` for a Markdown file, a file of the specifications or retro-specs folders, a file below
                a skipped folder, test code, or a file that is gone.
        """
        below = tuple(f"{folder}/" for folder in (self.folder, retro))
        self.logger.debug("Reading whether %s is judged.", file)
        return (
            file.endswith(self.MARKDOWN)
            or file.startswith(below)
            or not inventory.is_code(file)
            or not (self.root / file).is_file()
        )

    def _row_of(self, rows: List[SpecCoverageRow], item: SpecInventoryItem) -> Optional[SpecCoverageRow]:
        """Find the row of an item.

        Args:
            rows (List[SpecCoverageRow]): The rows of the coverage file of its owner.
            item (SpecInventoryItem): The item.

        Returns:
            Optional[SpecCoverageRow]: The row of the same kind, name and file, ``None`` when there is none.
        """
        name = " ".join(item.name.split())
        self.logger.debug("Looking for the row of %s.", name)
        for row in rows:
            if row.kind == item.kind and " ".join(row.item.split()) == name and row.file == item.file:
                return row
        return None

    def _reason(
        self,
        item: SpecInventoryItem,
        tree: SpecTree,
        cell: SpecCoverageCell,
        retro: str,
        cache: Dict[str, Tuple[SpecCoverageFile, List[SpecCoverageRow]]],
    ) -> Optional[str]:
        """Say why an added item is not specified.

        Args:
            item (SpecInventoryItem): The added item.
            tree (SpecTree): The pages of the specifications.
            cell (SpecCoverageCell): The judge of a Covered by cell.
            retro (str): The retro-specs folder.
            cache (Dict[str, Tuple[SpecCoverageFile, List[SpecCoverageRow]]]): The coverage files read, by owner.

        Returns:
            Optional[str]: ``None`` when the item is specified, else the reason in one sentence.

        Raises:
            SESpecCoverageUnreadable: When the coverage file of the owner cannot be read.
        """
        unknown = [citation for citation in item.citations if not tree.holders(citation)]
        if len(unknown) < len(item.citations):
            self.logger.debug("%s cites an ID that has a page.", item.name)
            return None
        if item.owner not in cache:
            coverage = SpecCoverageFile(self.root, retro, item.owner)
            cache[item.owner] = (coverage, coverage.rows())
        coverage, rows = cache[item.owner]
        row = self._row_of(rows, item)
        if row is not None:
            return cell.reason(row.covered_by, coverage.path)
        if unknown:
            return f"no page has the ID {', '.join(unknown)}, and {coverage.relative} has no row for it."
        return f"it cites no ID, and {coverage.relative} has no row for it."

    def _added(
        self, items: List[SpecInventoryItem], earlier: Optional[List[SpecInventoryItem]]
    ) -> List[SpecInventoryItem]:
        """Keep the items the base does not define.

        Args:
            items (List[SpecInventoryItem]): The items of the file now, without gaps.
            earlier (Optional[List[SpecInventoryItem]]): The items of the file at the base, ``None`` when it is not
                there or cannot be parsed.

        Returns:
            List[SpecInventoryItem]: The items whose kind and name the base does not define.
        """
        known: Set[Tuple[CodeItemKind, str]] = set()
        if earlier is not None and all(item.kind != CodeItemKind.GAP for item in earlier):
            known = {(item.kind, item.name) for item in earlier}
        self.logger.debug("The base defines %d items of the file.", len(known))
        return [item for item in items if (item.kind, item.name) not in known]

    def _source(self, file: str) -> Optional[str]:
        """Read a changed file.

        Args:
            file (str): The file, relative to the root.

        Returns:
            Optional[str]: The text, ``None`` when it is not UTF-8.
        """
        try:
            return (self.root / file).read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            self.logger.warning("%s is not UTF-8.", file)
            return None

    async def _judge(
        self,
        config: HarnessConfig,
        inventory: SpecInventory,
        commit: str,
        file: str,
    ) -> Optional[List[SpecInventoryItem]]:
        """Scan one file now and give its added items.

        Args:
            config (HarnessConfig): The configuration.
            inventory (SpecInventory): The inventory, which scans.
            commit (str): The commit of the base.
            file (str): The file, relative to the root.

        Returns:
            Optional[List[SpecInventoryItem]]: The added items, with a gap when the file cannot be parsed, ``None``
                when no pack scans it.

        Raises:
            SESpecBaseUnreadable: When the base cannot be read.
        """
        self.logger.debug("Judging %s against %s.", file, commit)
        source = self._source(file)
        items = inventory.items_of(config, file, source if source is not None else "")
        if items is None:
            return None
        if source is None:
            return [SpecInventoryItem(kind=CodeItemKind.GAP, name=file, file=file, line=1, pack=self.GATE_PACK)]
        gaps = [item for item in items if item.kind == CodeItemKind.GAP]
        if gaps:
            return gaps[:1]
        before = await self.base.text(commit, file)
        earlier = inventory.items_of(config, file, before) if before is not None else None
        return self._added([item for item in items if item.kind in inventory.KINDS], earlier)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def gate(self, reference: Optional[str] = None, files: Optional[List[str]] = None) -> ExitCode:
        """Judge the items a change adds and print one line per finding.

        Args:
            reference (Optional[str]): The base, the development branch when ``None``.
            files (Optional[List[str]]): The files to judge, relative to the root, the changed files when empty.

        Returns:
            ExitCode: ``FAILURE`` with a ``FAIL`` line, else ``SUCCESS``.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecBaseUnreadable: When the base cannot be read.
            SESpecCoverageUnreadable: When a coverage file cannot be read.
        """
        config = self._spec_config()
        self.folder = self._normalised_folder(self.folder)
        specs = config.specs if config.specs else SpecsConfig()
        if not specs.retro.gate:
            self.logger.info("The gate is switched off.")
            return ExitCode.SUCCESS
        commit = await self.base.resolve(reference if reference is not None else self._reference(config))
        named = sorted(set(files)) if files else await self.base.changed(commit)
        inventory = SpecInventory(self.roots, self.folder, self.packs, self.console)
        tree = self._tree()
        cell = SpecCoverageCell(self.root, tree)
        cache: Dict[str, Tuple[SpecCoverageFile, List[SpecCoverageRow]]] = {}
        lines: List[Tuple[str, int, str]] = []
        failed = False
        for file in named:
            if self._silent(file, specs.retro.folder, inventory):
                continue
            added = await self._judge(config, inventory, commit, file)
            if added is None:
                lines.append((file, 0, f"SKIP  {file}  {self.SKIP_TEXT}"))
                continue
            for item in added:
                if item.kind == CodeItemKind.GAP:
                    text = f"unreadable {file}: {self.UNPARSABLE_TEXT}"
                else:
                    reason = self._reason(item, tree, cell, specs.retro.folder, cache)
                    if reason is None:
                        continue
                    text = f"{item.kind.value} {item.name}: {reason}"
                failed = True
                lines.append((file, item.line, f"FAIL  {file}  line {item.line}  {text}"))
        for _, _, line in sorted(lines, key=lambda entry: (entry[0], entry[1])):
            self.console.write(line)
        self.logger.info("Judged %d files, %d lines written.", len(named), len(lines))
        return ExitCode.FAILURE if failed else ExitCode.SUCCESS
