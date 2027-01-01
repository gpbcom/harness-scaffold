from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceLayoutError, SEPackSourceReadError
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.hook.hook import PackHooks
from hscaffold.model.extension.registry.source.server.server import PackServers


class PackLayout:
    """The files a pack of skills, hooks or MCP servers may hold: data only, never code (REQ-T01-12).

    Attributes:
        COMMON (ClassVar[Tuple[str, ...]]): The files every such pack may hold at its root.
        SKILL_FOLDER (ClassVar[str]): The folder of a skill pack that holds one folder per skill.
        SKILL_FILE (ClassVar[str]): The file every skill folder must hold.
        MARKDOWN_SUFFIX (ClassVar[str]): The suffix of the only files a skill folder may hold.
        SCRIPT_MARK (ClassVar[bytes]): The first bytes of a script.
        logger (Logger): The logger of the class.

    Notes:
        - A pack of another kind passes unchecked.
        - It reads the bytes of a file and runs none of them.
        - **No content of a file is ever logged**, only paths and type names.
    """

    COMMON: ClassVar[Tuple[str, ...]] = ("hscaffold-pack.yaml", "README.md", "LICENSE", "LICENCE")
    SKILL_FOLDER: ClassVar[str] = "skills"
    SKILL_FILE: ClassVar[str] = "SKILL.md"
    MARKDOWN_SUFFIX: ClassVar[str] = ".md"
    SCRIPT_MARK: ClassVar[bytes] = b"#!"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refusal(self, name: str, reason: str) -> SEPackSourceLayoutError:
        """Build the refusal of one file, which the caller logs before it raises it.

        Args:
            name (str): The pack file.
            reason (str): What is wrong with it, as the end of a sentence.

        Returns:
            SEPackSourceLayoutError: The error to raise.
        """
        return SEPackSourceLayoutError(
            f"The pack file {name} {reason}.",
            "Keep only the data files of the layout of the pack's kind, then tag a new version.",
        )

    def _check_content(self, folder: Path, name: str) -> None:
        """Check that a pack file is text and no script.

        Args:
            folder (Path): The folder of the pack.
            name (str): The pack file.

        Raises:
            SEPackSourceLayoutError: When the file is a binary or a script.
            SEPackSourceReadError: When the file cannot be read.
        """
        try:
            content = (folder / name).read_bytes()
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", folder / name, type(error).__name__)
            raise SEPackSourceReadError(
                f"Cannot read the pack file {name} in {folder}.",
                "Check that you may read every file of the pack.",
            ) from error
        try:
            content.decode("utf-8")
        except UnicodeDecodeError as error:
            self.logger.error("The pack file %s is not UTF-8 text.", name)
            raise self._refusal(name, "is a binary, as it is not UTF-8 text") from error
        if b"\x00" in content:
            self.logger.error("The pack file %s holds a NUL byte.", name)
            raise self._refusal(name, "is a binary, as it holds a NUL byte")
        if content.startswith(self.SCRIPT_MARK):
            self.logger.error("The pack file %s is a script.", name)
            raise self._refusal(name, "is a script")
        self.logger.debug("The pack file %s is data.", name)

    def _check_skill_folders(self, names: Sequence[str]) -> None:
        """Check that every skill folder holds its skill file.

        Args:
            names (Sequence[str]): The pack files, each inside the layout of a skill pack.

        Raises:
            SEPackSourceLayoutError: When a skill folder has no ``SKILL_FILE``.
        """
        folders = {"/".join(name.split("/")[:2]) for name in names if name.startswith(f"{self.SKILL_FOLDER}/")}
        for folder in sorted(folders):
            if f"{folder}/{self.SKILL_FILE}" not in names:
                self.logger.error("The skill folder %s has no skill file.", folder)
                raise self._refusal(f"{folder}/{self.SKILL_FILE}", "is missing from its skill folder")
        self.logger.debug("Each of the %d skill folders holds its skill file.", len(folders))

    ############################
    # Publicly Exposed Methods #
    ############################

    def allowed(self, kind: PackKind, name: str) -> bool:
        """Tell whether the layout of a kind holds a file name.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): A pack file as ``PackStore.files`` lists it, relative, with ``/``.

        Returns:
            bool: ``True`` when the layout holds it, or the kind has no layout.
        """
        match kind:
            case PackKind.SKILL:
                parts = name.split("/")
                inside = len(parts) > 2 and parts[0] == self.SKILL_FOLDER and parts[-1].endswith(self.MARKDOWN_SUFFIX)
            case PackKind.HOOK:
                inside = name == PackHooks.FILE_NAME
            case PackKind.MCP_SERVER:
                inside = name == PackServers.FILE_NAME
            case _:
                self.logger.debug("A pack of kind %s has no layout.", kind.value)
                return True
        return inside or name in self.COMMON

    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None:
        """Check that a pack of skills, hooks or MCP servers holds only the data files of its layout.

        Args:
            kind (PackKind): The kind of the pack.
            folder (Path): The folder of the pack.
            names (Sequence[str]): The files of the pack, as ``PackStore.files`` lists them.

        Raises:
            SEPackSourceLayoutError: At the first file in sorted order that is outside the layout, a binary or a script,
                or when a skill folder has no skill file.
            SEPackSourceReadError: When a file cannot be read.
        """
        if kind not in (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL):
            self.logger.debug("A pack of kind %s is not checked.", kind.value)
            return
        for name in sorted(names):
            if not self.allowed(kind, name):
                self.logger.error("The pack file %s is outside the layout.", name)
                raise self._refusal(name, f"is outside the layout of a {kind.value} pack")
            self._check_content(folder, name)
        if kind == PackKind.SKILL:
            self._check_skill_folders(names)
        self.logger.info("The pack at %s follows the layout of its kind.", folder)
