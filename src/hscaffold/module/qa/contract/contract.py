from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Type

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.release.event.event import ReleaseEvent
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.model.module.qa.release.verdict.verdict import ReleaseVerdict
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.exception import SEQaContractInvalid, SEQaContractUnreadable


class FleetContract:
    """One contract of the QA fleet: its schema, its example, its model, and the reading of a file into the model.

    Attributes:
        SCHEMA_FOLDER (ClassVar[str]): The folder of the schemas, below the folder of the contracts.
        EXAMPLE_FOLDER (ClassVar[str]): The folder of the examples, below the folder of the contracts.
        SUFFIX (ClassVar[str]): The suffix of a schema, of an example, and of a file read as JSON.
        MODELS (ClassVar[Dict[ContractName, Type[QaModel]]]): The model of each contract.
        name (ContractName): The contract.
        folder (Path): The folder that holds the schema and the example folders.
        logger (Logger): The logger of the contract.

    Notes:
        - **No value of the data is logged or quoted**, only the source, the field names and counts.
    """

    SCHEMA_FOLDER: ClassVar[str] = "schema"
    EXAMPLE_FOLDER: ClassVar[str] = "example"
    SUFFIX: ClassVar[str] = ".json"
    MODELS: ClassVar[Dict[ContractName, Type[QaModel]]] = {
        ContractName.PERSONA: QaPersona,
        ContractName.SCENARIO: QaScenario,
        ContractName.VERDICT: RunVerdict,
        ContractName.BUG_REPORT: BugReport,
        ContractName.RELEASE_MANIFEST: ReleaseManifest,
        ContractName.RELEASE_EVENT: ReleaseEvent,
        ContractName.RELEASE_VERDICT: ReleaseVerdict,
    }

    def __init__(self, name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of one contract.

        Args:
            name (ContractName): The contract.
            folder (Optional[Path]): The folder of the schemas and the examples, the folder of this module by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.name = name
        self.folder = folder if folder else Path(__file__).resolve().parent
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, source: str, reason: str) -> SEQaContractUnreadable:
        """Build the error of a file that cannot be used.

        Args:
            source (str): The file, as the person knows it.
            reason (str): The reason, a sentence.

        Returns:
            SEQaContractUnreadable: The error to raise.
        """
        return SEQaContractUnreadable(
            f"Cannot read the {self.name.value} file {source}: {reason}",
            "Fix the file or restore it, then run the command again.",
        )

    def _invalid(self, source: str, detail: str) -> SEQaContractInvalid:
        """Build the error of data that the model refuses.

        Args:
            source (str): The file or the origin of the data.
            detail (str): The refused fields, a sentence.

        Returns:
            SEQaContractInvalid: The error to raise.
        """
        return SEQaContractInvalid(
            f"The {self.name.value} data of {source} is refused: {detail}",
            f"Fix the {self.name.value} data to match its schema, then run the command again.",
        )

    def _object(self, kind: str) -> Tuple[str, Dict[str, JsonValue]]:
        """Read the schema or the example file, and check that it holds a JSON object.

        Args:
            kind (str): ``SCHEMA_FOLDER`` or ``EXAMPLE_FOLDER``.

        Returns:
            Tuple[str, Dict[str, JsonValue]]: The text of the file and the object it holds.

        Raises:
            SEQaContractUnreadable: If the file is missing, unreadable, not JSON or not an object.
        """
        path = self.folder / kind / f"{self.name.value}{self.SUFFIX}"
        try:
            text = path.read_text(encoding="utf-8")
            data = json.loads(text)
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The %s file %s cannot be read: %s.", kind, path.name, type(error).__name__)
            raise self._unreadable(str(path), f"it cannot be read ({type(error).__name__}).") from error
        except json.JSONDecodeError as error:
            self.logger.error("The %s file %s is not JSON.", kind, path.name)
            raise self._unreadable(str(path), "it is not valid JSON.") from error
        if not isinstance(data, dict):
            self.logger.error("The %s file %s is not an object.", kind, path.name)
            raise self._unreadable(str(path), "its top level is not an object.")
        self.logger.debug("Read the %s of %s with %d keys.", kind, self.name.value, len(data))
        return text, data

    def _refused_fields(self, error: ValidationError) -> str:
        """Name the locations and the messages of a validation error, never its input.

        Args:
            error (ValidationError): The error.

        Returns:
            str: One sentence that lists each refused field with its message.
        """
        parts: List[str] = []
        for item in error.errors(include_input=False, include_url=False):
            location = ".".join(str(step) for step in item["loc"]) or "(root)"
            parts.append(f"{location}: {item['msg']}")
        self.logger.debug("Named %d refused fields of the %s data.", len(parts), self.name.value)
        return "; ".join(parts) + "."

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def model(self) -> Type[QaModel]:
        """Return the model of the contract.

        Returns:
            Type[QaModel]: The model class.
        """
        return self.MODELS[self.name]

    def schema(self) -> str:
        """Read the JSON schema of the contract.

        Returns:
            str: The JSON text of the schema file.

        Raises:
            SEQaContractUnreadable: If the file is missing, unreadable, not JSON or not an object.
        """
        text, _ = self._object(self.SCHEMA_FOLDER)
        self.logger.debug("Giving the schema text of %s.", self.name.value)
        return text

    def example(self) -> QaModel:
        """Read the example of the contract into its model.

        Returns:
            QaModel: The validated example.

        Raises:
            SEQaContractUnreadable: If the file is missing, unreadable, not JSON or not an object.
            SEQaContractInvalid: If the model refuses the example.
        """
        _, data = self._object(self.EXAMPLE_FOLDER)
        self.logger.debug("Loading the example of %s.", self.name.value)
        return self.load(data, f"{self.name.value} example")

    def load(self, data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel:
        """Validate data with the model of the contract.

        Args:
            data (JsonValue): The data.
            source (str): The file or the origin of the data, named in the error.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            QaModel: The validated model.

        Raises:
            SEQaContractInvalid: If the model refuses the data.
        """
        context = {QaModel.KNOWN_IDS: list(known_ids)} if known_ids is not None else None
        try:
            loaded = self.model.model_validate(data, context=context)
        except SEInvalidModelException as error:
            self.logger.error("The %s data of %s is refused: %s.", self.name.value, source, type(error).__name__)
            raise self._invalid(source, f"{error.cause} {error.action}") from error
        except ValidationError as error:
            self.logger.error(
                "The %s data of %s is refused on %d fields.", self.name.value, source, error.error_count()
            )
            raise self._invalid(source, self._refused_fields(error)) from error
        self.logger.info("Read the %s data of %s.", self.name.value, source)
        return loaded

    def read(self, path: Path, known_ids: Optional[Sequence[str]] = None) -> QaModel:
        """Read a file into the model of the contract, as JSON for ``.json`` and as YAML otherwise.

        Args:
            path (Path): The file.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            QaModel: The validated model.

        Raises:
            SEQaContractUnreadable: If the file is missing, cannot be read or cannot be parsed.
            SEQaContractInvalid: If the model refuses the data.
        """
        source = str(path)
        try:
            text = path.read_text(encoding="utf-8")
            data = json.loads(text) if path.suffix == self.SUFFIX else yaml.safe_load(text)
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The file %s cannot be read: %s.", path.name, type(error).__name__)
            raise self._unreadable(source, f"it cannot be read ({type(error).__name__}).") from error
        except (json.JSONDecodeError, yaml.YAMLError) as error:
            self.logger.error("The file %s cannot be parsed: %s.", path.name, type(error).__name__)
            raise self._unreadable(source, "it is not valid JSON or YAML.") from error
        self.logger.debug("Parsed the file %s.", path.name)
        return self.load(data, source, known_ids)
