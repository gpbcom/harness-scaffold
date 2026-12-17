from __future__ import annotations

# Standard library imports
import logging
import re
import socket
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.linear.client.client import LinearGraphqlClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from tests.contract.pm.linear.fake.graphql_selection import GraphqlSelection
from tests.contract.pm.linear.fake.server import LinearStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring

RECORDING = Path(__file__).resolve().parents[5] / "contract" / "pm" / "linear" / "recording" / "workspace.json"
OPERATION = "read_item"
MISSING_ID = "no-such-issue"


class TestLinearGraphqlClient:
    @pytest.fixture
    def stand_in(self) -> Iterator[LinearStandIn]:
        server = LinearStandIn(RECORDING)
        server.listen()
        yield server
        server.close()

    def client_for(self, url: str, token: Optional[str]) -> LinearGraphqlClient:
        environment: Dict[str, str] = {} if token is None else {"HSCAFFOLD_LINEAR_TOKEN": token}
        store = CredentialStore(environment=environment, backend=StandInKeyring(), masks=[])
        return LinearGraphqlClient(endpoint=url, store=store, retry_wait_s=0.0, timeout_s=5.0)

    def viewer(self, client: LinearGraphqlClient) -> Dict[str, JsonValue]:
        return client.execute(OPERATION, "Viewer", LinearGraphqlClient.VIEWER, {})

    def test_execute_returns_the_data_object_of_a_viewer_call(self, stand_in: LinearStandIn) -> None:
        data = self.viewer(self.client_for(stand_in.url, LinearStandIn.TOKEN))
        viewer = data["viewer"]
        assert isinstance(viewer, dict)
        assert viewer["id"] == "viewer-1"

    def test_the_request_carries_the_operation_name_the_query_and_the_variables(self, stand_in: LinearStandIn) -> None:
        self.client_for(stand_in.url, LinearStandIn.TOKEN).execute(
            OPERATION, "Team", LinearGraphqlClient.TEAM, {"key": "ENG"}
        )
        assert stand_in.requests == [
            {"operationName": "Team", "query": LinearGraphqlClient.TEAM, "variables": {"key": "ENG"}}
        ]

    def test_an_api_key_is_sent_as_the_authorization_header_itself(self, stand_in: LinearStandIn) -> None:
        self.viewer(self.client_for(stand_in.url, LinearStandIn.TOKEN))
        assert stand_in.authorizations == [LinearStandIn.TOKEN]

    def test_a_token_without_the_api_key_prefix_is_sent_as_a_bearer_token(self, stand_in: LinearStandIn) -> None:
        client = self.client_for(stand_in.url, "oauth-token-0123456789")
        with pytest.raises(SEProjectToolUnauthorizedError):
            self.viewer(client)
        assert stand_in.authorizations == ["Bearer oauth-token-0123456789"]

    def test_a_missing_token_is_refused_without_any_request(self, stand_in: LinearStandIn) -> None:
        client = self.client_for(stand_in.url, None)
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            self.viewer(client)
        text = str(raised.value)
        assert "linear" in text
        assert "HSCAFFOLD_LINEAR_TOKEN" in text
        assert "hscaffold credentials set linear" in text
        assert stand_in.requests == []

    @pytest.mark.parametrize(
        ("status", "code"),
        [(401, None), (403, None), (400, "AUTHENTICATION_ERROR"), (400, "FORBIDDEN")],
    )
    def test_an_authentication_failure_is_unauthorized(
        self, stand_in: LinearStandIn, status: int, code: Optional[str]
    ) -> None:
        stand_in.fail_next(status, code)
        with pytest.raises(SEProjectToolUnauthorizedError):
            self.viewer(self.client_for(stand_in.url, LinearStandIn.TOKEN))

    def test_a_429_is_retried_and_then_succeeds(self, stand_in: LinearStandIn) -> None:
        stand_in.fail_next(429, None, 2)
        data = self.viewer(self.client_for(stand_in.url, LinearStandIn.TOKEN))
        assert "viewer" in data
        assert len(stand_in.requests) == 3

    def test_a_rate_limit_that_lasts_raises_after_the_retries(self, stand_in: LinearStandIn) -> None:
        stand_in.fail_next(400, "RATELIMITED", 4)
        with pytest.raises(SEProjectToolRateLimitedError):
            self.viewer(self.client_for(stand_in.url, LinearStandIn.TOKEN))
        assert len(stand_in.requests) == 1 + LinearGraphqlClient.RETRIES_MAX

    def test_a_closed_port_is_unreachable_and_names_the_operation(self) -> None:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        client = self.client_for(f"http://127.0.0.1:{port}/graphql", LinearStandIn.TOKEN)
        with pytest.raises(SEProjectToolUnreachableError) as raised:
            self.viewer(client)
        assert OPERATION in str(raised.value)

    def test_another_graphql_error_is_refused_and_quotes_its_message(self, stand_in: LinearStandIn) -> None:
        client = self.client_for(stand_in.url, LinearStandIn.TOKEN)
        with pytest.raises(SEProjectToolRefusedError) as raised:
            client.execute(OPERATION, "Issue", LinearGraphqlClient.ISSUE, {"id": MISSING_ID})
        assert "Entity not found: Issue" in str(raised.value)

    @pytest.mark.parametrize(
        ("error_type", "status", "code", "token"),
        [
            (SEProjectToolUnauthorizedError, 401, None, LinearStandIn.TOKEN),
            (SEProjectToolRateLimitedError, 400, "RATELIMITED", LinearStandIn.TOKEN),
            (SEProjectToolUnauthorizedError, 401, None, None),
        ],
    )
    def test_every_error_names_the_adapter_and_the_operation(
        self,
        stand_in: LinearStandIn,
        error_type: Type[SEProjectToolError],
        status: int,
        code: Optional[str],
        token: Optional[str],
    ) -> None:
        stand_in.fail_next(status, code, 4)
        with pytest.raises(error_type) as raised:
            self.viewer(self.client_for(stand_in.url, token))
        assert raised.value.adapter_id == "linear"
        assert raised.value.operation == OPERATION

    def test_a_refused_error_names_the_adapter_and_the_operation(self, stand_in: LinearStandIn) -> None:
        client = self.client_for(stand_in.url, LinearStandIn.TOKEN)
        with pytest.raises(SEProjectToolRefusedError) as raised:
            client.execute(OPERATION, "Issue", LinearGraphqlClient.ISSUE, {"id": MISSING_ID})
        assert raised.value.adapter_id == "linear"
        assert raised.value.operation == OPERATION

    def test_the_token_appears_in_no_result_error_or_log_line(
        self, stand_in: LinearStandIn, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        client = self.client_for(stand_in.url, LinearStandIn.TOKEN)
        texts: List[str] = [repr(self.viewer(client))]
        stand_in.fail_next(429, None, 1)
        texts.append(repr(self.viewer(client)))
        with pytest.raises(SEProjectToolRefusedError) as refused:
            client.execute(OPERATION, "Issue", LinearGraphqlClient.ISSUE, {"id": MISSING_ID})
        texts.append(str(refused.value))
        stand_in.fail_next(401, None)
        with pytest.raises(SEProjectToolUnauthorizedError) as unauthorized:
            self.viewer(client)
        texts.append(str(unauthorized.value))
        texts.extend(record.getMessage() for record in caplog.records)
        assert caplog.records
        assert all(LinearStandIn.TOKEN not in text for text in texts)

    @pytest.mark.parametrize(
        ("member", "name"),
        [
            ("VIEWER", "query Viewer"),
            ("TEAM", "query Team($key: String!)"),
            ("ISSUES", "query Issues($teamId: "),
            ("ISSUE", "query Issue"),
            ("ISSUE_CREATE", "mutation IssueCreate"),
            ("ISSUE_UPDATE", "mutation IssueUpdate"),
            ("ISSUE_RELATION_CREATE", "mutation IssueRelationCreate"),
            ("USERS", "query Users"),
            ("ISSUE_LABEL_CREATE", "mutation IssueLabelCreate"),
            ("PROJECTS", "query Projects"),
            ("PROJECT_CREATE", "mutation ProjectCreate"),
            ("PROJECT_UPDATE", "mutation ProjectUpdate"),
        ],
    )
    def test_each_document_declares_its_pinned_operation_name(self, member: str, name: str) -> None:
        assert name in getattr(LinearGraphqlClient, member)

    def test_the_issue_documents_select_the_parent_and_the_titles_the_reader_reads(self) -> None:
        for document in (LinearGraphqlClient.ISSUE, LinearGraphqlClient.ISSUES):
            assert "parent { id title }" in document
            assert "inverseRelations(first: " in document
            assert "nodes { type issue { id title } }" in document
            assert "relations(" not in document.replace("inverseRelations(", "")

    def test_the_stand_in_returns_only_the_fields_a_query_selects(self, stand_in: LinearStandIn) -> None:
        client = self.client_for(stand_in.url, LinearStandIn.TOKEN)
        data = client.execute(OPERATION, "Viewer", "query Viewer { viewer { id } }", {})
        assert data == {"viewer": {"id": "viewer-1"}}

    def _cost(self, node: Dict[str, JsonValue]) -> float:
        fields = node["fields"]
        assert isinstance(fields, dict)
        total = 0.0
        for child in fields.values():
            assert isinstance(child, dict)
            grand = child["fields"]
            assert isinstance(grand, dict)
            if not grand:
                total += 0.1
                continue
            first = child["first"]
            inner = self._cost(child)
            if "nodes" in grand:
                assert isinstance(first, int), "A nested connection has no explicit first."
                total += 1 + first * inner
            else:
                total += 1 + inner
        return total

    def test_each_connection_of_the_issues_query_carries_a_first_and_the_cost_stays_under_the_limit(self) -> None:
        tree = GraphqlSelection().parse(LinearGraphqlClient.ISSUES)
        assert re.search(r"\bfirst: \d+, after", LinearGraphqlClient.ISSUES)
        fields = tree["fields"]
        assert isinstance(fields, dict)
        issues = fields["issues"]
        assert isinstance(issues, dict)
        page = issues["first"]
        assert isinstance(page, int)
        cost = page * self._cost(issues)
        assert cost < 10000

    def test_the_credential_name_is_linear(self) -> None:
        assert CredentialName.LINEAR == "linear"
