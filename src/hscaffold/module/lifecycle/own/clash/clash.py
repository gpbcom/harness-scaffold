from __future__ import annotations

# Standard library imports
from itertools import count
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Iterable, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice
from hscaffold.module.lifecycle.own.exception import SEOwnClashUnmovable


class NameClashResolver:
    """The team files that carry the name of a harness file: finding them, asking and applying the choice (BR-F2-07).

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` with the settings of adoption.
        SUFFIX_KEY (ClassVar[str]): The key of the suffix of a renamed file.
        DEFAULT_SUFFIX (ClassVar[str]): The suffix when ``app.yaml`` gives none.
        OVERRIDES_FOLDER (ClassVar[str]): The folder of the overrides, relative to the scope root.
        QUESTION (ClassVar[str]): The question asked for each clash.
        OPTIONS (ClassVar[Tuple[ClashChoice, ...]]): The choices offered, the recommended one first.
        COMMAND_KINDS (ClassVar[Tuple[ManagedFileKind, ...]]): The kinds whose name is a command of the harness.
        root (Path): The scope root.
        console (TerminalConsole): The console that asks.
        app_config (AppConfigFile): The reader of ``app.yaml``.
        suffix (str): The suffix of a renamed file.
        logger (Logger): The logger of the resolver.

    Notes:
        - The entity of a path is the folder below the kind folder of its tool folder, else the file itself.
    """

    SECTION: ClassVar[str] = "adoption"
    SUFFIX_KEY: ClassVar[str] = "rename-suffix"
    DEFAULT_SUFFIX: ClassVar[str] = "-team"
    OVERRIDES_FOLDER: ClassVar[str] = ".hscaffold/overrides"
    QUESTION: ClassVar[str] = (
        "{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?"
    )
    OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE)
    COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL)

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        app_config: Optional[AppConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the resolver of a scope.

        Args:
            root (Path): The scope root.
            console (Optional[TerminalConsole]): The console that asks, a new one by default.
            app_config (Optional[AppConfigFile]): The reader of ``app.yaml``, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.console = console if console else TerminalConsole()
        self.app_config = app_config if app_config else AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)
        configured = self.app_config.find(self.SECTION, self.SUFFIX_KEY)
        self.suffix = self.DEFAULT_SUFFIX if configured is None else str(configured)

    ############################
    # Internal Helpers Methods #
    ############################

    def _entity(self, path: str) -> PurePosixPath:
        """Give the part of a path that names its entity.

        Args:
            path (str): The path, relative to the scope root, with ``/``.

        Returns:
            PurePosixPath: The folder between the kind folder and the file when there is one, else the path.
        """
        parts = PurePosixPath(path).parts
        entity = PurePosixPath(*parts[:3]) if len(parts) > 3 else PurePosixPath(path)
        self.logger.debug("The entity of %s is %s.", path, entity)
        return entity

    def _unmovable(self, path: str, reason: str) -> SEOwnClashUnmovable:
        """Build the error of a clashing file that cannot be handled.

        Args:
            path (str): The path of the clashing file.
            reason (str): Why it cannot be handled.

        Returns:
            SEOwnClashUnmovable: The error to raise.
        """
        self.logger.debug("Built the error of %s.", path)
        return SEOwnClashUnmovable(
            f"Cannot handle the clashing file {path}: {reason}.",
            "Check the file, its folder and your rights on them, then run the command again.",
        )

    def _read(self, path: str) -> bytes:
        """Read a file of the scope.

        Args:
            path (str): The path, relative to the scope root.

        Returns:
            bytes: The bytes of the file.

        Raises:
            SEOwnClashUnmovable: If the file cannot be read.
        """
        try:
            content = (self.root / path).read_bytes()
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise self._unmovable(path, type(error).__name__) from error
        self.logger.debug("Read %s.", path)
        return content

    def _override(self, path: str) -> None:
        """Copy a team file into the overrides folder, at the same path.

        Args:
            path (str): The path of the team's file.

        Raises:
            SEOwnClashUnmovable: If the copy fails, or another override is already there.
        """
        content = self._read(path)
        target = self.root / self.OVERRIDES_FOLDER / path
        try:
            if target.exists() and target.read_bytes() != content:
                self.logger.error("Another override of %s is already in %s.", path, self.OVERRIDES_FOLDER)
                raise self._unmovable(path, "another override is already at its place")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        except OSError as error:
            self.logger.error("Cannot copy %s: %s.", path, type(error).__name__)
            raise self._unmovable(path, type(error).__name__) from error
        self.logger.info("Copied %s into %s.", path, self.OVERRIDES_FOLDER)

    def _rename(self, clash: NameClash) -> List[str]:
        """Move the entity of a clash to its renamed place.

        Args:
            clash (NameClash): The clash to rename.

        Returns:
            List[str]: The new paths of the files moved.

        Raises:
            SEOwnClashUnmovable: If the move fails, or the renamed place is taken.
        """
        entity = self._entity(clash.path)
        renamed = self._entity(clash.renamed_to)
        source = self.root / entity
        target = self.root / renamed
        try:
            if target.exists() or target.is_symlink():
                self.logger.error("Cannot rename %s: %s already exists.", entity, renamed)
                raise self._unmovable(clash.path, f"{renamed} already exists")
            source.rename(target)
            found = [target] if target.is_file() else [item for item in target.rglob("*") if item.is_file()]
        except OSError as error:
            self.logger.error("Cannot rename %s: %s.", entity, type(error).__name__)
            raise self._unmovable(clash.path, type(error).__name__) from error
        self.logger.info("Renamed %s to %s.", entity, renamed)
        return [item.relative_to(self.root).as_posix() for item in found]

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(
        self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]
    ) -> List[NameClash]:
        """Find the team files that carry the name of a rendered file and differ from it, writing nothing.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The rendered files with their bytes.
            manifest (Optional[Manifest]): The manifest of the scope, if any.
            folders (Sequence[str]): The folders of the chosen tools.

        Returns:
            List[NameClash]: The clashes, sorted by path, each with its renamed place and the choice to rename.

        Raises:
            SEOwnClashUnmovable: If a file of the team cannot be read.
        """
        taken = [file.path for file, _ in files]
        clashes: List[NameClash] = []
        for file, content in files:
            entry = manifest.entry(file.path) if manifest else None
            inside = any(file.path.startswith(folder.rstrip("/") + "/") for folder in folders)
            if not inside or (entry is not None and not entry.is_team_owned):
                continue
            if not (self.root / file.path).is_file() or self._read(file.path) == content:
                continue
            entity = self._entity(file.path)
            name = entity.name if str(entity) != file.path else entity.stem
            clashes.append(
                NameClash(
                    path=file.path,
                    renamed_to=self.renamed(file.path, taken),
                    choice=ClashChoice.RENAME,
                    hidden_command=name if file.kind in self.COMMAND_KINDS else None,
                )
            )
        self.logger.info("Found %d name clashes.", len(clashes))
        return sorted(clashes, key=lambda clash: clash.path)

    def renamed(self, path: str, taken: Iterable[str]) -> str:
        """Work out the free suffixed path of a team file.

        Args:
            path (str): The path of the team's file.
            taken (Iterable[str]): The paths that will be written.

        Returns:
            str: The path with the suffix on its entity, followed by ``-2``, ``-3``... while the name is taken.
        """
        reserved = [PurePosixPath(item) for item in taken]
        entity = self._entity(path)
        is_file = str(entity) == path
        stem = entity.stem if is_file else entity.name
        extension = entity.suffix if is_file else ""
        for number in count(1):
            tail = "" if number == 1 else f"-{number}"
            candidate = entity.with_name(f"{stem}{self.suffix}{tail}{extension}")
            target = self.root / candidate
            used = any(item == candidate or candidate in item.parents for item in reserved)
            if not used and not target.exists() and not target.is_symlink():
                break
        renamed = (candidate / PurePosixPath(path).relative_to(entity)).as_posix()
        self.logger.debug("%s would be renamed to %s.", path, renamed)
        return renamed

    def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]:
        """Ask what to do with each clash.

        Args:
            clashes (Sequence[NameClash]): The clashes found.
            assume_yes (bool): Whether to take the recommended choice, rename, without asking.

        Returns:
            Optional[List[NameClash]]: The clashes with their choice, or ``None`` when no terminal can answer.
        """
        if assume_yes:
            self.logger.info("Chose to rename %d clashing files.", len(clashes))
            return [clash.model_copy(update={"choice": ClashChoice.RENAME}) for clash in clashes]
        answered: List[NameClash] = []
        values = [choice.value for choice in self.OPTIONS]
        for clash in clashes:
            prompt = ChoicePrompt(
                self.console,
                self.QUESTION.format(path=clash.path),
                "--yes",
                values,
                default=ClashChoice.RENAME.value,
            )
            try:
                answer = prompt.ask()
            except SETerminalNonInteractiveError:
                self.logger.warning("No answer for the clash of %s, so nothing is to be written.", clash.path)
                return None
            answered.append(clash.model_copy(update={"choice": ClashChoice(answer)}))
        self.logger.info("Asked about %d clashing files.", len(answered))
        return answered

    def move(self, clashes: Sequence[NameClash]) -> List[str]:
        """Apply the choice of each clash on the disk.

        Args:
            clashes (Sequence[NameClash]): The clashes with their choice.

        Returns:
            List[str]: The new paths of the files renamed, sorted, to be listed team-owned.

        Raises:
            SEOwnClashUnmovable: If a file cannot be renamed or copied.

        Notes:
            - Overrides are copied before any rename, since a renamed folder may hold one of them.
            - An entity with several clashing files is moved once.
        """
        renames: List[NameClash] = []
        for clash in clashes:
            match clash.choice:
                case ClashChoice.RENAME:
                    renames.append(clash)
                case ClashChoice.OVERRIDE:
                    self._override(clash.path)
                case ClashChoice.REPLACE:
                    self.logger.debug("Left %s to be replaced after its backup.", clash.path)
        moved: List[str] = []
        for clash in {self._entity(clash.path): clash for clash in renames}.values():
            moved.extend(self._rename(clash))
        self.logger.info("Moved %d files of the team.", len(moved))
        return sorted(moved)

    def batch(
        self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]
    ) -> List[Tuple[ManagedFile, bytes]]:
        """Give the files to write, the team's bytes replacing the harness's for each kept override.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The rendered files with their bytes.
            clashes (Sequence[NameClash]): The clashes with their choice.

        Returns:
            List[Tuple[ManagedFile, bytes]]: The files, in the same order.

        Raises:
            SEOwnClashUnmovable: If the file of an override cannot be read.
        """
        kept = {clash.path for clash in clashes if clash.choice is ClashChoice.OVERRIDE}
        batch: List[Tuple[ManagedFile, bytes]] = []
        for file, content in files:
            if file.path not in kept:
                batch.append((file, content))
                continue
            override = f"{self.OVERRIDES_FOLDER}/{file.path}"
            source = file.path if (self.root / file.path).is_file() else override
            batch.append((file.model_copy(update={"override": override}), self._read(source)))
        self.logger.debug("Kept %d overrides in the batch.", len(kept))
        return batch
