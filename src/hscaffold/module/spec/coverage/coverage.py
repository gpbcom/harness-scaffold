from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.coverage.enums import SpecCoverageState
from hscaffold.model.module.spec.coverage.finding.finding import SpecCoverageFinding
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.spec.coverage.cell.cell import SpecCoverageCell
from hscaffold.module.spec.coverage.file.file import SpecCoverageFile
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.inventory.inventory import SpecInventory
from hscaffold.module.spec.tree.tree import SpecTree


class SpecCoverage(SpecFlow):
    """Write the coverage skeleton of an owner and check the coverage files.

    Attributes:
        SKELETON_COMMAND (ClassVar[str]): The command that writes the coverage file of an owner.
        LINE_FIRST (ClassVar[int]): The line of a finding that has no row.
        packs (PackSet): The language packs of the project.
        logger (Logger): Logger instance.

    Notes:
        - One inventory is run per command, whatever the number of owners.
        - The check judges the coverage files only: the pages stay with ``hscaffold spec check``.
    """

    SKELETON_COMMAND: ClassVar[str] = "hscaffold spec retro skeleton --owner"
    LINE_FIRST: ClassVar[int] = 1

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

    ############################
    # Internal Helpers Methods #
    ############################

    def _inventory(self) -> SpecInventory:
        """Build the inventory of the code, sharing the folder, the packs and the console.

        Returns:
            SpecInventory: The inventory.
        """
        return SpecInventory(self.roots, self.folder, self.packs, self.console)

    def _retro_folder(self, config: HarnessConfig) -> str:
        """Give the retro-specs folder.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            str: ``specs.retro.folder``, the default one when ``specs`` is absent.
        """
        specs = config.specs if config.specs else SpecsConfig()
        self.logger.debug("The retro-specs folder is %s.", specs.retro.folder)
        return specs.retro.folder

    def _file(self, config: HarnessConfig, owner: str) -> SpecCoverageFile:
        """Give the coverage file of an owner.

        Args:
            config (HarnessConfig): The configuration.
            owner (str): The owner.

        Returns:
            SpecCoverageFile: The file, not read yet.
        """
        return SpecCoverageFile(self.root, self._retro_folder(config), owner)

    def _owners_with_file(self, config: HarnessConfig) -> List[str]:
        """List the owners that have a coverage file.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[str]: The owners, sorted.
        """
        probe = self._file(config, "probe")
        base = probe.path.parent
        owners = sorted(path.stem for path in base.glob("*" + probe.SUFFIX)) if base.is_dir() else []
        self.logger.debug("Found %d coverage files.", len(owners))
        return owners

    def _tree(self) -> SpecTree:
        """Read the pages of the specifications, so that the cells can be judged.

        Returns:
            SpecTree: The tree with every page added.
        """
        tree = SpecTree(self.root / self.folder)
        for path in tree.paths():
            tree.add(path)
        self.logger.debug("Read %d pages of %s.", len(tree.documents), self.folder)
        return tree

    def _finding(
        self,
        file: str,
        line: int,
        state: SpecCoverageState,
        kind: CodeItemKind,
        item: str,
        reason: str,
    ) -> SpecCoverageFinding:
        """Build one finding.

        Args:
            file (str): The coverage file.
            line (int): The line in the coverage file.
            state (SpecCoverageState): The state.
            kind (CodeItemKind): The kind of the item.
            item (str): The name of the item.
            reason (str): The reason.

        Returns:
            SpecCoverageFinding: The finding.
        """
        self.logger.debug("Found a %s row for %s.", state.value, item)
        return SpecCoverageFinding(file=file, line=line, state=state, kind=kind, item=item, reason=reason)

    def _judge_owner(
        self,
        config: HarnessConfig,
        owner: str,
        mine: List[SpecInventoryItem],
        every: Set[Tuple[str, str, str]],
        cell: SpecCoverageCell,
    ) -> Tuple[List[SpecCoverageFinding], int]:
        """Judge the coverage file of one owner.

        Args:
            config (HarnessConfig): The configuration.
            owner (str): The owner.
            mine (List[SpecInventoryItem]): The items of the owner.
            every (Set[Tuple[str, str, str]]): The kind, name and file of every item of the code.
            cell (SpecCoverageCell): The judge of the Covered by cells.

        Returns:
            Tuple[List[SpecCoverageFinding], int]: The findings and the number of covered rows.
        """
        file = self._file(config, owner)
        found: List[SpecCoverageFinding] = []
        self.logger.debug("Judging %s with %d items.", file.relative, len(mine))
        if not file.exists():
            for item in mine:
                found.append(
                    self._finding(
                        file.relative,
                        self.LINE_FIRST,
                        SpecCoverageState.MISSING,
                        item.kind,
                        item.name,
                        f"the file does not exist, write it with {self.SKELETON_COMMAND} {owner}.",
                    )
                )
            return found, 0
        rows = file.rows()
        covered = 0
        present: Set[Tuple[str, str, str]] = set()
        for row in rows:
            key = (row.kind.value, row.item, row.file)
            present.add(key)
            if key not in every:
                found.append(
                    self._finding(
                        file.relative,
                        row.row_line,
                        SpecCoverageState.STALE,
                        row.kind,
                        row.item,
                        f"no item of the code has this kind, name and file {row.file}.",
                    )
                )
                continue
            reason = cell.reason(row.covered_by, file.path)
            if reason is None:
                covered += 1
                continue
            state = SpecCoverageState.EMPTY if not row.covered_by.strip() else SpecCoverageState.INVALID
            found.append(self._finding(file.relative, row.row_line, state, row.kind, row.item, reason))
        for item in mine:
            if (item.kind.value, item.name, item.file) not in present:
                found.append(
                    self._finding(
                        file.relative,
                        self.LINE_FIRST,
                        SpecCoverageState.MISSING,
                        item.kind,
                        item.name,
                        f"the item has no row, add it with {self.SKELETON_COMMAND} {owner}.",
                    )
                )
        return found, covered

    def _judge(self, config: HarnessConfig, owner: Optional[str]) -> Dict[str, Tuple[List[SpecCoverageFinding], int]]:
        """Judge the coverage files, running one inventory.

        Args:
            config (HarnessConfig): The configuration.
            owner (Optional[str]): The owner to judge, every owner that has a coverage file when ``None``.

        Returns:
            Dict[str, Tuple[List[SpecCoverageFinding], int]]: The findings, sorted, and the covered rows of each owner.
        """
        self.folder = self._normalised_folder(self.folder)
        inventory = self._inventory()
        if owner is not None:
            inventory.check_owner(owner)
        owners = [owner] if owner is not None else self._owners_with_file(config)
        items = inventory.items(config)
        every = {(item.kind.value, item.name, item.file) for item in items}
        cell = SpecCoverageCell(self.root, self._tree())
        judged: Dict[str, Tuple[List[SpecCoverageFinding], int]] = {}
        for name in owners:
            mine = [item for item in items if item.owner == name]
            found, covered = self._judge_owner(config, name, mine, every, cell)
            found.sort(key=lambda finding: (finding.file, finding.line, finding.item, finding.kind.value))
            judged[name] = (found, covered)
        self.logger.info("Judged the coverage of %d owners.", len(judged))
        return judged

    def _count(self, found: List[SpecCoverageFinding], state: SpecCoverageState) -> int:
        """Count the findings of one state.

        Args:
            found (List[SpecCoverageFinding]): The findings.
            state (SpecCoverageState): The state.

        Returns:
            int: The number of findings in that state.
        """
        return len([finding for finding in found if finding.state == state])

    def _line(self, finding: SpecCoverageFinding) -> str:
        """Write the line of a finding.

        Args:
            finding (SpecCoverageFinding): The finding.

        Returns:
            str: The line, with two spaces between its parts.
        """
        kind = SpecCoverageFile.GAP_NAME if finding.kind is CodeItemKind.GAP else finding.kind.value
        self.logger.debug("Wrote the line of %s.", finding.item)
        return (
            f"FAIL  {finding.file}  line {finding.line}  {finding.state.value}  {kind} {finding.item}: {finding.reason}"
        )

    def _summary_line(self, owner: str, found: List[SpecCoverageFinding], covered: int) -> str:
        """Write the summary line of an owner.

        Args:
            owner (str): The owner.
            found (List[SpecCoverageFinding]): The findings of the owner.
            covered (int): The number of covered rows.

        Returns:
            str: The counts of each state, separated by tabs.
        """
        counts = [
            self._count(found, state)
            for state in (
                SpecCoverageState.EMPTY,
                SpecCoverageState.INVALID,
                SpecCoverageState.MISSING,
                SpecCoverageState.STALE,
            )
        ]
        self.logger.debug("Summed up the coverage of %s.", owner)
        return (
            f"{owner}\t{covered} covered\t{counts[0]} empty\t{counts[1]} invalid"
            f"\t{counts[2]} missing\t{counts[3]} stale"
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def findings(self, config: HarnessConfig, owner: Optional[str] = None) -> List[SpecCoverageFinding]:
        """List the problems of the coverage files.

        Args:
            config (HarnessConfig): The configuration.
            owner (Optional[str]): The owner to judge, every owner that has a coverage file when ``None``.

        Returns:
            List[SpecCoverageFinding]: The findings, sorted by file, line and item.

        Raises:
            SESpecOwnerFolderMissing: When the owner has no folder in the specifications.
            SESpecCoverageUnreadable: When a coverage file is damaged.
        """
        found = [finding for part, _ in self._judge(config, owner).values() for finding in part]
        found.sort(key=lambda finding: (finding.file, finding.line, finding.item, finding.kind.value))
        self.logger.info("Found %d coverage findings.", len(found))
        return found

    def skeleton(self, owner: str) -> ExitCode:
        """Write the coverage file of an owner, or add the rows of the new items.

        Args:
            owner (str): The owner, such as ``F4`` or ``T01``.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecOwnerFolderMissing: When the owner has no folder in the specifications.
            SESpecCoverageUnreadable: When the existing coverage file is damaged.
        """
        config = self._spec_config()
        self.folder = self._normalised_folder(self.folder)
        inventory = self._inventory()
        inventory.check_owner(owner)
        items = [item for item in inventory.items(config) if item.owner == owner]
        file = self._file(config, owner)
        added = file.write(items, inventory.scanned_kinds(config))
        self.console.write(f"{file.relative}: {added} rows added.")
        self.logger.info("Wrote the coverage skeleton of %s.", owner)
        return ExitCode.SUCCESS

    def check(self, owner: Optional[str] = None, summary: bool = False) -> ExitCode:
        """Check the coverage files and print what is wrong with them.

        Args:
            owner (Optional[str]): The owner to check, every owner that has a coverage file when ``None``.
            summary (bool): Print one line of counts per owner instead of the findings.

        Returns:
            ExitCode: ``SUCCESS`` without a finding, else ``FAILURE``.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecOwnerFolderMissing: When the owner has no folder in the specifications.
            SESpecCoverageUnreadable: When a coverage file is damaged.
        """
        config = self._spec_config()
        judged = self._judge(config, owner)
        total = 0
        for name, (found, covered) in judged.items():
            total += len(found)
            if summary:
                self.console.write(self._summary_line(name, found, covered))
            else:
                for finding in found:
                    self.console.write(self._line(finding))
        self.logger.info("Checked the coverage with %d findings.", total)
        return ExitCode.FAILURE if total else ExitCode.SUCCESS
