from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.scenario.exception import SEScenarioPersonaMissing


class ScenarioPersonas:
    """The personas the compiler offers its agents.

    Attributes:
        INDEX (ClassVar[str]): The name of the index file, which is no persona.
        SUFFIX (ClassVar[str]): The suffix of a persona file.
        folder (Path): The folder of the persona files.
        contract (FleetContract): The persona contract.
        logger (Logger): The logger of the reader.

    Notes:
        - **No persona's content is logged**, only counts and the folder.
    """

    INDEX: ClassVar[str] = "index.yaml"
    SUFFIX: ClassVar[str] = ".yaml"

    def __init__(self, folder: Path, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of a personas folder.

        Args:
            folder (Path): The folder of the persona files.
            contract (Optional[FleetContract]): The persona contract, the standard one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.contract = contract if contract else FleetContract(ContractName.PERSONA)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def for_item(self, personas: Sequence[QaPersona], spec_id: str) -> List[QaPersona]:
        """Pick the personas that cite an item.

        Args:
            personas (Sequence[QaPersona]): The personas.
            spec_id (str): The ID of the item.

        Returns:
            List[QaPersona]: The personas whose ``spec_refs`` hold the ID, every persona when none does, sorted by ID.
        """
        chosen = [persona for persona in personas if spec_id in persona.spec_refs]
        if not chosen:
            chosen = list(personas)
            self.logger.debug("No persona cites the item, offering all %d.", len(chosen))
        return sorted(chosen, key=lambda persona: persona.id)

    def read(self, known_ids: Optional[Sequence[str]] = None) -> List[QaPersona]:
        """Read every persona file of the folder.

        Args:
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            List[QaPersona]: The personas sorted by ID.

        Raises:
            SEScenarioPersonaMissing: If the folder is missing or holds no persona file.
            SEQaContractUnreadable: If a file cannot be read.
            SEQaContractInvalid: If a persona is refused.
        """
        paths: List[Path] = []
        if self.folder.is_dir():
            paths = sorted(
                path
                for path in self.folder.iterdir()
                if path.is_file() and path.suffix == self.SUFFIX and path.name != self.INDEX
            )
        if not paths:
            self.logger.error("The personas folder %s is missing or holds no persona file.", self.folder)
            raise SEScenarioPersonaMissing(
                f"The personas folder {self.folder} is missing or holds no persona file.",
                "Write the persona files of the fleet.",
            )
        personas: List[QaPersona] = []
        for path in paths:
            persona = self.contract.read(path, known_ids)
            if isinstance(persona, QaPersona):
                personas.append(persona)
        self.logger.info("Read %d personas.", len(personas))
        return sorted(personas, key=lambda each: each.id)
