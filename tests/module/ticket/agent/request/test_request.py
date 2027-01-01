from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentKindCatalogUnreadable
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.engine.orchestrator.run.agent.kind.enums import AgentToolSet
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.ticket.agent.request.request import TicketRequestBuilder


class TestTicketRequestBuilder:
    @pytest.mark.parametrize("kind", list(AgentKind))
    def test_an_editing_kind_is_made_read_only_and_every_other_entry_is_kept(self, kind: AgentKind) -> None:
        shipped = AgentRunRequestBuilder().kind_catalog().kinds.entry(kind)
        entry = TicketRequestBuilder().kind_catalog().kinds.entry(kind)
        expected = AgentToolSet.READ_ONLY if shipped.tools == AgentToolSet.EDITING else shipped.tools
        assert (entry.tier, entry.tools, entry.timeout_s) == (shipped.tier, expected, shipped.timeout_s)

    def test_the_catalogue_of_the_engine_is_left_as_shipped(self) -> None:
        TicketRequestBuilder().kind_catalog()
        shipped = AgentRunRequestBuilder().kind_catalog()
        assert shipped.kinds.entry(AgentKind.EXPLAINER).tools == AgentToolSet.EDITING

    def test_the_catalogue_is_built_once(self) -> None:
        builder = TicketRequestBuilder()
        assert builder.kind_catalog() is builder.kind_catalog()

    def test_the_request_of_an_editing_kind_reads_and_searches_only(self, tmp_path: Path) -> None:
        request = TicketRequestBuilder().build("T9.01", AgentKind.EXPLAINER, "Explain.", str(tmp_path), 60)
        assert request.tools == list(AgentRunRequestBuilder.READ_ONLY_TOOLS)

    def test_a_catalogue_that_cannot_be_read_is_refused(self, tmp_path: Path) -> None:
        builder = TicketRequestBuilder(AppConfigFile(tmp_path / "missing.yaml"))
        with pytest.raises(SEAgentKindCatalogUnreadable):
            builder.kind_catalog()
