from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# Third-party imports
import yaml
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.persona.inventory.inventory import PersonaInventory
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid, SEQaContractUnreadable
from hscaffold.module.qa.persona.exception import SEPersonaStoreUnreadable, SEPersonaStoreUnwritable


class PersonaStore:
    """The persona records ``<id>.yaml`` and ``index.yaml`` of the personas folder, read and written.

    Attributes:
        INDEX_FILE (ClassVar[str]): The name of the inventory file.
        SUFFIX (ClassVar[str]): The suffix of a record.
        folder (Path): The personas folder.
        contract (FleetContract): The reader of a record.
        logger (Logger): The logger of the store.

    Notes:
        - **No value of a record is logged or quoted**, only file names and counts.
        - Files are written as bytes, so that they are identical on every system.
    """

    INDEX_FILE: ClassVar[str] = "index.yaml"
    SUFFIX: ClassVar[str] = ".yaml"

    def __init__(self, folder: Path, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None:
        """Create the store of one personas folder.

        Args:
            folder (Path): The personas folder.
            contract (Optional[FleetContract]): The reader of a record, the persona contract by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.contract = contract if contract else FleetContract(ContractName.PERSONA)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, path: Path, reason: str) -> SEPersonaStoreUnreadable:
        """Build the error of a file that cannot be used.

        Args:
            path (Path): The file.
            reason (str): The reason, a sentence.

        Returns:
            SEPersonaStoreUnreadable: The error to raise.
        """
        self.logger.debug("Built the unreadable error of %s.", path.name)
        return SEPersonaStoreUnreadable(
            f"Cannot use the persona file {path}: {reason}",
            "Fix the file or delete it, then run the command again.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def dump(self, model: QaModel) -> str:
        """Give the YAML text of a model.

        Args:
            model (QaModel): The model.

        Returns:
            str: The text, with kebab-case keys in field order and Unix line ends.
        """
        data = model.model_dump(mode="json", by_alias=True, exclude_none=True)
        text = yaml.safe_dump(data, sort_keys=False, allow_unicode=True, default_flow_style=False)
        self.logger.debug("Dumped a model of %d keys.", len(data))
        return text

    def records(self) -> List[QaPersona]:
        """Read every persona record of the folder.

        Returns:
            List[QaPersona]: The personas, sorted by id, empty when the folder does not exist.

        Raises:
            SEPersonaStoreUnreadable: If a record cannot be read, parsed or validated.
        """
        if not self.folder.is_dir():
            self.logger.debug("The folder %s does not exist.", self.folder.name)
            return []
        found: List[QaPersona] = []
        for path in sorted(self.folder.glob(f"*{self.SUFFIX}")):
            if path.name == self.INDEX_FILE:
                continue
            try:
                model = self.contract.read(path)
            except (SEQaContractUnreadable, SEQaContractInvalid) as error:
                self.logger.error("The record %s cannot be used: %s.", path.name, type(error).__name__)
                raise self._unreadable(path, "it is unreadable or refused by the persona contract.") from error
            if not isinstance(model, QaPersona):
                self.logger.error("The record %s is not a persona.", path.name)
                raise self._unreadable(path, "it is not a persona.")
            found.append(model)
        found.sort(key=lambda persona: persona.id)
        self.logger.info("Read %d persona records.", len(found))
        return found

    def inventory(self) -> Optional[PersonaInventory]:
        """Read the inventory of the folder.

        Returns:
            Optional[PersonaInventory]: The inventory, ``None`` when ``index.yaml`` does not exist.

        Raises:
            SEPersonaStoreUnreadable: If the index cannot be read, parsed or validated.
        """
        path = self.folder / self.INDEX_FILE
        if not path.is_file():
            self.logger.debug("There is no %s.", self.INDEX_FILE)
            return None
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The file %s cannot be read: %s.", path.name, type(error).__name__)
            raise self._unreadable(path, f"it cannot be read ({type(error).__name__}).") from error
        except yaml.YAMLError as error:
            self.logger.error("The file %s is not valid YAML.", path.name)
            raise self._unreadable(path, "it is not valid YAML.") from error
        try:
            inventory = PersonaInventory.model_validate(data)
        except (ValidationError, SEInvalidModelException) as error:
            self.logger.error("The file %s is refused: %s.", path.name, type(error).__name__)
            raise self._unreadable(path, "the inventory model refuses it.") from error
        self.logger.info("Read %s with %d personas.", path.name, len(inventory.personas))
        return inventory

    def write(self, personas: Sequence[QaPersona], inventory: PersonaInventory) -> List[Path]:
        """Write the records and the index, skipping each file that already holds the same bytes.

        Args:
            personas (Sequence[QaPersona]): The personas.
            inventory (PersonaInventory): The inventory.

        Returns:
            List[Path]: The paths actually written, sorted.

        Raises:
            SEPersonaStoreUnwritable: If a file or the folder cannot be written.
        """
        items: List[Tuple[Path, QaModel]] = [
            (self.folder / f"{persona.id}{self.SUFFIX}", persona) for persona in personas
        ]
        items.append((self.folder / self.INDEX_FILE, inventory))
        written: List[Path] = []
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            for path, model in items:
                content = self.dump(model).encode("utf-8")
                if path.is_file() and path.read_bytes() == content:
                    self.logger.debug("The file %s is unchanged.", path.name)
                    continue
                path.write_bytes(content)
                written.append(path)
        except OSError as error:
            self.logger.error("The persona files cannot be written: %s.", type(error).__name__)
            raise SEPersonaStoreUnwritable(
                f"Cannot write the persona files in {self.folder} ({type(error).__name__}).",
                "Check that the folder is writable, then run the command again.",
            ) from error
        self.logger.info("Wrote %d persona files.", len(written))
        return sorted(written)
