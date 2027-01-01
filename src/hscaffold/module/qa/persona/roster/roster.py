from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.persona.answer.record.record import PersonaRecord
from hscaffold.model.module.qa.persona.enums import PersonaStatus
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid


class PersonaRoster:
    """The personas drawn by the agent: validated against the specification IDs, then merged with the written ones.

    Attributes:
        SOURCE_PREFIX (ClassVar[str]): The start of the source named in a refusal.
        known_ids (List[str]): The specification IDs that exist.
        contract (FleetContract): The contract that validates a record.
        logger (Logger): The logger of the roster.

    Notes:
        - **No value of a record is logged**, only the persona name and counts.
    """

    SOURCE_PREFIX: ClassVar[str] = "persona"

    def __init__(
        self,
        known_ids: Sequence[str],
        contract: Optional[FleetContract] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the roster.

        Args:
            known_ids (Sequence[str]): The specification IDs that exist.
            contract (Optional[FleetContract]): The persona contract, built when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.known_ids = list(known_ids)
        self.contract = contract if contract else FleetContract(ContractName.PERSONA)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _name(self, record: PersonaRecord, position: int) -> str:
        """Name a record: its id, else its specification name, else its position.

        Args:
            record (PersonaRecord): The record of the agent.
            position (int): The 1-based position of the record.

        Returns:
            str: The name.
        """
        if isinstance(record, PersonaRecord):
            for value in (record.id, record.spec_name):
                if isinstance(value, str) and value.strip():
                    return value.strip()
        self.logger.debug("The record #%d has no id and no specification name.", position)
        return f"#{position}"

    def _key(self, persona: QaPersona) -> str:
        """Return the comparison key of a specification name.

        Args:
            persona (QaPersona): The persona.

        Returns:
            str: The stripped and case-folded name.
        """
        return persona.spec_name.strip().casefold()

    def _refuse(self, name: str, message: str, refusals: List[str]) -> None:
        """Record one refusal and log it as a warning.

        Args:
            name (str): The name of the persona.
            message (str): The refusal message.
            refusals (List[str]): The refusals so far, appended to.
        """
        self.logger.warning("The persona %s is refused.", name)
        refusals.append(message)

    ############################
    # Publicly Exposed Methods #
    ############################

    def validate(self, records: Sequence[PersonaRecord]) -> Tuple[List[QaPersona], List[str]]:
        """Validate the records of the agent, keeping the valid ones and naming each refusal.

        Args:
            records (Sequence[PersonaRecord]): The records of the agent.

        Returns:
            Tuple[List[QaPersona], List[str]]: The valid personas and one message per refused record, in input order.
        """
        personas: List[QaPersona] = []
        refusals: List[str] = []
        seen: Set[str] = set()
        for position, record in enumerate(records, start=1):
            name = self._name(record, position)
            source = f"{self.SOURCE_PREFIX} {name}"
            if not isinstance(record, PersonaRecord):
                self._refuse(name, f"The persona {name} is refused: it is not a mapping.", refusals)
                continue
            try:
                loaded = self.contract.load(record.model_dump(), source, self.known_ids)
            except SEQaContractInvalid as error:
                self._refuse(name, error.cause, refusals)
                continue
            if not isinstance(loaded, QaPersona):
                self._refuse(name, f"The persona {name} is refused: it is not a persona.", refusals)
                continue
            if loaded.id in seen:
                self._refuse(name, f"The persona {name} is refused: its id {loaded.id} is already drawn.", refusals)
                continue
            seen.add(loaded.id)
            personas.append(loaded)
        self.logger.info("Validated %d personas and refused %d.", len(personas), len(refusals))
        return personas, refusals

    def merge(
        self, drawn: Sequence[QaPersona], previous: Sequence[QaPersona]
    ) -> Tuple[List[QaPersona], List[str], List[str]]:
        """Merge the drawn personas with the written ones, so that an id never changes.

        Args:
            drawn (Sequence[QaPersona]): The personas just drawn.
            previous (Sequence[QaPersona]): The personas already written.

        Returns:
            Tuple[List[QaPersona], List[str], List[str]]: The personas to write sorted by id, the added ids and the
                retired ids, both sorted.
        """
        by_name: Dict[str, QaPersona] = {}
        by_id: Dict[str, QaPersona] = {}
        for earlier in previous:
            by_name.setdefault(self._key(earlier), earlier)
            by_id.setdefault(earlier.id, earlier)
        written: Dict[str, QaPersona] = {}
        matched: Set[str] = set()
        added: List[str] = []
        for persona in drawn:
            old: Optional[QaPersona] = by_name.get(self._key(persona)) or by_id.get(persona.id)
            if old is None:
                written[persona.id] = persona.model_copy(update={"status": PersonaStatus.DRAFT})
                added.append(persona.id)
                continue
            matched.add(old.id)
            status = PersonaStatus.APPROVED if old.status == PersonaStatus.APPROVED else PersonaStatus.DRAFT
            written[old.id] = persona.model_copy(update={"id": old.id, "status": status})
        retired: List[str] = []
        for gone in previous:
            if gone.id in matched or gone.id in written:
                continue
            written[gone.id] = gone.model_copy(update={"status": PersonaStatus.RETIRED})
            if gone.status != PersonaStatus.RETIRED:
                retired.append(gone.id)
        self.logger.info("Merged %d personas: %d added and %d retired.", len(written), len(added), len(retired))
        return [written[key] for key in sorted(written)], sorted(added), sorted(retired)
