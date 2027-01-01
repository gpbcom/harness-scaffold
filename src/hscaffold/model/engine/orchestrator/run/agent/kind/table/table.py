from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.entry import AgentKindEntry
from hscaffold.model.engine.orchestrator.run.agent.kind.table.exception import (
    SEAgentKindTableInvalidEntry,
    SEAgentKindTableMissingEntry,
)
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class AgentKindTable(BaseModel):
    """The entry of each agent kind, one field per kind.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads the value of each kind.
        planner (Optional[AgentKindEntry]): The entry of the planner agent kind.
        reviewer (Optional[AgentKindEntry]): The entry of the reviewer agent kind.
        efficiency_analyst (Optional[AgentKindEntry]): The entry of the efficiency-analyst agent kind.
        implementer (Optional[AgentKindEntry]): The entry of the implementer agent kind.
        test_writer (Optional[AgentKindEntry]): The entry of the test-writer agent kind.
        frontend_implementer (Optional[AgentKindEntry]): The entry of the frontend-implementer agent kind.
        integrator (Optional[AgentKindEntry]): The entry of the integrator agent kind.
        ticket_writer (Optional[AgentKindEntry]): The entry of the ticket-writer agent kind.
        explainer (Optional[AgentKindEntry]): The entry of the explainer agent kind.
        doc_writer (Optional[AgentKindEntry]): The entry of the doc-writer agent kind.
        scribe (Optional[AgentKindEntry]): The entry of the scribe agent kind.
        verifier (Optional[AgentKindEntry]): The entry of the verifier agent kind.
        runner (Optional[AgentKindEntry]): The entry of the runner agent kind.
        screen_drawer (Optional[AgentKindEntry]): The entry of the screen-drawer agent kind.
        mockup_drawer (Optional[AgentKindEntry]): The entry of the mockup-drawer agent kind.
        spec_writer (Optional[AgentKindEntry]): The entry of the spec-writer agent kind.
        spec_reviewer (Optional[AgentKindEntry]): The entry of the spec-reviewer agent kind.
        spec_judge (Optional[AgentKindEntry]): The entry of the spec-judge agent kind.
        data_modeller (Optional[AgentKindEntry]): The entry of the data-modeller agent kind.
        interviewer (Optional[AgentKindEntry]): The entry of the interviewer agent kind.
        persona_writer (Optional[AgentKindEntry]): The entry of the persona-writer agent kind.
        scenario_writer (Optional[AgentKindEntry]): The entry of the scenario-writer agent kind.
        qa_triager (Optional[AgentKindEntry]): The entry of the qa-triager agent kind.
        convention_analyst (Optional[AgentKindEntry]): The entry of the convention-analyst agent kind.
    """

    model_config = ConfigDict(
        extra="forbid", frozen=True, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True
    )

    planner: Optional[AgentKindEntry] = Field(
        default=None, alias="planner", description="The entry of the planner agent kind."
    )
    reviewer: Optional[AgentKindEntry] = Field(
        default=None, alias="reviewer", description="The entry of the reviewer agent kind."
    )
    efficiency_analyst: Optional[AgentKindEntry] = Field(
        default=None, alias="efficiency-analyst", description="The entry of the efficiency-analyst agent kind."
    )
    implementer: Optional[AgentKindEntry] = Field(
        default=None, alias="implementer", description="The entry of the implementer agent kind."
    )
    test_writer: Optional[AgentKindEntry] = Field(
        default=None, alias="test-writer", description="The entry of the test-writer agent kind."
    )
    frontend_implementer: Optional[AgentKindEntry] = Field(
        default=None, alias="frontend-implementer", description="The entry of the frontend-implementer agent kind."
    )
    integrator: Optional[AgentKindEntry] = Field(
        default=None, alias="integrator", description="The entry of the integrator agent kind."
    )
    ticket_writer: Optional[AgentKindEntry] = Field(
        default=None, alias="ticket-writer", description="The entry of the ticket-writer agent kind."
    )
    explainer: Optional[AgentKindEntry] = Field(
        default=None, alias="explainer", description="The entry of the explainer agent kind."
    )
    doc_writer: Optional[AgentKindEntry] = Field(
        default=None, alias="doc-writer", description="The entry of the doc-writer agent kind."
    )
    scribe: Optional[AgentKindEntry] = Field(
        default=None, alias="scribe", description="The entry of the scribe agent kind."
    )
    verifier: Optional[AgentKindEntry] = Field(
        default=None, alias="verifier", description="The entry of the verifier agent kind."
    )
    runner: Optional[AgentKindEntry] = Field(
        default=None, alias="runner", description="The entry of the runner agent kind."
    )
    screen_drawer: Optional[AgentKindEntry] = Field(
        default=None, alias="screen-drawer", description="The entry of the screen-drawer agent kind."
    )
    mockup_drawer: Optional[AgentKindEntry] = Field(
        default=None, alias="mockup-drawer", description="The entry of the mockup-drawer agent kind."
    )
    spec_writer: Optional[AgentKindEntry] = Field(
        default=None, alias="spec-writer", description="The entry of the spec-writer agent kind."
    )
    spec_reviewer: Optional[AgentKindEntry] = Field(
        default=None, alias="spec-reviewer", description="The entry of the spec-reviewer agent kind."
    )
    spec_judge: Optional[AgentKindEntry] = Field(
        default=None, alias="spec-judge", description="The entry of the spec-judge agent kind."
    )
    data_modeller: Optional[AgentKindEntry] = Field(
        default=None, alias="data-modeller", description="The entry of the data-modeller agent kind."
    )
    interviewer: Optional[AgentKindEntry] = Field(
        default=None, alias="interviewer", description="The entry of the interviewer agent kind."
    )
    persona_writer: Optional[AgentKindEntry] = Field(
        default=None, alias="persona-writer", description="The entry of the persona-writer agent kind."
    )
    scenario_writer: Optional[AgentKindEntry] = Field(
        default=None, alias="scenario-writer", description="The entry of the scenario-writer agent kind."
    )
    qa_triager: Optional[AgentKindEntry] = Field(
        default=None, alias="qa-triager", description="The entry of the qa-triager agent kind."
    )
    convention_analyst: Optional[AgentKindEntry] = Field(
        default=None, alias="convention-analyst", description="The entry of the convention-analyst agent kind."
    )

    @field_validator("*", mode="before")
    def validate_entries(cls, value: JsonValue) -> Optional[AgentKindEntry]:
        """Check the entry of one kind.

        Args:
            value (JsonValue): The raw mapping, an ``AgentKindEntry`` or None.

        Returns:
            Optional[AgentKindEntry]: The entry, or None when the kind has none.

        Raises:
            SEAgentKindTableInvalidEntry: If the value is no entry and no mapping.
        """
        if value is None or isinstance(value, AgentKindEntry):
            return value
        if not isinstance(value, dict):
            raise SEAgentKindTableInvalidEntry(
                f"Invalid entry: {value!r}.",  # noqa: E501
                "Must be the entry of an agent kind.",
            )
        return AgentKindEntry.model_validate(value)

    ############################
    # Publicly Exposed Methods #
    ############################

    def entry(self, kind: AgentKind) -> AgentKindEntry:
        """Give the entry of a kind.

        Args:
            kind (AgentKind): The agent kind.

        Returns:
            AgentKindEntry: The entry of the kind.

        Raises:
            SEAgentKindTableMissingEntry: If the kind has no entry.
        """
        entry: Optional[AgentKindEntry] = getattr(self, kind.name.lower())
        if entry is None:
            raise SEAgentKindTableMissingEntry(
                f"Missing entry: {kind.value}.",  # noqa: E501
                "Must be set before it is read.",
            )
        return entry

    def listed(self) -> List[AgentKind]:
        """List the kinds that have an entry.

        Returns:
            List[AgentKind]: The kinds, in the order of the agent kinds.
        """
        return [kind for kind in AgentKind if getattr(self, kind.name.lower()) is not None]
