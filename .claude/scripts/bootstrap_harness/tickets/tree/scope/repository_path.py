from __future__ import annotations

# Standard library imports
import posixpath
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional, Tuple


class RepositoryPath:
    """The path of a file as the repository names it, from the path a worker or a tool printed (TKT-19).

    Attributes:
        WORKTREES (Tuple[str, ...]): The folders of a home, as path parts, that hold the worker worktrees.
        logger (Logger): Logger instance.

    Notes:
        - **A worker names a file by the path it sees** (T9.15, 2026-12-24): the doc-writer of K20 put
          ``<home>/.claude/worktrees/wf_6c3cddeb-d77-54/mkdocs.yml`` in ``blocked_by``, and ``adopt`` gave K20 that
          path, which is no file of the repository, while the ``mkdocs.yml`` it changed was owned by nobody.
        - An absolute path under the ticket's home becomes the path relative to it, and a path under a worker worktree
          ``.claude/worktrees/<name>/`` loses that prefix, so that both name the file the plan, the start rule's locks
          and ``finish`` see.
        - **An absolute path in a worker worktree is read first, whatever checkout holds it** (T7.05, 2026-12-24): the
          workers of a ticket whose home is a ticket worktree sit under the main checkout,
          ``<main>/.claude/worktrees/<name>/``, outside the home, so the path is what follows the last such segment.
        - A path that still points outside the repository (another folder, ``..``, a worktree's root) has no
          repository path: it is never judged nor given.
    """

    WORKTREES: ClassVar[Tuple[str, ...]] = (".claude", "worktrees")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reading of paths.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _homes(self, top: Path) -> List[PurePosixPath]:
        """Return the forms of the ticket's home an absolute path may start with: as given, absolute and resolved.

        Args:
            top (Path): The ticket's home.

        Returns:
            List[PurePosixPath]: Each form once, the longest first.
        """
        self.logger.debug("Homes: top %s.", top)
        forms = {PurePosixPath(top.absolute().as_posix()), PurePosixPath(top.resolve().as_posix())}
        return sorted(forms, key=lambda form: len(form.parts), reverse=True)

    def _below_last_worktree(self, parts: Tuple[str, ...]) -> Optional[Tuple[str, ...]]:
        """Return the parts of an absolute path below the last worker worktree segment ``.claude/worktrees/<name>/``.

        Args:
            parts (Tuple[str, ...]): The parts of the absolute path.

        Returns:
            Optional[Tuple[str, ...]]: The parts below the last segment, empty for a worktree's root, or ``None`` when
                the path holds no such segment.
        """
        size = len(self.WORKTREES)
        found = [index for index in range(len(parts) - size) if parts[index : index + size] == self.WORKTREES]
        if not found:
            return None
        self.logger.debug("%s is in the worker worktree %s.", "/".join(parts), parts[found[-1] + size])
        return parts[found[-1] + size + 1 :]

    def _outside_worktree(self, parts: Tuple[str, ...]) -> Tuple[str, ...]:
        """Remove each worker worktree prefix ``.claude/worktrees/<name>/`` a relative path starts with.

        Args:
            parts (Tuple[str, ...]): The parts of the relative path.

        Returns:
            Tuple[str, ...]: The parts below the worktree, the path itself when it starts with none, or nothing when
                it names a worktree's root.
        """
        size = len(self.WORKTREES)
        while parts[:size] == self.WORKTREES and len(parts) > size:
            self.logger.debug("%s is in the worker worktree %s.", "/".join(parts), parts[size])
            parts = parts[size + 1 :]
        return parts

    ############################
    # Publicly Exposed Methods #
    ############################

    def relative(self, top: Path, name: str) -> Optional[str]:
        """Return the path of a file relative to the repository, or ``None`` when it points outside it.

        Args:
            top (Path): The ticket's home.
            name (str): The path, as a worker, a tool or the plan wrote it.

        Returns:
            Optional[str]: The repository path, without ``./``, or ``None`` for an empty path, an absolute path outside
                the home and outside any worker worktree, one that climbs above it or one that names a worktree's root.
        """
        text = name.strip()
        path = PurePosixPath(text)
        below = self._below_last_worktree(path.parts) if text and path.is_absolute() else None
        if below is not None:
            path = PurePosixPath(*below) if below else PurePosixPath(".")
        elif text and path.is_absolute():
            home = next((form for form in self._homes(top) if path.is_relative_to(form)), None)
            if home is None:
                self.logger.info("%s is outside the repository of %s: it has no repository path (TKT-19).", text, top)
                return None
            path = path.relative_to(home)
        normal = posixpath.normpath(path.as_posix()) if text else ""
        parts = self._outside_worktree(PurePosixPath(normal).parts) if normal not in ("", ".") else ()
        if not parts or parts[0] == "..":
            self.logger.info("%s names no file of the repository of %s: it has no repository path (TKT-19).", text, top)
            return None
        found = "/".join(parts)
        if found != text:
            self.logger.info("%s is %s of the repository (TKT-19).", text, found)
        return found
