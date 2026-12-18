from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
import yaml
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.setup.interview.finding.finding import ScanFinding
from hscaffold.model.module.setup.interview.marker.marker import ScanMarker
from hscaffold.module.setup.interview.exception import SEInterviewMarkersUnreadable


class ProposalScan:
    """Propose answers from the files an existing project holds, and change none of them.

    Attributes:
        MARKERS_SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the shipped markers.
        IGNORED (ClassVar[Tuple[str, ...]]): The entries that do not make a folder a project.
        folder (Path): The project folder to scan.
        markers_path (Optional[Path]): The markers file to read, or ``None`` for ``app.yaml``.
        config (AppConfigFile): The configuration file of the engine.
        logger (Logger): The logger of the scan.

    Notes:
        - The scan only checks that the files of the markers exist, and never opens them.
    """

    MARKERS_SECTION: ClassVar[str] = "proposal-markers"
    IGNORED: ClassVar[Tuple[str, ...]] = (".git", "harness.yaml")

    def __init__(self, folder: Path, markers_path: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the scan.

        Args:
            folder (Path): The project folder to scan.
            markers_path (Optional[Path]): The markers catalogue, or ``None`` for the one of ``app.yaml``.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.folder = folder
        self.markers_path = markers_path
        self.config = AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def markers(self) -> List[ScanMarker]:
        """Read the markers catalogue.

        Returns:
            List[ScanMarker]: The markers, in the order of the file.

        Raises:
            SEInterviewMarkersUnreadable: If the file cannot be read, is no YAML, has no ``markers`` list or holds an
                invalid marker.
        """
        where = self.markers_path if self.markers_path else self.config.path
        self.logger.debug("Reading the markers of %s.", where)
        try:
            if self.markers_path is None:
                data = self.config.section(self.MARKERS_SECTION)
            else:
                with self.markers_path.open("r", encoding="utf-8") as handle:
                    data = yaml.safe_load(handle)
            entries = data.get("markers") if isinstance(data, dict) else None
            found = [ScanMarker.model_validate(entry) for entry in entries] if isinstance(entries, list) else None
        except (
            OSError,
            UnicodeDecodeError,
            yaml.YAMLError,
            ValidationError,
            SEAppConfigUnreadable,
            SEAppConfigSectionMissing,
        ) as error:
            self.logger.error("Cannot read the markers of %s: %s.", where, type(error).__name__)
            raise SEInterviewMarkersUnreadable(
                f"Cannot read the markers of {where}.",
                "Check that it is a YAML file with a markers list of file, harness-key and value.",
            ) from error
        if found is None:
            self.logger.error("The markers of %s hold no markers list.", where)
            raise SEInterviewMarkersUnreadable(
                f"The markers of {where} hold no markers list.",
                "Add a markers list of file, harness-key and value.",
            )
        self.logger.debug("Read %d markers.", len(found))
        return found

    def holds_project(self) -> bool:
        """Tell whether the folder holds anything but the ignored entries.

        Returns:
            bool: ``True`` when the folder holds an entry that is not ignored.
        """
        if not self.folder.is_dir():
            self.logger.debug("%s is no folder.", self.folder)
            return False
        held = any(entry.name not in self.IGNORED for entry in self.folder.iterdir())
        self.logger.debug("The folder %s holds a project: %s.", self.folder, held)
        return held

    def findings(self) -> List[ScanFinding]:
        """Propose a value for each marker whose file exists in the folder.

        Returns:
            List[ScanFinding]: The findings, sorted by key then value.

        Raises:
            SEInterviewMarkersUnreadable: If the markers catalogue is unreadable.
        """
        found: List[ScanFinding] = []
        for marker in self.markers():
            if (self.folder / marker.file).is_file():
                self.logger.debug("Marker %s found for %s.", marker.file, marker.harness_key)
                found.append(ScanFinding(harness_key=marker.harness_key, value=marker.value, source=marker.file))
            else:
                self.logger.debug("Marker %s is absent.", marker.file)
        found.sort(key=lambda finding: (finding.harness_key, finding.value))
        self.logger.info("Found %d proposals in %s.", len(found), self.folder)
        return found
