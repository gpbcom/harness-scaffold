"""The sample projects every contender of the head-to-head is taken through (REQ-T11-06)."""

from __future__ import annotations

# Standard library imports
import os
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, Optional, Tuple


class SampleProject:
    """One sample project of the head-to-head, stored as text and copied into a Git repository of its own.

    Attributes:
        FOLDER (ClassVar[Path]): The folder that holds the stored samples.
        SUFFIX (ClassVar[str]): The suffix every stored file of a project ends with, dropped on copy.
        BRIEF (ClassVar[str]): The name of the brief at the root of a copy.
        NAMES (ClassVar[Tuple[str, ...]]): The samples: a new product and an existing one.
        name (str): The sample, one of ``NAMES``.
        folder (Path): The folder the stored samples are read from.

    Notes:
        - A stored name holds no underscore, so a Python file is stored with ``-`` and ``.txt``.
    """

    FOLDER: ClassVar[Path] = Path(__file__).resolve().parent
    SUFFIX: ClassVar[str] = ".txt"
    BRIEF: ClassVar[str] = "BRIEF.md"
    NAMES: ClassVar[Tuple[str, ...]] = ("new", "existing")

    def __init__(self, name: str, folder: Optional[Path] = None) -> None:
        """Choose one sample.

        Args:
            name (str): The sample, one of ``NAMES``.
            folder (Optional[Path]): The folder of the stored samples, ``FOLDER`` when not given.

        Raises:
            ValueError: If the name is not in ``NAMES``.
        """
        if name not in self.NAMES:
            raise ValueError(f"Invalid sample: {name!r}. Must be one of {self.NAMES}.")
        self.name = name
        self.folder = folder if folder else self.FOLDER

    ############################
    # Internal Helpers Methods #
    ############################

    def _write_project(self, target: Path) -> None:
        """Write every stored file of the project under the target, under its copied name.

        Args:
            target (Path): The root of the copy.
        """
        project = self.folder / self.name / "project"
        for stored in sorted(project.rglob(f"*{self.SUFFIX}")):
            copied = target / stored.parent.relative_to(project) / self.stored_name(stored.name)
            copied.parent.mkdir(parents=True, exist_ok=True)
            copied.write_bytes(stored.read_bytes())

    def _commit(self, target: Path) -> None:
        """Make the target a Git repository of one commit, under a local identity.

        Args:
            target (Path): The root of the copy.

        Notes:
            - **Every ``GIT_*`` variable is left out**, so that a caller running inside a Git hook never has its own
              repository written to.
            - Signing, hooks and ignore files of the machine do not apply to the commit.
        """
        environment: Dict[str, str] = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        for arguments in (
            ("init", "-b", "main"),
            ("config", "user.name", "Head to head"),
            ("config", "user.email", "head-to-head@example.com"),
            ("config", "commit.gpgsign", "false"),
            ("add", "--all", "--force"),
            ("commit", "--no-verify", "-m", f"Sample {self.name}"),
        ):
            subprocess.run(["git", *arguments], cwd=target, env=environment, check=True, capture_output=True)

    ############################
    # Publicly Exposed Methods #
    ############################

    def brief(self) -> str:
        """Read the brief given to each contender.

        Returns:
            str: The text of the sample's ``brief.md``.
        """
        return (self.folder / self.name / "brief.md").read_text(encoding="utf-8")

    def seeded(self) -> Path:
        """Locate the list of the ambiguities seeded in the sample.

        Returns:
            Path: The sample's ``seeded.yaml``.
        """
        return self.folder / self.name / "seeded.yaml"

    def acceptance(self) -> Path:
        """Locate the acceptance tests of the brief.

        Returns:
            Path: The sample's ``acceptance/`` folder.
        """
        return self.folder / self.name / "acceptance"

    def stored_name(self, name: str) -> str:
        """Give the name a stored file takes once copied.

        Args:
            name (str): The stored file's name.

        Returns:
            str: The name without its ``.txt``, a Python file's ``-`` turned into ``_``.
        """
        copied = name.removesuffix(self.SUFFIX)
        return copied.replace("-", "_") if copied.endswith(".py") else copied

    def copy(self, target: Path) -> Path:
        """Copy the sample into an empty folder, as a Git repository of one commit.

        Args:
            target (Path): The folder to fill, absent or empty.

        Returns:
            Path: The target.

        Raises:
            ValueError: If the target exists and is not empty.
        """
        if target.exists() and any(target.iterdir()):
            raise ValueError(f"Invalid target: {str(target)!r}. Must be empty or absent.")
        target.mkdir(parents=True, exist_ok=True)
        self._write_project(target)
        (target / self.BRIEF).write_text(self.brief(), encoding="utf-8")
        self._commit(target)
        return target
