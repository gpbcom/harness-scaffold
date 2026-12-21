from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.scenario.exception import SEScenarioRefused


class ScenarioCheck:
    """The validation of one scenario an agent wrote (UC-F8-02 step 6).

    Attributes:
        contract (FleetContract): The contract that validates the schema and the citations.
        logger (Logger): The logger of the check.
    """

    def __init__(self, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            contract (Optional[FleetContract]): The scenario contract, built by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.contract = contract if contract else FleetContract(ContractName.SCENARIO)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refused(self, scenario_id: str, rule: str) -> SEScenarioRefused:
        """Build the refusal of a scenario, which names its ID and the rule, never a value.

        Args:
            scenario_id (str): The scenario ID.
            rule (str): The rule broken, a sentence.

        Returns:
            SEScenarioRefused: The error to raise.
        """
        return SEScenarioRefused(
            f"The scenario {scenario_id} is refused: {rule}",
            "Write the scenario again so that it follows the rule, then run the command again.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(
        self,
        data: Dict[str, JsonValue],
        source: str,
        spec_id: str,
        known_ids: Sequence[str],
        personas: Sequence[str],
    ) -> QaScenario:
        """Validate one scenario against its contract and the engine's own checks.

        Args:
            data (Dict[str, JsonValue]): The scenario the agent wrote.
            source (str): The origin of the data, named in an error.
            spec_id (str): The specification the scenario was written for.
            known_ids (Sequence[str]): The specification IDs that exist.
            personas (Sequence[str]): The slugs of the personas that exist.

        Returns:
            QaScenario: The validated scenario.

        Raises:
            SEQaContractInvalid: If the contract refuses the data.
            SEScenarioRefused: If the clock is missing, the persona is unknown or ``spec_id`` is not cited.
        """
        loaded = self.contract.load(data, source, known_ids)
        if not isinstance(loaded, QaScenario):
            self.logger.error("The data of %s is not a scenario.", source)
            raise self._refused(source, "the data is not a scenario.")
        if loaded.clock is None:
            self.logger.error("The scenario %s is refused: clock missing.", loaded.id)
            raise self._refused(loaded.id, "the field clock is missing.")
        if loaded.persona not in personas:
            self.logger.error("The scenario %s is refused: unknown persona.", loaded.id)
            raise self._refused(loaded.id, "the field persona is not a known persona.")
        if spec_id not in loaded.spec_refs:
            self.logger.error("The scenario %s is refused: spec-refs lacks the specification.", loaded.id)
            raise self._refused(loaded.id, "the field spec-refs does not hold the specification it was written for.")
        self.logger.info("The scenario %s passed the check.", loaded.id)
        return loaded
