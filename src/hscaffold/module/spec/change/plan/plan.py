from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Mapping, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.change.item.item import SpecChangeItem
from hscaffold.model.module.spec.change.proposal.proposal import SpecChangeProposal
from hscaffold.model.module.spec.change.text.text import SpecChangeText
from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.spec.change.page.page import SpecChangePage
from hscaffold.module.spec.change.readme.readme import SpecChangeReadme
from hscaffold.module.spec.exception import SESpecOwnerFolderMissing, SESpecOwnerInvalid
from hscaffold.module.spec.page.creation import SpecPageCreation
from hscaffold.module.spec.page.id.id import SpecIdAllocator
from hscaffold.module.spec.page.navigation.navigation import SpecPageNavigation
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SpecChangePlan:
    """The merge of a change proposal: its problems, its stale pages and the texts it would write, none written.

    Attributes:
        README (ClassVar[str]): The name of the README of a folder.
        WITHDRAWN_REASON (ClassVar[str]): The reason given for the page of a removed item.
        roots (ScopeRoots): The root folder of each scope, the project one is used.
        folder (str): The specifications folder, relative to the project root.
        specs_root (Path): The specifications folder.
        creation (SpecPageCreation): The creation of pages, for the owner folders and the file names.
        allocator (SpecIdAllocator): The allocator of IDs.
        navigation (SpecPageNavigation): The breadcrumbs, footers and Contents tables.
        page (SpecChangePage): The operations on the text of a page.
        readme (SpecChangeReadme): The operations on the text of a README.
        logger (Logger): The logger of the plan.

    Notes:
        - Nothing is written: the texts are returned, and the files are written by the caller.
    """

    README: ClassVar[str] = "README.md"
    WITHDRAWN_REASON: ClassVar[str] = "withdrawn, the page keeps its ID"

    def __init__(self, roots: ScopeRoots, folder: str, logger: Optional[Logger] = None) -> None:
        """Create the plan.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (str): The specifications folder, relative to the project root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.roots = roots
        self.folder = folder
        self.specs_root = roots.project / folder
        self.creation = SpecPageCreation(roots, folder)
        self.allocator = SpecIdAllocator()
        self.navigation = SpecPageNavigation()
        self.page = SpecChangePage()
        self.readme = SpecChangeReadme()

    ############################
    # Internal Helpers Methods #
    ############################

    def _kind(self, spec_id: str, tree: SpecTree) -> Optional[SpecKind]:
        """Find the kind whose prefix starts an ID.

        Args:
            spec_id (str): The ID.
            tree (SpecTree): The living specifications, which hold the kinds.

        Returns:
            Optional[SpecKind]: The kind with the longest prefix that starts the ID, or ``None`` when there is none.
        """
        for kind in sorted(tree.kinds, key=lambda each: len(each.prefix), reverse=True):
            if re.match(rf"^{re.escape(kind.prefix)}(?=-|\d)", spec_id):
                self.logger.debug("The kind of %s is %s.", spec_id, kind.code)
                return kind
        self.logger.debug("No kind has the prefix of %s.", spec_id)
        return None

    def _owner(self, spec_id: str, kind: SpecKind) -> Optional[str]:
        """Read the owner of an ID.

        Args:
            spec_id (str): The ID.
            kind (SpecKind): The kind of the ID.

        Returns:
            Optional[str]: The middle part of an ID of three parts, such as ``F4``, or ``None``.
        """
        parts = spec_id.split("-")
        owner = parts[1] if len(parts) == 3 else None
        self.logger.debug("The owner of %s is %s.", spec_id, owner)
        return owner

    def _added_problem(self, item: SpecChangeItem, tree: SpecTree) -> Optional[str]:
        """Find what is wrong with an added item.

        Args:
            item (SpecChangeItem): The added item.
            tree (SpecTree): The living specifications.

        Returns:
            Optional[str]: The sentence that says it, or ``None`` when the item can be added.
        """
        kind = self._kind(item.id, tree)
        if kind is None:
            return f"Added {item.id}: no kind has this prefix."
        if tree.holders(item.id):
            return f"Added {item.id}: the ID is already given."
        owner = self._owner(item.id, kind)
        try:
            folder = self.creation.owner_folder(kind, owner)
        except (SESpecOwnerInvalid, SESpecOwnerFolderMissing) as error:
            self.logger.warning("The owner folder of %s cannot be used: %s", item.id, type(error).__name__)
            return f"Added {item.id}: {error.cause}"
        found = self.allocator.parse(item.id, kind, owner)
        if found is None:
            return f"Added {item.id}: the ID does not fit its kind."
        if found.number < self.allocator.next_id(kind, owner, folder).number:
            return f"Added {item.id}: the ID is already given."
        return None

    def _text(self, path: Path, tree: SpecTree, computed: Mapping[Path, str]) -> Optional[str]:
        """Read the current text of a file: the one computed, the one of the tree, or the one on disk.

        Args:
            path (Path): The file.
            tree (SpecTree): The living specifications.
            computed (Mapping[Path, str]): The texts computed so far.

        Returns:
            Optional[str]: The text, or ``None`` when no such file exists.
        """
        if path in computed:
            return computed[path]
        known = tree.document(path)
        if known is not None:
            return known.text
        if path.is_file():
            return path.read_text(encoding="utf-8")
        self.logger.debug("No text for %s.", path)
        return None

    def _document(self, path: Path, tree: SpecTree, computed: Mapping[Path, str]) -> SpecDocument:
        """Parse the current text of a file.

        Args:
            path (Path): The file.
            tree (SpecTree): The living specifications.
            computed (Mapping[Path, str]): The texts computed so far.

        Returns:
            SpecDocument: The parsed page.
        """
        text = self._text(path, tree, computed) or ""
        relative = path.relative_to(self.specs_root).as_posix()
        self.logger.debug("Parsed the current text of %s.", relative)
        return SpecDocument(path, relative, text)

    def _title(self, document: SpecDocument, spec_id: str) -> str:
        """Read the title of a page: the words of its heading after its ID.

        Args:
            document (SpecDocument): The page.
            spec_id (str): The ID of the page.

        Returns:
            str: The title, empty when the heading holds none.
        """
        return (document.title() or "").split(f" {spec_id} ", 1)[-1].strip()

    def _store(self, path: Path, text: Optional[str], tree: SpecTree, computed: Dict[Path, str]) -> None:
        """Keep a new text when it differs from the current one.

        Args:
            path (Path): The file.
            text (Optional[str]): The new text, or ``None`` for nothing.
            tree (SpecTree): The living specifications.
            computed (Dict[Path, str]): The texts computed so far, changed in place.
        """
        if text is None or text == self._text(path, tree, computed):
            self.logger.debug("Kept %s as it is.", path.name)
            return
        computed[path] = text
        self.logger.debug("Computed a new text for %s.", path.name)

    def _retitle(self, item: SpecChangeItem, path: Path, tree: SpecTree, computed: Dict[Path, str]) -> None:
        """Carry a new title to the README row and to the footers that link the page.

        Args:
            item (SpecChangeItem): The modified item, holding the new title.
            path (Path): The page.
            tree (SpecTree): The living specifications.
            computed (Dict[Path, str]): The texts computed so far, changed in place.
        """
        readme = path.parent / self.README
        text = self._text(readme, tree, computed)
        if text is not None:
            self._store(readme, self.readme.retitled(text, item.id, item.title), tree, computed)
        label = f"{item.id} {item.title}"
        for neighbour in tree.pages():
            if neighbour.path.parent != path.parent or neighbour.path == path:
                continue
            current = self._text(neighbour.path, tree, computed)
            if current is not None:
                self._store(neighbour.path, self.page.relabelled(current, path.name, label), tree, computed)
        self.logger.info("Carried the new title of %s.", item.id)

    def _modify(self, item: SpecChangeItem, tree: SpecTree, computed: Dict[Path, str]) -> None:
        """Compute the texts of a modified item.

        Args:
            item (SpecChangeItem): The modified item.
            tree (SpecTree): The living specifications.
            computed (Dict[Path, str]): The texts computed so far, changed in place.
        """
        path = tree.holders(item.id)[0].path
        document = self._document(path, tree, computed)
        old_title = self._title(document, item.id)
        computed[path] = self.page.replaced(document, item)
        if old_title != item.title:
            self._retitle(item, path, tree, computed)
        self.logger.info("Computed the text of the modified %s.", item.id)

    def _withdraw(self, spec_id: str, tree: SpecTree, computed: Dict[Path, str]) -> None:
        """Compute the texts of a removed item: its page and its row marked withdrawn.

        Args:
            spec_id (str): The ID of the removed item.
            tree (SpecTree): The living specifications.
            computed (Dict[Path, str]): The texts computed so far, changed in place.
        """
        path = tree.holders(spec_id)[0].path
        computed[path] = self.page.withdrawn(self._document(path, tree, computed))
        readme = path.parent / self.README
        text = self._text(readme, tree, computed)
        if text is not None:
            self._store(readme, self.readme.withdrawn(text, spec_id), tree, computed)
        self.logger.info("Computed the text of the removed %s.", spec_id)

    def _previous(
        self, kind: SpecKind, spec_id: SpecId, folder: Path, tree: SpecTree, computed: Mapping[Path, str]
    ) -> Optional[Path]:
        """Find the page with the highest number below an added one, on disk or added.

        Args:
            kind (SpecKind): The kind of the added page.
            spec_id (SpecId): The ID of the added page.
            folder (Path): The owner folder.
            tree (SpecTree): The living specifications.
            computed (Mapping[Path, str]): The texts computed so far.

        Returns:
            Optional[Path]: The previous page, or ``None`` for the first page.
        """
        candidates: Set[Path] = {document.path for document in tree.pages()} | set(computed)
        best: Optional[Path] = None
        best_number = 0
        for path in sorted(candidates):
            if path.parent != folder:
                continue
            found = self.allocator.parse(path.name, kind, spec_id.owner)
            if found is not None and best_number < found.number < spec_id.number:
                best = path
                best_number = found.number
        self.logger.debug("The previous page of %s is %s.", spec_id.text, best.name if best else "none")
        return best

    def _link(self, path: Path, tree: SpecTree, computed: Mapping[Path, str]) -> str:
        """Build the link to a page from its current text.

        Args:
            path (Path): The page.
            tree (SpecTree): The living specifications.
            computed (Mapping[Path, str]): The texts computed so far.

        Returns:
            str: ``[<heading without its icon>](<file name>)``.
        """
        title = self._document(path, tree, computed).title() or path.stem
        self.logger.debug("Linked %s.", path.name)
        return f"[{title.split(' ', 1)[-1]}]({path.name})"

    def _add_one(
        self,
        planned: Tuple[SpecId, SpecChangeItem, SpecKind, Path],
        tree: SpecTree,
        computed: Dict[Path, str],
        records: Dict[Path, str],
    ) -> None:
        """Compute the texts of an added item: its page, the next link of the previous page, the row and the record.

        Args:
            planned (Tuple[SpecId, SpecChangeItem, SpecKind, Path]): The parsed ID, the item, its kind and its owner
                folder.
            tree (SpecTree): The living specifications.
            computed (Dict[Path, str]): The texts computed so far, changed in place.
            records (Dict[Path, str]): The texts of the records of IDs computed so far, changed in place.
        """
        spec_id, item, kind, folder = planned
        name = self.creation.file_name(spec_id, item.title)
        path = folder / name
        label = item.heading.removeprefix(SpecChangeItem.HEADING_START)
        previous = self._previous(kind, spec_id, folder, tree, computed)
        footer = self.navigation.footer(self._link(previous, tree, computed) if previous else None)
        breadcrumb = self.navigation.breadcrumb(self.specs_root, folder, label)
        computed[path] = f"{breadcrumb}\n\n{item.text}\n\n{SpecPageNavigation.RULE}\n\n{footer}\n"
        if previous is not None:
            text = self._text(previous, tree, computed) or ""
            link = f"[{label.split(' ', 1)[-1]}]({name})"
            computed[previous] = self.navigation.linked(text, previous, link)
        readme = folder / self.README
        readme_text = self._text(readme, tree, computed)
        if readme_text is not None:
            computed[readme] = self.navigation.listed(readme_text, readme, kind.icon, spec_id, item.title, name)
        else:
            self.logger.warning("The folder %s has no README to list %s.", folder.name, spec_id.text)
        record = folder / SpecIdAllocator.RECORD_NAME
        if record in records:
            records[record] = records[record].rstrip("\n") + f"\n- {spec_id.text}\n"
        else:
            records[record] = self.allocator.record_with(folder, spec_id)
        self.logger.info("Computed the texts of the added %s.", spec_id.text)

    def _planned(
        self, items: List[SpecChangeItem], tree: SpecTree
    ) -> List[Tuple[SpecId, SpecChangeItem, SpecKind, Path]]:
        """Resolve the added items and sort them by owner folder and number.

        Args:
            items (List[SpecChangeItem]): The added items, which have no problem.
            tree (SpecTree): The living specifications.

        Returns:
            List[Tuple[SpecId, SpecChangeItem, SpecKind, Path]]: The parsed ID, the item, its kind and its owner
                folder, in the order they are applied.
        """
        planned: List[Tuple[SpecId, SpecChangeItem, SpecKind, Path]] = []
        for item in items:
            kind = self._kind(item.id, tree)
            if kind is None:
                continue
            owner = self._owner(item.id, kind)
            spec_id = self.allocator.parse(item.id, kind, owner)
            if spec_id is not None:
                planned.append((spec_id, item, kind, self.creation.owner_folder(kind, owner)))
        planned.sort(key=lambda each: (each[3].as_posix(), each[0].number))
        self.logger.debug("Planned %d additions.", len(planned))
        return planned

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, proposal: SpecChangeProposal, tree: SpecTree) -> List[str]:
        """List what stops a proposal from being merged.

        Args:
            proposal (SpecChangeProposal): The proposal.
            tree (SpecTree): The living specifications.

        Returns:
            List[str]: One sentence per item with a problem, in the order added, modified, removed.
        """
        found: List[str] = []
        for item in proposal.added:
            problem = self._added_problem(item, tree)
            if problem is not None:
                found.append(problem)
        for item in proposal.modified:
            if not tree.holders(item.id):
                found.append(f"Modified {item.id}: no page holds this ID.")
        for spec_id in proposal.removed:
            if not tree.holders(spec_id):
                found.append(f"Removed {spec_id}: no page holds this ID.")
        self.logger.info("Found %d problems in the proposal of %s.", len(found), proposal.ticket)
        return found

    def stale(self, proposal: SpecChangeProposal, tree: SpecTree) -> List[Tuple[str, str, str]]:
        """List the modified and removed pages that changed since the proposal was written.

        Args:
            proposal (SpecChangeProposal): The proposal.
            tree (SpecTree): The living specifications.

        Returns:
            List[Tuple[str, str, str]]: For each ID whose living digest differs from its base row or has none: the
                ID, the page relative to the specifications folder with ``/``, and the current digest.
        """
        found: List[Tuple[str, str, str]] = []
        base = {entry.key: entry.value for entry in proposal.base}
        for spec_id in [item.id for item in proposal.modified] + list(proposal.removed):
            holders = tree.holders(spec_id)
            if not holders:
                continue
            digest = self.page.digest(holders[0])
            if base.get(spec_id) != digest:
                found.append((spec_id, holders[0].relative, digest))
        self.logger.info("Found %d stale pages for %s.", len(found), proposal.ticket)
        return found

    def texts(self, proposal: SpecChangeProposal, tree: SpecTree) -> List[SpecChangeText]:
        """Compute the whole new text of every file the merge writes.

        Args:
            proposal (SpecChangeProposal): The proposal.
            tree (SpecTree): The living specifications.

        Returns:
            List[SpecChangeText]: The text of each file with its absolute path: the pages, the neighbours whose footer
                changes, the READMEs, and the records of IDs last.

        Notes:
            - **Call it only when ``problems`` is empty.**
            - Modified and removed items are applied first, then the additions of each folder by number, all on the
              texts already computed, so that two changes of one file are both kept.
        """
        computed: Dict[Path, str] = {}
        records: Dict[Path, str] = {}
        for item in proposal.modified:
            self._modify(item, tree, computed)
        for spec_id in proposal.removed:
            self._withdraw(spec_id, tree, computed)
        for planned in self._planned(proposal.added, tree):
            self._add_one(planned, tree, computed, records)
        computed.update(records)
        self.logger.info("Computed %d texts for %s.", len(computed), proposal.ticket)
        return [SpecChangeText(path=path, text=text) for path, text in computed.items()]

    def changes(
        self, proposal: SpecChangeProposal, texts: Sequence[SpecChangeText], tree: SpecTree
    ) -> List[FileChange]:
        """List the files the merge writes.

        Args:
            proposal (SpecChangeProposal): The proposal.
            texts (Sequence[SpecChangeText]): The texts of ``texts``.
            tree (SpecTree): The living specifications.

        Returns:
            List[FileChange]: One per text, its path relative to the project root with ``/``: ``ADDED`` for a file not
                on disk, ``REMOVED`` for the page of a removed item, ``CHANGED`` for the others.
        """
        removed: Set[Path] = {tree.holders(spec_id)[0].path for spec_id in proposal.removed if tree.holders(spec_id)}
        found: List[FileChange] = []
        for item in texts:
            path = item.path
            relative = path.relative_to(self.roots.project).as_posix()
            if path in removed:
                found.append(FileChange(path=relative, kind=ChangeKind.REMOVED, reason=self.WITHDRAWN_REASON))
            elif path.exists():
                found.append(FileChange(path=relative, kind=ChangeKind.CHANGED))
            else:
                found.append(FileChange(path=relative, kind=ChangeKind.ADDED))
        self.logger.info("Listed %d file changes for %s.", len(found), proposal.ticket)
        return found
