from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, Iterable, List, Mapping, Optional

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.extend.merge import OverrideMerge
from hscaffold.model.engine.managed.override.override import Override
from hscaffold.model.engine.managed.override.report import OverrideReport


class OverrideFolder:
    """The overrides folder of a scope, merged into the render at every generation and never written.

    Attributes:
        DEFAULT_FOLDER (ClassVar[str]): The overrides folder, relative to the scope root.
        root (Path): The root of the scope.
        path (Path): The overrides folder.
        merge (OverrideMerge): The merge of an override into its target.
        logger (Logger): The logger of the folder.

    Notes:
        - **This class only reads**: it never writes, moves or deletes a file.
        - **The content of an override is never logged**, only paths and type names.
    """

    DEFAULT_FOLDER: ClassVar[str] = ".hscaffold/overrides"

    def __init__(
        self,
        root: Path,
        folder: Optional[str] = None,
        merge: Optional[OverrideMerge] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the overrides folder of a scope.

        Args:
            root (Path): The root of the scope.
            folder (Optional[str]): The overrides folder relative to the root, the default one when empty.
            merge (Optional[OverrideMerge]): The merge to use, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.path = root / (folder or self.DEFAULT_FOLDER)
        self.merge = merge if merge else OverrideMerge()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalise(self, target: str) -> str:
        """Read a backslash as a slash.

        Args:
            target (str): The target path.

        Returns:
            str: The path with ``/`` separators.
        """
        return target.replace("\\", "/")

    def _escapes(self, target: str) -> SEOverrideInvalid:
        """Build the error of a target that leaves the overrides folder.

        Args:
            target (str): The target path, with ``/`` separators.

        Returns:
            SEOverrideInvalid: The error to raise.
        """
        return SEOverrideInvalid(
            f"The override of {target} leaves the overrides folder.",
            "Use a path inside the overrides folder, with no '..' segment.",
        )

    def _locate(self, target: str) -> Path:
        """Return the file of an override, checked to stay inside the folder.

        Args:
            target (str): The target path, with ``/`` separators.

        Returns:
            Path: The path of the override file, which may not exist.

        Raises:
            SEOverrideInvalid: If the target is absolute, holds a ``..`` segment or resolves outside the folder.
        """
        self.logger.debug("Locating the override of %s.", target)
        posix = PurePosixPath(target)
        if posix.is_absolute() or PurePosixPath(target.replace(":", "/", 1)).is_absolute() or ".." in posix.parts:
            self.logger.error("The override of %s leaves the overrides folder.", target)
            raise self._escapes(target)
        file = self.path / target
        try:
            inside = file.resolve().is_relative_to(self.path.resolve())
        except (OSError, RuntimeError) as error:
            self.logger.error("Cannot resolve the override of %s: %s.", target, type(error).__name__)
            raise SEOverrideInvalid(
                f"The override of {target} cannot be read.",
                "Check that the path of the override is a file that you may read.",
            ) from error
        if not inside:
            self.logger.error("The override of %s leaves the overrides folder.", target)
            raise self._escapes(target)
        return file

    ############################
    # Publicly Exposed Methods #
    ############################

    def targets(self) -> List[str]:
        """List the target of every file of the overrides folder.

        Returns:
            List[str]: The paths relative to the folder, with ``/`` separators, sorted.
        """
        if not self.path.is_dir():
            self.logger.debug("The overrides folder %s does not exist.", self.path)
            return []
        found = sorted(file.relative_to(self.path).as_posix() for file in self.path.rglob("*") if file.is_file())
        self.logger.debug("Found %d override files.", len(found))
        return found

    def read(self, target: str) -> Optional[Override]:
        """Read the override of a managed file.

        Args:
            target (str): The managed file's path relative to the scope root, a backslash read as ``/``.

        Returns:
            Optional[Override]: The override, or None when no file exists for the target.

        Raises:
            SEOverrideInvalid: If the target leaves the folder, or the file cannot be read, is not UTF-8 or is invalid.
        """
        target = self._normalise(target)
        file = self._locate(target)
        if not file.exists():
            self.logger.debug("No override for %s.", target)
            return None
        try:
            text = file.read_bytes().decode("utf-8")
        except UnicodeDecodeError as error:
            self.logger.error("The override of %s is not valid UTF-8.", target)
            raise SEOverrideInvalid(
                f"The override of {target} is not valid UTF-8.",
                "Save the override as UTF-8.",
            ) from error
        except OSError as error:
            self.logger.error("Cannot read the override of %s: %s.", target, type(error).__name__)
            raise SEOverrideInvalid(
                f"The override of {target} cannot be read.",
                "Check that the path of the override is a file that you may read.",
            ) from error
        self.logger.debug("Read the override of %s.", target)
        return self.merge.parse(target, text)

    def orphans(self, generated: Iterable[str]) -> List[str]:
        """List the overrides whose target is not generated.

        Args:
            generated (Iterable[str]): The paths of the generated files.

        Returns:
            List[str]: The orphan targets, sorted. Nothing is deleted.
        """
        known = {self._normalise(path) for path in generated}
        found = [target for target in self.targets() if target not in known]
        self.logger.debug("Found %d orphan overrides.", len(found))
        return found

    def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport:
        """Merge the overrides into a generation.

        Args:
            rendered (Mapping[str, str]): The rendered text of each generated target path.

        Returns:
            OverrideReport: The texts to write, the applied and skipped paths and the orphans.
        """
        merged: Dict[str, str] = {}
        applied: List[str] = []
        skipped: Dict[str, str] = {}
        for path in sorted(rendered):
            try:
                override = self.read(path)
                if override is None:
                    merged[path] = rendered[path]
                    continue
                merged[path] = self.merge.merge_override(rendered[path], override)
                applied.append(path)
            except SEOverrideInvalid as error:
                self.logger.warning("Skipped the override of %s: %s", path, error.cause)
                skipped[path] = error.cause
        orphans = self.orphans(rendered)
        self.logger.info(
            "Merged overrides: %d applied, %d skipped, %d orphans.", len(applied), len(skipped), len(orphans)
        )
        return OverrideReport(merged=merged, applied=applied, skipped=skipped, orphans=orphans)
