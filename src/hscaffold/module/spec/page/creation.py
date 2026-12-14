from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.exception.enums import ExitCode
from hscaffold.model.config.ai.tool.enums import AiToolScope
from hscaffold.model.config.harness.config.config import HarnessConfig
from hscaffold.model.lifecycle.root.roots import ScopeRoots
from hscaffold.model.spec.id.id import SpecId
from hscaffold.model.spec.kind.enums import SpecOwnerKind
from hscaffold.model.spec.kind.kind import SpecKind
from hscaffold.model.spec.page.exception import SEInvalidSpecPageRequestException
from hscaffold.model.spec.page.request import SpecPageRequest
from hscaffold.module.lifecycle.lifecycle import LifecycleFlow
from hscaffold.module.spec.exception import (
    SESpecContentsUnparsable,
    SESpecFolderInvalid,
    SESpecModuleOff,
    SESpecOwnerFolderMissing,
    SESpecOwnerInvalid,
    SESpecPageRequestInvalid,
    SESpecPageUnwritable,
)
from hscaffold.module.spec.id.allocator import SpecIdAllocator
from hscaffold.module.spec.id.lock import IdAllocationLock
from hscaffold.module.spec.id.record import RetiredIdRecord
from hscaffold.module.spec.page.batch import PageBatchFile
from hscaffold.module.spec.page.kind.catalog import SpecKindCatalog
from hscaffold.module.spec.page.name import PageFileName
from hscaffold.module.spec.page.navigation.contents import SpecFolderContents
from hscaffold.module.spec.page.navigation.link import SpecPageNavigation
from hscaffold.module.spec.page.template import PageTemplateSource
from hscaffold.module.spec.page.transaction import SpecWriteTransaction
from hscaffold.terminal.console.console import TerminalConsole


class SpecPageCreation(LifecycleFlow):
    """The creation of specification pages with their next free ID, the flow behind ``hscaffold spec new``.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        DEFAULT_FOLDER (ClassVar[str]): The folder of the specifications, relative to the project root.
        MODULE_KEY (ClassVar[str]): The key of ``harness.yaml`` that switches the module on.
        README (ClassVar[str]): The name of the README of a folder.
        OWNER_PATTERN (ClassVar[str]): The pattern of an owner, a capability or a technical capability.
        root (Path): The project root.
        folder (str): The specifications folder relative to the root, with ``/`` separators.
        lock_timeout_s (Optional[float]): The time to wait for the ID lock, its default when ``None``.
        catalog(SpecKindCatalog): The kinds of page.
        logger (Logger): Logger instance.

    Notes:
        - **Every refusal comes before the lock is taken, and the lock is always released.**
        - **A page, its neighbours, its README and the ID record are written in one transaction**, the record last, so
          that a failure writes nothing and takes no ID.
        - **No content of a file is logged**, only paths and counts.
    """

    COMMAND: ClassVar[str] = "spec new"
    DEFAULT_FOLDER: ClassVar[str] = "docs/specs"
    MODULE_KEY: ClassVar[str] = "modules.specs"
    README: ClassVar[str] = "README.md"
    OWNER_PATTERN: ClassVar[str] = r"^(F[1-9][0-9]*|T[0-9]{2})$"

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        lock_timeout_s: Optional[float] = None,
        catalog: Optional[SpecKindCatalog] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            lock_timeout_s (Optional[float]): The time to wait for the ID lock, its default when ``None``.
            catalog(Optional[SpecKindCatalog]): The kinds, a new catalogue when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, AiToolScope.PROJECT, console)
        self.logger = logger if logger else getLogger(__name__)
        self.root = roots.project
        self.folder = folder if folder is not None else self.DEFAULT_FOLDER
        self.lock_timeout_s = lock_timeout_s
        self.catalog = catalog if catalog else SpecKindCatalog()

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalised_folder(self, folder: str) -> str:
        """Read the folder the person gave and refuse one outside the project.

        Args:
            folder (str): The folder as given.

        Returns:
            str: The folder with ``/`` separators and no trailing ``/``.

        Raises:
            SESpecFolderInvalid: When the folder is empty, absolute or holds a ``.`` or ``..`` segment.
        """
        text = folder.replace("\\", "/")
        if text.endswith("/"):
            text = text.rstrip("/") or "/"
        segments = text.split("/")
        if (
            not text.strip()
            or text.startswith("/")
            or re.match(r"^[A-Za-z]:", text)
            or "." in segments
            or ".." in segments
        ):
            self.logger.error("The specifications folder %r is not usable.", folder)
            raise SESpecFolderInvalid(
                f"Invalid folder: {folder!r}.",
                "Give a folder below the project root, such as docs/specs.",
            )
        self.logger.debug("Using the specifications folder %s.", text)
        return text

    def _owner_problem(self, kind: SpecKind, owner: Optional[str]) -> Optional[str]:
        """Find what is wrong with an owner.

        Args:
            kind (SpecKind): The kind of the page.
            owner (Optional[str]): The owner as given, or ``None``.

        Returns:
            Optional[str]: A sentence that says what is wrong, or ``None`` when the owner fits the kind.
        """
        self.logger.debug("Checking the owner %r of the kind %s.", owner, kind.code)
        match kind.owner:
            case SpecOwnerKind.NONE:
                return f"The kind {kind.code} takes no owner." if owner is not None else None
            case SpecOwnerKind.FUNCTIONAL | SpecOwnerKind.TECHNICAL:
                letter = "F" if kind.owner == SpecOwnerKind.FUNCTIONAL else "T"
                if owner is None:
                    return f"The kind {kind.code} needs an owner."
                if not re.match(self.OWNER_PATTERN, owner):
                    return "Write F<number> or T<two digits>."
                if not owner.startswith(letter):
                    return f"The kind {kind.code} needs an owner starting with {letter}."
        return None

    def _check_owner(self, kind: SpecKind, owner: Optional[str]) -> None:
        """Refuse an owner that does not fit the kind.

        Args:
            kind (SpecKind): The kind of the page.
            owner (Optional[str]): The owner as given, or ``None``.

        Raises:
            SESpecOwnerInvalid: When the owner is missing, given for a kind with none, malformed or of the wrong kind.
        """
        problem = self._owner_problem(kind, owner)
        if problem is not None:
            self.logger.error("The owner %r does not fit the kind %s.", owner, kind.code)
            raise SESpecOwnerInvalid(f"Invalid owner: {owner!r}. {problem}", "Give an owner that fits the kind.")
        self.logger.debug("The owner %r fits the kind %s.", owner, kind.code)

    def _previous_page(self, kind: SpecKind, owner: Optional[str], folder: Path, number: int) -> Optional[Path]:
        """Find the page of the same kind and owner with the highest number below the new one.

        Args:
            kind (SpecKind): The kind of the page.
            owner (Optional[str]): The owner, or ``None``.
            folder (Path): The owner folder.
            number (int): The number of the new page.

        Returns:
            Optional[Path]: The previous page, or ``None`` for the first page.
        """
        allocator = SpecIdAllocator()
        best: Optional[Path] = None
        best_number = 0
        for path in sorted(folder.glob("*.md")):
            found = allocator.parse(path.name, kind, owner)
            if found is not None and best_number < found.number < number:
                best = path
                best_number = found.number
        self.logger.debug("The previous page is %s.", best.name if best else "none")
        return best

    def _read_readme(self, readme: Path) -> str:
        """Read the README of an owner folder.

        Args:
            readme (Path): The README.

        Returns:
            str: Its text.

        Raises:
            SESpecContentsUnparsable: When the README is missing or unreadable.
        """
        try:
            return readme.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", readme, type(error).__name__)
            raise SESpecContentsUnparsable(
                f"Cannot read the README {readme}: {type(error).__name__}.",
                "Give the folder a README with a Contents table.",
            ) from error

    def _page_texts(
        self, request: SpecPageRequest, kind: SpecKind, folder: Path, config: HarnessConfig
    ) -> Tuple[Dict[Path, str], str, str]:
        """Compute every text of one page, writing nothing.

        Args:
            request (SpecPageRequest): The page to create.
            kind (SpecKind): The kind of the page.
            folder (Path): The owner folder.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Tuple[Dict[Path, str], str, str]: The text of each file in write order, the ID text and the path of the
                page relative to the project root, with ``/``.

        Raises:
            SESpecPageUnwritable: When the page file already exists.
            SESpecContentsUnparsable: When the README has no usable Contents.
            SESpecNavigationUnparsable: When a breadcrumb or a footer cannot be built.
            SESpecIdRecordUnreadable: When the record cannot be read.
        """
        specs_root = self.root / self.folder
        spec_id: SpecId = SpecIdAllocator().next_id(kind, request.owner, folder)
        name = PageFileName().file_name(spec_id, request.title)
        page_path = folder / name
        if page_path.exists():
            self.logger.error("The page %s already exists.", page_path)
            raise SESpecPageUnwritable(
                f"The page {page_path.relative_to(self.root).as_posix()} already exists.",
                "Pick another title, or remove the page first.",
            )
        label = f"{spec_id.text} {request.title}"
        readme = folder / self.README
        readme_text = self._read_readme(readme)
        navigation = SpecPageNavigation()
        previous = self._previous_page(kind, request.owner, folder, spec_id.number)
        footer = navigation.footer(navigation.link(previous) if previous else None)
        breadcrumb = navigation.breadcrumb(specs_root, folder, f"{kind.icon} {label}")
        template = PageTemplateSource(self.root, self.folder)
        page = template.page(template.text(kind, config), f"# {kind.icon} {label}", breadcrumb, footer)
        texts: Dict[Path, str] = {page_path: page}
        if previous is not None:
            texts[previous] = navigation.linked(previous.read_text(encoding="utf-8"), previous, f"[{label}]({name})")
        texts[readme] = SpecFolderContents().added(readme_text, readme, kind.icon, spec_id, request.title, name)
        record = RetiredIdRecord()
        texts[folder / record.FILE_NAME] = record.render(folder, spec_id)
        self.logger.debug("Computed %d texts for %s.", len(texts), spec_id.text)
        return texts, spec_id.text, page_path.relative_to(self.root).as_posix()

    def _requests(
        self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]
    ) -> List[SpecPageRequest]:
        """Build the requests of the command line.

        Args:
            kind (Optional[str]): The kind code.
            owner (Optional[str]): The owner.
            title (Optional[str]): The title.
            batch (Optional[str]): The batch file, relative to the project root.

        Returns:
            List[SpecPageRequest]: The requests, in order.

        Raises:
            SESpecPageRequestInvalid: When the arguments contradict each other or the model refuses the request.
        """
        if batch is not None:
            if kind is not None or title is not None:
                self.logger.error("A batch was given with a kind or a title.")
                raise SESpecPageRequestInvalid(
                    "A batch file was given with a kind or a title.",
                    "Give either a batch file, or a kind and a title.",
                )
            return PageBatchFile().read(self.root / batch)
        if kind is None or title is None:
            self.logger.error("No batch, and no kind or no title.")
            raise SESpecPageRequestInvalid(
                "Neither a batch file nor a kind and a title were given.",
                "Give a kind and a title, or a batch file.",
            )
        try:
            return [SpecPageRequest(kind=kind, owner=owner, title=title)]
        except (SEInvalidSpecPageRequestException, ValidationError) as error:
            self.logger.error("The page request is refused: %s.", type(error).__name__)
            raise SESpecPageRequestInvalid(
                f"The page request is invalid: {type(error).__name__}.",
                "Give a kind, an optional owner and a one-line title.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def owner_folder(self, kind: SpecKind, owner: Optional[str]) -> Path:
        """Find the folder a page of a kind and owner goes in, creating nothing.

        Args:
            kind (SpecKind): The kind of the page.
            owner (Optional[str]): The owner, such as ``F4`` or ``T01``, or ``None`` for a kind with none.

        Returns:
            Path: The folder.

        Raises:
            SESpecOwnerInvalid: When the owner does not fit the kind.
            SESpecOwnerFolderMissing: When the folder or its kind folder does not exist.
        """
        self._check_owner(kind, owner)
        section = self.root / self.folder / kind.section
        expected = f"{self.folder}/{kind.section}"
        found: Optional[Path] = section if section.is_dir() else None
        if owner is not None:
            prefix = f"{owner[0].lower()}{int(owner[1:]):02d}"
            expected = f"{expected}/{prefix}-<name>" + (f"/{kind.folder}" if kind.folder else "")
            found = None
            for candidate in sorted(section.glob(f"{prefix}-*")) if section.is_dir() else []:
                target = candidate / kind.folder if kind.folder else candidate
                if target.is_dir():
                    found = target
                    break
        if found is None:
            self.logger.error("The folder %s does not exist.", expected)
            raise SESpecOwnerFolderMissing(
                f"The folder {expected} does not exist.",
                "Create the owner folder and its README first, or check the owner.",
            )
        self.logger.debug("The owner folder of %r is %s.", owner, found.name)
        return found

    def create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]:
        """Create the pages in order, each in its own transaction under one lock.

        Args:
            requests (Sequence[SpecPageRequest]): The pages to create.

        Returns:
            List[Tuple[str, str]]: The ID text and the path relative to the project root, with ``/``, of each page.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecKindUnknown: When a kind is unknown.
            SESpecOwnerInvalid: When an owner does not fit its kind.
            SESpecOwnerFolderMissing: When an owner folder is missing.
            SESpecIdLockTimeout: When the ID lock stays held.
            SESpecContentsUnparsable: When a folder README has no usable Contents.
            SESpecNavigationUnparsable: When a breadcrumb or a footer cannot be built.
            SESpecIdRecordUnreadable: When the record cannot be read.
            SESpecPageUnwritable: When a page exists or a file cannot be written.
        """
        config = self._load_config()
        if not config.modules.specs:
            self.logger.error("The module %s is off.", self.MODULE_KEY)
            raise SESpecModuleOff(
                f"The module {self.MODULE_KEY} is false in {self.CONFIG_FILE}.",
                f"Set {self.MODULE_KEY} to true in {self.CONFIG_FILE}.",
            )
        self.folder = self._normalised_folder(self.folder)
        planned: List[Tuple[SpecPageRequest, SpecKind, Path]] = []
        for request in requests:
            kind = self.catalog.find(request.kind)
            planned.append((request, kind, self.owner_folder(kind, request.owner)))
        results: List[Tuple[str, str]] = []
        lock = IdAllocationLock(self.root / self.folder, self.lock_timeout_s)
        lock.acquire()
        try:
            for request, kind, folder in planned:
                texts, id_text, path = self._page_texts(request, kind, folder, config)
                SpecWriteTransaction().write(texts)
                results.append((id_text, path))
                self.logger.info("Created the page %s at %s.", id_text, path)
        finally:
            lock.release()
        return results

    def new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode:
        """Create one page, or the pages of a batch file, and print each ID and path.

        Args:
            kind (Optional[str]): The kind code, such as ``br``.
            owner (Optional[str]): The owner, such as ``F4``.
            title (Optional[str]): The title of the page.
            batch (Optional[str]): A batch file, relative to the project root.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SESpecPageRequestInvalid: When the arguments contradict each other or the model refuses the request.
        """
        requests = self._requests(kind, owner, title, batch)
        self.logger.debug("Creating %d pages.", len(requests))
        for spec_id, path in self.create_all(requests):
            self.console.write(f"{spec_id} {path}")
        return ExitCode.SUCCESS
