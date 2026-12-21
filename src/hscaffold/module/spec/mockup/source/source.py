from __future__ import annotations

# Standard library imports
import hashlib
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.spec.mockup.state.state import ScreenState


class MockupSources:
    """The sources of one mock-up and their fingerprint.

    Attributes:
        PERSONA_PATTERN (ClassVar[str]): The pattern of the file name of a persona page.
        DIGEST_NAME (ClassVar[str]): The prefix of a fingerprint, the name of its algorithm.
        root (Path): The project root the sources are relative to.
        logger (Logger): The logger of the class.
    """

    PERSONA_PATTERN: ClassVar[str] = r"^u\d+-"
    DIGEST_NAME: ClassVar[str] = "sha256"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the sources of the mock-ups of one project.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self, path: Path) -> str:
        """Return the posix path of a source relative to the root.

        Args:
            path (Path): The source.

        Returns:
            str: The relative posix path, or the posix path itself when outside the root.
        """
        try:
            return path.relative_to(self.root).as_posix()
        except ValueError:
            return path.as_posix()

    def _is_persona_page(self, link: str) -> bool:
        """Tell whether a link is a persona page.

        Args:
            link (str): The relative path of the page.

        Returns:
            bool: True when its file name starts with ``u`` and digits then a dash.
        """
        return re.match(self.PERSONA_PATTERN, Path(link).name) is not None

    ############################
    # Publicly Exposed Methods #
    ############################

    def paths(self, state: ScreenState, persona: Optional[str], tokens: Optional[str]) -> List[Path]:
        """List the sources of one mock-up.

        Args:
            state (ScreenState): The screen state.
            persona (Optional[str]): The persona of the mock-up, all the personas of the links when None.
            tokens (Optional[str]): The design tokens file, relative to the root.

        Returns:
            List[Path]: The absolute paths, sorted, with no duplicates.
        """
        found = {self.root / state.page}
        prefix = persona.lower() + "-" if persona else None
        for link in state.links:
            if not self._is_persona_page(link) or prefix is None or Path(link).name.startswith(prefix):
                found.add(self.root / link)
        if tokens:
            found.add(self.root / tokens)
        self.logger.debug("The mock-up of %s has %d sources.", state.screen, len(found))
        return sorted(found)

    def fingerprint(self, paths: Sequence[Path]) -> str:
        """Compute the fingerprint of some sources.

        Args:
            paths (Sequence[Path]): The sources, in any order.

        Returns:
            str: ``sha256:`` and the hexadecimal digest, the same on every platform.

        Notes:
            - Each source gives its relative posix path, a NUL byte, its bytes with line ends turned into line feeds and
              a NUL byte. A missing file gives no bytes.
        """
        digest = hashlib.sha256()
        for relative, path in sorted((self._relative(path), path) for path in paths):
            content = path.read_bytes() if path.is_file() else b""
            content = content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
            digest.update(relative.encode("utf-8") + b"\0" + content + b"\0")
        self.logger.debug("Fingerprinted %d sources.", len(paths))
        return f"{self.DIGEST_NAME}:{digest.hexdigest()}"
