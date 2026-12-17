from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.module.setup.exception import SEInterviewFileInvalid, SEInterviewVersionMismatch
from hscaffold.module.setup.interview.catalog.file import InterviewFile
from hscaffold.module.setup.interview.catalog.fragment.file import FragmentFile


class CatalogFile(InterviewFile[Catalog]):
    """The question catalogue shipped with the tool, with the fragments of the chosen packs.

    Attributes:
        FUNCTIONAL_FILE (ClassVar[str]): The file of the functional part.
        TECHNICAL_FILE (ClassVar[str]): The file of the technical part.
        folder (Path): The folder of the two parts.
        packs_folder (Path): The folder that holds one folder per pack.
        fragments (FragmentFile): The reader that adds a pack's fragment.
        logger (Logger): The logger of the file.

    Notes:
        - **No value of the files is logged**, only paths and IDs.
    """

    FUNCTIONAL_FILE: ClassVar[str] = "functional.yaml"
    TECHNICAL_FILE: ClassVar[str] = "technical.yaml"

    def __init__(
        self,
        folder: Optional[Path] = None,
        packs_folder: Optional[Path] = None,
        fragments: Optional[FragmentFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the catalogue.

        Args:
            folder (Optional[Path]): The folder of the two parts, the one of this file by default.
            packs_folder (Optional[Path]): The folder of the packs, ``hscaffold/extension/pack`` by default.
            fragments (Optional[FragmentFile]): The reader of fragments, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(Catalog)
        self.logger = logger if logger else getLogger(__name__)
        self.folder = folder if folder else Path(__file__).resolve().parent
        self.packs_folder = packs_folder if packs_folder else Path(__file__).resolve().parents[4] / "extension" / "pack"
        self.fragments = fragments if fragments else FragmentFile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _part(self, path: Path) -> Dict[str, JsonValue]:
        """Read one part of the catalogue.

        Args:
            path (Path): The file of the part.

        Returns:
            Dict[str, JsonValue]: The mapping with a version and a list of topics.

        Raises:
            SEInterviewFileInvalid: If the file is not a mapping of a version and a list of topics.
        """
        data = self._parse(path, self._read(path))
        if isinstance(data, dict) and "version" in data and isinstance(data.get("topics"), list):
            return data
        self.logger.error("The file %s is not a mapping of a version and topics.", path)
        raise SEInterviewFileInvalid(
            f"{path} is not a mapping of a version and a list of topics.",
            "Write the file as a mapping with the keys version and topics.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self, packs: Sequence[str] = ()) -> Catalog:
        """Load the catalogue and add the fragments of the chosen packs.

        Args:
            packs (Sequence[str]): The IDs of the chosen packs, in the order their fragments are added.

        Returns:
            The catalogue, functional topics first.

        Raises:
            SEInterviewFileMissing: If a part does not exist.
            SEInterviewFileUnreadable: If a part cannot be read.
            SEInterviewFileUnparsable: If a part is not valid YAML.
            SEInterviewFileInvalid: If a part has the wrong shape, or the catalogue does not validate.
            SEInterviewVersionMismatch: If the two parts have different versions.
            SEInterviewFragmentRefused: If a pack's fragment is refused.
        """
        functional_path = self.folder / self.FUNCTIONAL_FILE
        technical_path = self.folder / self.TECHNICAL_FILE
        functional = self._part(functional_path)
        technical = self._part(technical_path)
        if functional["version"] != technical["version"]:
            self.logger.error("The files %s and %s have different versions.", functional_path, technical_path)
            raise SEInterviewVersionMismatch(
                f"The files {functional_path} and {technical_path} have different versions.",
                "Give both parts of the catalogue the same version.",
            )
        topics: List[JsonValue] = []
        for part in (functional, technical):
            items = part["topics"]
            if isinstance(items, list):
                topics.extend(items)
        catalog = self._validate(self.folder, {"version": functional["version"], "topics": topics})
        for pack in packs:
            catalog = self.fragments.add(catalog, pack, self.packs_folder / pack)
        self.logger.info("Loaded the catalogue of %s with %d packs.", self.folder, len(packs))
        return catalog
