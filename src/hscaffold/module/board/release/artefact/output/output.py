from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.module.board.release.artefact.exception import SEArtefactFileMissingError


class ArtefactOutputs:
    """The outputs of a binary artefact, each named with the version (REQ-T02-07).

    Attributes:
        logger (Logger): The logger of the outputs.

    Notes:
        - **Nothing is run here**: the command of the binary is a build step the release flow runs before.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the outputs collector.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def versioned_name(self, name: str, version: str) -> str:
        """Give a file name the version of the release.

        Args:
            name (str): The name of the file.
            version (str): The version of the release.

        Returns:
            str: The name unchanged when it holds the version, else the name with ``-<version>`` before its first
                suffix, or at its end without one. A leading dot starts no suffix.
        """
        if version in name:
            self.logger.debug("The name %s already holds the version %s.", name, version)
            return name
        dot = name.find(".", 1)
        position = dot if dot > 0 else len(name)
        versioned = f"{name[:position]}-{version}{name[position:]}"
        self.logger.debug("The name %s becomes %s.", name, versioned)
        return versioned

    def collect(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]:
        """Copy the outputs of a binary artefact under their versioned names.

        Args:
            root (Path): The root of the project.
            artefact (ReleaseArtefactConfig): The binary artefact.
            version (str): The version of the release.
            out_dir (Path): The folder the copies are written in, created when absent.

        Returns:
            List[Path]: The copies, in the order of the outputs.

        Raises:
            SEArtefactFileMissingError: If an output is not a file.
        """
        out_dir.mkdir(parents=True, exist_ok=True)
        copies: List[Path] = []
        for output in artefact.outputs:
            source = root / artefact.folder / output
            if not source.is_file():
                self.logger.error("The output %s of the artefact %s is not a file.", output, artefact.name)
                raise SEArtefactFileMissingError(
                    f"The output {output} of the artefact {artefact.name} is not a file.",
                    "Check that the command of the artefact makes it, or correct release.artefacts.outputs.",
                )
            target = out_dir / self.versioned_name(Path(output).name, version)
            shutil.copyfile(source, target)
            self.logger.info("Wrote %s.", target)
            copies.append(target)
        return copies
