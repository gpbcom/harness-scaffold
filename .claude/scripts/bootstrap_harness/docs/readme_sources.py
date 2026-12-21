from __future__ import annotations

# Standard library imports
import hashlib
import json
import os
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple


class ReadmeSources:
    """The README folders of the repository and the code files their graphs are drawn from (TKT-29).

    Attributes:
        ROOT (Path): The root of the repository that holds this package.
        GRAPHIFY (str): The pinned graphify that draws the graphs.
        GRAPH_FOLDER (str): The folder of a README that holds its graph.
        GRAPH_SVG (str): The graph, relative to its folder.
        GRAPH_PATHSPEC (str): The git pathspec that leaves every file of a graph folder out, wherever it is.
        EXCLUDED_ROOTS (Tuple[str, ...]): The folders whose READMEs follow no shape.
        CODE_SUFFIXES (Tuple[str, ...]): The extensions graphify reads as code (``graphify.detect.CODE_EXTENSIONS``)
            that SimpleERP holds.
        EXCLUDED_PARTS (Set[str]): The folders that are not a folder's code: tests, generated and installed files.
        EXCLUDED_NAMES (Set[str]): The lock files and the generated map ``importers.yaml``, which are not code either.
        MANIFEST_NAME (str): The npm manifest, whose dependency versions graphify draws.
        VERSION_BLOCKS (Tuple[str, ...]): The blocks of a manifest whose values graphify reads as version ranges.
        VERSION_MASK (str): The range every dependency of a manifest is given before it is drawn or digested.
        root (Path): The repository tree read.
        logger (Logger): Logger instance.

    Notes:
        - Files come from ``git ls-files`` with the untracked ones, so a new file counts before it is committed.
        - **A path git lists that is no longer on disk is left out**: a ticket's work is uncommitted (TKT-5), so the
          index still holds the README it deleted or moved, and the check would report it missing.
        - **A dependency bump never makes a graph stale** (TKT-29): graphify labels each dependency of a
          ``package.json`` with its range (``vue@3.5.46``), so a Dependabot pull request, which changes only ranges
          and locks and cannot redraw a graph, failed CI. ``content`` gives graphify, and the digest, every range as
          ``VERSION_MASK``: adding or removing a dependency still changes the graph, a new range does not.
        - The class is silent, because it runs for every file of the repository.
    """

    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    GRAPHIFY: ClassVar[str] = "graphifyy==0.9.122"
    GRAPH_FOLDER: ClassVar[str] = ".graphify"
    GRAPH_SVG: ClassVar[str] = f"{GRAPH_FOLDER}/graph.svg"
    GRAPH_PATHSPEC: ClassVar[str] = f":(exclude,glob)**/{GRAPH_FOLDER}/**"
    EXCLUDED_ROOTS: ClassVar[Tuple[str, ...]] = ("docs/", ".claude/", ".github/")
    CODE_SUFFIXES: ClassVar[Tuple[str, ...]] = (
        ".py",
        ".ts",
        ".tsx",
        ".js",
        ".mjs",
        ".cjs",
        ".vue",
        ".css",
        ".sh",
        ".sql",
        ".json",
        ".yaml",
        ".yml",
        ".tf",
        ".tfvars",
        ".hcl",
    )
    EXCLUDED_PARTS: ClassVar[Set[str]] = {
        "tests",
        "e2e",
        "node_modules",
        "dist",
        GRAPH_FOLDER,
        "__snapshots__",
        "test-results",
    }
    EXCLUDED_NAMES: ClassVar[Set[str]] = {
        "pnpm-lock.yaml",
        "package-lock.json",
        "uv.lock",
        ".terraform.lock.hcl",
        "importers.yaml",
    }
    MANIFEST_NAME: ClassVar[str] = "package.json"
    VERSION_BLOCKS: ClassVar[Tuple[str, ...]] = (
        "dependencies",
        "devDependencies",
        "optionalDependencies",
        "peerDependencies",
    )
    VERSION_MASK: ClassVar[str] = "*"

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Optional[Path]): The repository tree to read. Defaults to the one that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root if root else self.ROOT

    ############################
    # Publicly Exposed Methods #
    ############################

    def tracked(self) -> List[str]:
        """Return every file of the tree that git tracks or would track, sorted.

        Returns:
            List[str]: The paths relative to the root, the ones deleted from disk and not yet from the index left out.
        """
        command = ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
        out = subprocess.run(command, cwd=self.root, capture_output=True, text=True, check=True).stdout
        names = sorted(name for name in out.split("\0") if name and os.path.lexists(self.root / name))
        self.logger.debug("Listed %d files of the tree.", len(names))
        return names

    def readme_folders(self) -> List[str]:
        """Return every folder whose README must follow the shape, relative to the root.

        Returns:
            List[str]: The folders, but the root, ``docs/``, ``.claude/``, ``.github/``, test folders and symlinks.
        """
        folders: List[str] = []
        for name in self.tracked():
            if not name.endswith("/README.md") or name.startswith(self.EXCLUDED_ROOTS):
                continue
            if self.EXCLUDED_PARTS & set(name.split("/")[:-1]) or (self.root / name).is_symlink():
                continue
            folders.append(name.rsplit("/", 1)[0])
        self.logger.debug("Found %d folders with a README to check.", len(folders))
        return folders

    def sources(self, folder: str, names: Optional[List[str]] = None) -> List[str]:
        """Return the code files of a folder that graphify reads, its tests and generated files left out.

        Args:
            folder (str): The folder, relative to the root.
            names (Optional[List[str]]): The files of the tree, to spare a second ``git ls-files``.

        Returns:
            List[str]: The paths relative to the root.
        """
        found: List[str] = []
        for name in names if names is not None else self.tracked():
            if not name.startswith(f"{folder}/"):
                continue
            parts = name[len(folder) + 1 :].split("/")
            if self.EXCLUDED_PARTS & set(parts[:-1]) or parts[-1] in self.EXCLUDED_NAMES:
                continue
            if name.endswith(self.CODE_SUFFIXES) and (self.root / name).is_file():
                found.append(name)
        self.logger.debug("Found %d sources in %s.", len(found), folder)
        return found

    def content(self, name: str) -> bytes:
        """Return a source file as graphify is given it: a ``package.json`` with its dependency ranges masked.

        Args:
            name (str): The file, relative to the root.

        Returns:
            bytes: The file itself, or, for a manifest that parses, the manifest with every range of its dependency
                blocks replaced by ``VERSION_MASK``.
        """
        data = (self.root / name).read_bytes()
        if name.rsplit("/", 1)[-1] != self.MANIFEST_NAME:
            return data
        try:
            manifest = json.loads(data)
        except ValueError:
            self.logger.warning("%s is not valid JSON, so it is read as it is.", name)
            return data
        if not isinstance(manifest, dict):
            self.logger.warning("%s is not a JSON object, so it is read as it is.", name)
            return data
        for block in self.VERSION_BLOCKS:
            dependencies = manifest.get(block)
            if isinstance(dependencies, dict):
                manifest[block] = {dependency: self.VERSION_MASK for dependency in dependencies}
        self.logger.debug("Masked the dependency ranges of %s.", name)
        return f"{json.dumps(manifest, indent=2, ensure_ascii=False)}\n".encode()

    def digest(self, folder: str, files: List[str]) -> str:
        """Return the digest of the sources a graph is drawn from, with the graphify version that draws it.

        Args:
            folder (str): The folder, relative to the root.
            files (List[str]): Its code files.

        Returns:
            str: The SHA-256 of the graphify pin, then each file's path inside the folder and the digest of its
                ``content``.
        """
        hasher = hashlib.sha256(f"{self.GRAPHIFY}\n".encode())
        for name in files:
            hasher.update(f"{name[len(folder) + 1 :]}\0".encode())
            hasher.update(hashlib.sha256(self.content(name)).digest())
        self.logger.debug("Hashed %d sources of %s.", len(files), folder)
        return hasher.hexdigest()
