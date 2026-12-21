from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.scenario.exception import SEScenarioUnwritable


class ScenarioStore:
    """The scenario files of the project, ``<root>/<release>/<id>.yaml`` (E-F8-02).

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of a scenario file.
        SORTED_KEYS (ClassVar[Tuple[str, ...]]): The keys whose lists are written sorted.
        root (Path): The folder of the scenarios.
        contract (FleetContract): The contract that reads and validates a scenario.
        logger (Logger): The logger of the store.

    Notes:
        - Files are written in binary so the line ends stay LF on every system.
    """

    SUFFIX: ClassVar[str] = ".yaml"
    SORTED_KEYS: ClassVar[Tuple[str, ...]] = ("fixtures", "rule-refs", "spec-refs")

    def __init__(self, root: Path, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None:
        """Create the store.

        Args:
            root (Path): The folder of the scenarios.
            contract (Optional[FleetContract]): The scenario contract, built by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.contract = contract if contract else FleetContract(ContractName.SCENARIO)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path_of(self, release: str, scenario_id: str) -> Path:
        """Return the path of a scenario file.

        Args:
            release (str): The release.
            scenario_id (str): The scenario ID.

        Returns:
            Path: ``<root>/<release>/<id>.yaml``.
        """
        return self.root / release / f"{scenario_id}{self.SUFFIX}"

    def dump(self, scenario: QaScenario) -> bytes:
        """Serialise a scenario to its stable bytes.

        Args:
            scenario (QaScenario): The scenario.

        Returns:
            bytes: The YAML, UTF-8, with LF line ends and sorted keys.
        """
        data: Dict[str, JsonValue] = scenario.model_dump(mode="json", by_alias=True, exclude_none=True)
        for key in self.SORTED_KEYS:
            value = data.get(key)
            if isinstance(value, list):
                ordered: List[JsonValue] = [str(item) for item in sorted(str(item) for item in value)]
                data[key] = ordered
        text = yaml.safe_dump(data, sort_keys=True, allow_unicode=True, default_flow_style=False)
        self.logger.debug("Dumped the scenario %s.", scenario.id)
        return text.replace("\r\n", "\n").encode("utf-8")

    def write(self, scenario: QaScenario) -> Path:
        """Write a scenario file, leaving a file with the same bytes untouched.

        Args:
            scenario (QaScenario): The scenario.

        Returns:
            Path: The path of the file.

        Raises:
            SEScenarioUnwritable: If the file cannot be written.
        """
        path = self.path_of(scenario.release, scenario.id)
        data = self.dump(scenario)
        try:
            if path.is_file() and path.read_bytes() == data:
                self.logger.debug("The scenario %s is unchanged.", scenario.id)
                return path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        except OSError as error:
            self.logger.error("The scenario %s cannot be written: %s.", scenario.id, type(error).__name__)
            raise SEScenarioUnwritable(
                f"Cannot write the scenario {scenario.id} ({type(error).__name__}).",
                "Check that the scenarios folder can be written, then run the command again.",
            ) from error
        self.logger.info("Wrote the scenario %s.", scenario.id)
        return path

    def read(self, release: str, known_ids: Optional[Sequence[str]] = None) -> List[QaScenario]:
        """Read the scenarios of a release.

        Args:
            release (str): The release.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            List[QaScenario]: The scenarios, sorted by ID, empty when the release folder does not exist.
        """
        folder = self.root / release
        if not folder.is_dir():
            self.logger.debug("The release %s has no scenario folder.", release)
            return []
        scenarios: List[QaScenario] = []
        for path in sorted(folder.glob(f"*{self.SUFFIX}")):
            loaded = self.contract.read(path, known_ids)
            if isinstance(loaded, QaScenario):
                scenarios.append(loaded)
        scenarios.sort(key=lambda item: item.id)
        self.logger.info("Read %d scenarios of the release %s.", len(scenarios), release)
        return scenarios
