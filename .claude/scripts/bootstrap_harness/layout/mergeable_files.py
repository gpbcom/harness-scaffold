from __future__ import annotations

# Standard library imports
import subprocess
import tempfile
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Iterable, List, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from bootstrap_harness.docs.readme_sources import ReadmeSources


class MergeableFiles:
    """The files two open tickets may both change, each in its own worktree, and how their versions merge (TKT-16).

    Attributes:
        LISTS (Tuple[str, ...]): The names of the files each ticket adds its own lines to.
        SECTIONS (Tuple[str, ...]): The configuration files each ticket adds its own top-level sections to.
        LOCKS (Tuple[str, ...]): The lock files, rebuilt from their manifest.
        OURS (bytes): The start of the line that opens a conflict.
        BASE (bytes): The start of the line that opens the base version in a conflict.
        THEIRS (bytes): The line that opens the other version in a conflict.
        END (bytes): The start of the line that closes a conflict.
        logger (Logger): Logger instance.

    Notes:
        - A **list** (``pyproject.toml``, ``mkdocs.yml``, a ``README.md``) merges when, wherever the two versions
          conflict, both only added lines: the lines of both are kept, those of ``develop`` first. A conflict on a
          line one of them changed or removed stays a conflict, for a person.
        - A file of **sections** (``src/hscaffold/conf/app.yaml``, one section per catalogue) merges the same way, but
          keeps each side's added lines whole, never dropping a line the other side also wrote: two sections often
          share lines such as ``enabled: true``. The merge must still read as YAML with each top-level key once, or it
          stays a conflict, for a person.
        - A **generated** file (``uv.lock``, the files of a ``.graphify/`` folder) takes ``develop``'s version, and is
          generated again afterwards.
        - Any other file two tickets share keeps the second one waiting (the file lock).
    """

    LISTS: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "mkdocs.yml", "README.md")
    SECTIONS: ClassVar[Tuple[str, ...]] = ("src/hscaffold/conf/app.yaml",)
    LOCKS: ClassVar[Tuple[str, ...]] = ("uv.lock",)
    OURS: ClassVar[bytes] = b"<<<<<<< "
    BASE: ClassVar[bytes] = b"||||||| "
    THEIRS: ClassVar[bytes] = b"======="
    END: ClassVar[bytes] = b">>>>>>> "

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the mergeable files.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _keep_both(self, merged: bytes, whole: bool = False) -> Optional[bytes]:
        """Resolve the conflicts where both versions only added lines, by keeping the lines of both.

        Args:
            merged (bytes): The merge, its conflicts written with their base version.
            whole (bool): Keep the ticket's added lines as one block, unless it is the same as ``develop``'s, rather
                than leaving out each line ``develop`` also added.

        Returns:
            Optional[bytes]: The resolved content, or ``None`` when a conflict changes or removes a line of the base.
        """
        kept: List[bytes] = []
        ours: List[bytes] = []
        theirs: List[bytes] = []
        target = kept
        for line in merged.splitlines(keepends=True):
            if target is kept and line.startswith(self.OURS):
                ours, theirs = [], []
                target = ours
            elif target is ours and line.startswith(self.BASE):
                target = []
            elif target is not kept and target is not theirs and line.rstrip(b"\r\n") == self.THEIRS:
                if target:
                    self.logger.debug("Both versions changed the same lines: the conflict stays.")
                    return None
                target = theirs
            elif target is theirs and line.startswith(self.END):
                if whole:
                    kept += theirs + ([] if ours == theirs else ours)
                else:
                    kept += theirs + [added for added in ours if added not in theirs]
                target = kept
            else:
                target.append(line)
        return b"".join(kept)

    def _reads_as_sections(self, content: bytes) -> bool:
        """Tell whether a merged file of sections reads as YAML with each top-level key once.

        Args:
            content (bytes): The merged file.

        Returns:
            bool: True when it loads as a mapping and no top-level key is written twice.
        """
        keys = [
            line.split(b":", 1)[0]
            for line in content.splitlines()
            if line[:1].strip() and not line.startswith(b"#") and b":" in line
        ]
        if len(keys) != len(set(keys)):
            self.logger.warning("A merged file of sections writes a top-level key twice: the conflict stays.")
            return False
        try:
            loaded = yaml.safe_load(content)
        except yaml.YAMLError as error:
            self.logger.warning("A merged file of sections does not read as YAML (%s).", type(error).__name__)
            return False
        return loaded is None or isinstance(loaded, dict)

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_generated(self, name: str) -> bool:
        """Tell whether a file is written again from others, so that ``develop``'s version wins a conflict.

        Args:
            name (str): The file or folder, relative to the repository.

        Returns:
            bool: True for a lock file, or a file of a graph folder.
        """
        path = PurePosixPath(name)
        return str(path) in self.LOCKS or ReadmeSources.GRAPH_FOLDER in path.parts

    def is_mergeable(self, name: str) -> bool:
        """Tell whether two tickets in two worktrees may both change a file.

        Args:
            name (str): The file, relative to the repository.

        Returns:
            bool: True for a generated file, a list each ticket adds its lines to, or a file of sections.
        """
        path = PurePosixPath(name)
        return self.is_generated(name) or path.name in self.LISTS or str(path) in self.SECTIONS

    def locking(self, names: Iterable[str]) -> List[str]:
        """Return the files that still keep a ticket waiting.

        Args:
            names (Iterable[str]): The files two tickets share.

        Returns:
            List[str]: Those that are not mergeable, in the given order.
        """
        found = [name for name in names if not self.is_mergeable(name)]
        self.logger.debug("%d shared files are not mergeable.", len(found))
        return found

    def merge(
        self, name: str, base: Optional[bytes], ours: Optional[bytes], theirs: Optional[bytes]
    ) -> Optional[bytes]:
        """Merge the ticket's version of a mergeable file with the version of ``develop``.

        Args:
            name (str): The file, relative to the repository.
            base (Optional[bytes]): The version both started from, ``None`` when neither had it.
            ours (Optional[bytes]): The ticket's version, ``None`` when it deleted the file.
            theirs (Optional[bytes]): The version of ``develop``, ``None`` when it deleted the file.

        Returns:
            Optional[bytes]: The merged content, or ``None`` when a person must merge it.
        """
        if theirs is None or ours is None or not self.is_mergeable(name):
            self.logger.debug("%s is not merged by itself.", name)
            return None
        if self.is_generated(name):
            return theirs
        found = self.three_way(base or b"", ours, theirs)
        if found is None:
            return None
        if str(PurePosixPath(name)) not in self.SECTIONS:
            return self._keep_both(found[1])
        merged = self._keep_both(found[1], whole=True)
        self.logger.debug("%s is merged as a file of sections.", name)
        return merged if merged is not None and self._reads_as_sections(merged) else None

    def three_way(
        self, base: bytes, ours: bytes, theirs: bytes, labels: Tuple[str, str, str] = ("ours", "base", "theirs")
    ) -> Optional[Tuple[int, bytes]]:
        """Return the 3-way merge of two versions, as ``git merge-file -p --diff3`` writes it.

        Args:
            base (bytes): The version both started from.
            ours (bytes): The ticket's version.
            theirs (bytes): The version of ``develop``.
            labels (Tuple[str, str, str]): The names its conflict markers give the ticket's version, the base and
                ``develop``'s version.

        Returns:
            Optional[Tuple[int, bytes]]: The number of conflicts and the merge, each conflict written with the base
            version of its lines, or ``None`` when git cannot merge the file, such as a binary one.
        """
        with tempfile.TemporaryDirectory(prefix="erp-merge-") as folder:
            paths = [Path(folder) / name for name in ("ours", "base", "theirs")]
            for path, content in zip(paths, (ours, base, theirs), strict=True):
                path.write_bytes(content)
            names = [option for label in labels for option in ("-L", label)]
            command = ["git", "merge-file", "-p", "--diff3", *names, *map(str, paths)]
            result = subprocess.run(command, capture_output=True, check=False)
        self.logger.debug("git merge-file exited with %d.", result.returncode)
        return (result.returncode, result.stdout) if 0 <= result.returncode < 128 else None

    def version(self, checkout: Path, tree: str, name: str) -> Optional[bytes]:
        """Return a file's content in a tree.

        Args:
            checkout (Path): A checkout of the repository.
            tree (str): The tree or commit.
            name (str): The file, relative to the repository.

        Returns:
            Optional[bytes]: The content, or ``None`` when the tree does not hold the file.
        """
        command = ["git", "-C", str(checkout), "show", f"{tree}:{name}"]
        result = subprocess.run(command, capture_output=True, check=False)
        self.logger.debug("git show of %s exited with %d.", name, result.returncode)
        return result.stdout if result.returncode == 0 else None
