from __future__ import annotations

# Standard library imports
import asyncio
import logging
import socket
import threading
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest
from keyring.backend import KeyringBackend
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.notion.client.client import NotionClient
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.notion.database.database import NotionDatabase
from hscaffold.model.extension.adapter.pm.notion.page.page import NotionPage
from hscaffold.model.extension.adapter.pm.notion.paragraph.paragraph import NotionParagraph
from hscaffold.model.extension.adapter.pm.notion.property.enums import NotionPropertyKind
from hscaffold.model.extension.adapter.pm.notion.property.property import NotionProperty
from hscaffold.model.extension.adapter.pm.notion.user.user import NotionUser
from tests.contract.pm.notion.server.server import NotionStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring

ClientFactory = Callable[[str, Dict[str, str], Optional[KeyringBackend]], NotionClient]


class TestNotionClient:
    def _closed_port_url(self) -> str:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        return f"http://127.0.0.1:{port}"

    def _serve_once(self, listener: socket.socket, reply: bytes) -> None:
        connection, _ = listener.accept()
        with connection:
            connection.recv(65536)
            connection.sendall(reply)

    def _stored_page(self, stand_in: NotionStandIn, page_id: str) -> None:
        stand_in.pages[page_id] = {
            "object": "page",
            "id": page_id,
            "url": f"https://www.notion.so/{page_id}",
            "archived": False,
            "properties": {},
        }

    def _users(self, client: NotionClient) -> List[NotionUser]:
        async def collect() -> List[NotionUser]:
            return [user async for user in client.users("find an account")]

        return asyncio.run(collect())

    def _call(self, scenario: str, client: NotionClient) -> None:
        if scenario == "not-found":
            asyncio.run(client.page("read a page", "unknown"))
        else:
            asyncio.run(client.bot("read the bot user"))

    def _fail(self, scenario: str, stand_in: NotionStandIn, client_with: ClientFactory) -> SEProjectToolError:
        good = {"HSCAFFOLD_NOTION_TOKEN": NotionStandIn.TOKEN}
        if scenario == "missing-token":
            client = client_with(stand_in.url, {}, None)
        elif scenario == "failing-keyring":
            client = client_with(stand_in.url, {}, StandInKeyring(failing=True))
        elif scenario == "wrong-token":
            client = client_with(stand_in.url, {"HSCAFFOLD_NOTION_TOKEN": "ntn_wrong"}, None)
        elif scenario == "not-found":
            client = client_with(stand_in.url, good, None)
        elif scenario == "rate-limited":
            stand_in.rate_limited = 10
            client = client_with(stand_in.url, good, None)
        elif scenario == "server-errors":
            stand_in.server_errors = 10
            client = client_with(stand_in.url, good, None)
        else:
            client = client_with(self._closed_port_url(), good, None)
        with pytest.raises(SEProjectToolError) as caught:
            self._call(scenario, client)
        return caught.value

    def test_a_truncated_answer_is_unreachable(self, client_with: ClientFactory) -> None:
        reply = b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 100\r\n\r\n{}"
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            port = listener.getsockname()[1]
            thread = threading.Thread(target=self._serve_once, args=(listener, reply))
            thread.start()
            client = client_with(f"http://127.0.0.1:{port}", {"HSCAFFOLD_NOTION_TOKEN": NotionStandIn.TOKEN}, None)

            with pytest.raises(SEProjectToolUnreachableError):
                asyncio.run(client.bot("read the bot user"))
            thread.join(timeout=5)

    def test_a_call_sends_the_token_the_version_and_the_content_type(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        asyncio.run(client.bot("read the bot user"))

        headers = {key.lower(): value for key, value in stand_in.headers[-1].items()}
        assert headers["authorization"] == f"Bearer {NotionStandIn.TOKEN}"
        assert headers["notion-version"] == "2022-06-28"
        assert headers["content-type"] == "application/json"
        assert stand_in.calls[-1] == ("GET", "/v1/users/me")

    def test_a_missing_token_is_unauthorised_and_makes_no_call(
        self, stand_in: NotionStandIn, client_with: ClientFactory
    ) -> None:
        client = client_with(stand_in.url, {}, None)

        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            asyncio.run(client.bot("read the bot user"))

        assert caught.value.adapter_id == "notion"
        assert caught.value.operation == "read the bot user"
        assert "notion" in str(caught.value)
        assert "hscaffold credentials set notion" in str(caught.value)
        assert stand_in.calls == []

    def test_a_failing_keyring_is_unauthorised(self, stand_in: NotionStandIn, client_with: ClientFactory) -> None:
        client = client_with(stand_in.url, {}, StandInKeyring(failing=True))

        with pytest.raises(SEProjectToolUnauthorizedError):
            asyncio.run(client.bot("read the bot user"))

        assert stand_in.calls == []

    def test_a_wrong_token_is_unauthorised(self, stand_in: NotionStandIn, client_with: ClientFactory) -> None:
        client = client_with(stand_in.url, {"HSCAFFOLD_NOTION_TOKEN": "ntn_wrong"}, None)

        with pytest.raises(SEProjectToolUnauthorizedError):
            asyncio.run(client.bot("read the bot user"))

    def test_a_404_is_refused_and_quotes_notions_message(self, client: NotionClient) -> None:
        with pytest.raises(SEProjectToolRefusedError) as caught:
            asyncio.run(client.page("read a page", "unknown"))

        assert "404" in str(caught.value)
        assert caught.value.adapter_id == "notion"

    def test_a_rate_limit_is_waited_out_and_retried(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        stand_in.rate_limited = 2

        answer = asyncio.run(client.bot("read the bot user"))

        assert isinstance(answer, NotionUser)
        assert len(stand_in.calls) == 3

    def test_a_rate_limit_that_lasts_is_reported_after_the_retries(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        stand_in.rate_limited = 10

        with pytest.raises(SEProjectToolRateLimitedError):
            asyncio.run(client.bot("read the bot user"))

        assert len(stand_in.calls) == 1 + NotionClient.RETRIES_MAX

    def test_server_errors_that_last_are_unreachable_after_the_retries(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        stand_in.server_errors = 10

        with pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(client.bot("read the bot user"))

        assert len(stand_in.calls) == 1 + NotionClient.RETRIES_MAX

    def test_a_closed_port_is_unreachable(self, client_with: ClientFactory) -> None:
        client = client_with(self._closed_port_url(), {"HSCAFFOLD_NOTION_TOKEN": NotionStandIn.TOKEN}, None)

        with pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(client.bot("read the bot user"))

    @pytest.mark.parametrize(
        "scenario",
        [
            "missing-token",
            "failing-keyring",
            "wrong-token",
            "not-found",
            "rate-limited",
            "server-errors",
            "closed-port",
        ],
    )
    def test_the_token_is_never_in_an_error_or_a_log_line(
        self,
        scenario: str,
        stand_in: NotionStandIn,
        client_with: ClientFactory,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)

        error = self._fail(scenario, stand_in, client_with)

        assert NotionStandIn.TOKEN not in str(error)
        messages: List[str] = [record.getMessage() for record in caplog.records]
        assert all(NotionStandIn.TOKEN not in message for message in messages)

    def test_the_token_is_never_in_a_returned_answer(
        self, client: NotionClient, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)

        answer = asyncio.run(client.bot("read the bot user"))

        assert NotionStandIn.TOKEN not in repr(answer)
        assert all(NotionStandIn.TOKEN not in record.getMessage() for record in caplog.records)

    def test_the_bot_is_read_as_a_user_that_is_no_person(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        answer = asyncio.run(client.bot("read the bot user"))

        assert answer == NotionUser(id="b0t00000-0000-4000-8000-000000000001", name="Harness-Scaffold", person=False)
        assert stand_in.bodies == [{}]

    def test_a_bot_answer_without_an_id_gives_no_user(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        stand_in.bot = {"object": "user", "name": "Nameless"}

        assert asyncio.run(client.bot("read the bot user")) is None

    def test_a_database_is_read_as_a_model(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        answer = asyncio.run(client.database("read the database", NotionStandIn.DATABASE_ID))

        properties = stand_in.database["properties"]
        assert isinstance(properties, dict)
        assert answer == NotionDatabase(
            id=NotionStandIn.DATABASE_ID,
            name="Harness-Scaffold roadmap",
            url="https://www.notion.so/6f1c9a2e000040008000000000000d001",
            properties=[JsonEntry(key=key, value=value) for key, value in properties.items()],
        )
        assert stand_in.calls == [("GET", f"/v1/databases/{NotionStandIn.DATABASE_ID}")]
        assert stand_in.bodies == [{}]

    def test_a_database_id_is_quoted_in_the_path(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(client.database("read the database", "My roadmap/x"))

        assert stand_in.calls == [("GET", "/v1/databases/My%20roadmap%2Fx")]

    def test_a_malformed_database_answer_gives_empty_values(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        stand_in.database = {"object": "database", "id": 7, "url": "", "title": "Roadmap", "properties": []}

        answer = asyncio.run(client.database("read the database", NotionStandIn.DATABASE_ID))

        assert answer.id is None
        assert not answer.name
        assert answer.url is None
        assert answer.properties == []

    def test_the_title_of_a_database_joins_the_plain_text_of_its_parts(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        stand_in.database["title"] = [{"plain_text": "Road"}, "noise", {"plain_text": 3}, {"plain_text": "map"}]

        assert asyncio.run(client.database("read the database", NotionStandIn.DATABASE_ID)).name == "Roadmap"

    def test_a_page_is_read_as_a_model(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        self._stored_page(stand_in, "page-1")

        answer = asyncio.run(client.page("read a page", "page-1"))

        properties = stand_in.pages["page-1"]["properties"]
        assert isinstance(properties, dict)
        assert answer == NotionPage(
            id="page-1",
            url="https://www.notion.so/page-1",
            archived=False,
            properties=[JsonEntry(key=key, value=value) for key, value in properties.items()],
        )
        assert stand_in.calls == [("GET", "/v1/pages/page-1")]
        assert stand_in.bodies == [{}]

    def test_a_malformed_page_answer_gives_empty_values(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        stand_in.pages["page-1"] = {"object": "page", "id": 7, "url": "", "archived": "yes"}

        answer = asyncio.run(client.page("read a page", "page-1"))

        assert answer.id is None
        assert answer.url is None
        assert answer.archived is False

    @pytest.mark.parametrize("criteria", [None, {"property": "Name", "title": {"starts_with": ""}}])
    def test_a_query_sends_the_filter_and_follows_the_cursor(
        self, criteria: Optional[Dict[str, JsonValue]], client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        identifiers = [f"page-{number}" for number in range(101)]
        for identifier in identifiers:
            self._stored_page(stand_in, identifier)
        sent: Dict[str, JsonValue] = {} if criteria is None else {"filter": criteria}

        answer = asyncio.run(client.query("query the database", NotionStandIn.DATABASE_ID, criteria))

        assert [page.id for page in answer] == identifiers
        assert all(isinstance(page, NotionPage) for page in answer)
        path = f"/v1/databases/{NotionStandIn.DATABASE_ID}/query"
        assert stand_in.calls == [("POST", path), ("POST", path)]
        assert stand_in.bodies == [sent, {**sent, "start_cursor": "100"}]

    def test_a_created_page_sends_the_parent_the_properties_and_the_paragraphs(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        properties = [
            NotionProperty(name="Name", kind=NotionPropertyKind.TITLE, values=["Old title"]),
            NotionProperty(name="Name", kind=NotionPropertyKind.TITLE, values=["T4.14: x"]),
            NotionProperty(name="Kind", kind=NotionPropertyKind.SELECT, values=["ticket"]),
        ]
        paragraphs = [NotionParagraph(chunks=["one", "two"]), NotionParagraph(chunks=["three"])]

        answer = asyncio.run(client.create_page("create a page", NotionStandIn.DATABASE_ID, properties, paragraphs))

        assert stand_in.calls == [("POST", "/v1/pages")]
        assert stand_in.bodies == [
            {
                "parent": {"database_id": NotionStandIn.DATABASE_ID},
                "properties": {
                    "Name": {"title": [{"type": "text", "text": {"content": "T4.14: x"}}]},
                    "Kind": {"select": {"name": "ticket"}},
                },
                "children": [
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {"type": "text", "text": {"content": "one"}},
                                {"type": "text", "text": {"content": "two"}},
                            ]
                        },
                    },
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {"rich_text": [{"type": "text", "text": {"content": "three"}}]},
                    },
                ],
            }
        ]
        assert answer.id in stand_in.pages
        assert answer.model_dump()["properties"] == stand_in.pages[str(answer.id)]["properties"]

    @pytest.mark.parametrize(
        ("name", "kind", "values", "wire"),
        [
            (
                "Name",
                NotionPropertyKind.TITLE,
                ["Renamed"],
                {"title": [{"type": "text", "text": {"content": "Renamed"}}]},
            ),
            ("Status", NotionPropertyKind.STATUS, ["Ready"], {"status": {"name": "Ready"}}),
            ("Kind", NotionPropertyKind.SELECT, ["epic"], {"select": {"name": "epic"}}),
            (
                "Assignee",
                NotionPropertyKind.PEOPLE,
                ["u1", "u2"],
                {"people": [{"object": "user", "id": "u1"}, {"object": "user", "id": "u2"}]},
            ),
            ("Assignee", NotionPropertyKind.PEOPLE, [], {"people": []}),
            ("Parent", NotionPropertyKind.RELATION, ["a", "b"], {"relation": [{"id": "a"}, {"id": "b"}]}),
            (
                "Labels",
                NotionPropertyKind.MULTI_SELECT,
                ["bug", "docs"],
                {"multi_select": [{"name": "bug"}, {"name": "docs"}]},
            ),
        ],
    )
    def test_an_updated_page_sends_each_kind_of_property_in_its_wire_form(
        self,
        name: str,
        kind: NotionPropertyKind,
        values: List[str],
        wire: Dict[str, JsonValue],
        client: NotionClient,
        stand_in: NotionStandIn,
    ) -> None:
        self._stored_page(stand_in, "page-1")

        answer = asyncio.run(
            client.update_page("update a page", "page-1", [NotionProperty(name=name, kind=kind, values=values)])
        )

        assert stand_in.calls == [("PATCH", "/v1/pages/page-1")]
        assert stand_in.bodies == [{"properties": {name: wire}}]
        assert answer.id == "page-1"
        assert answer.model_dump()["properties"] == stand_in.pages["page-1"]["properties"]

    def test_set_options_sends_the_options_of_a_multi_select_property(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        asyncio.run(client.set_options("add labels", NotionStandIn.DATABASE_ID, "Labels", ["bug", "docs"]))

        assert stand_in.calls == [("PATCH", f"/v1/databases/{NotionStandIn.DATABASE_ID}")]
        assert stand_in.bodies == [
            {"properties": {"Labels": {"multi_select": {"options": [{"name": "bug"}, {"name": "docs"}]}}}}
        ]

    def test_add_relations_sends_a_relation_to_the_database_itself_for_each_name(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        asyncio.run(client.add_relations("add relations", NotionStandIn.DATABASE_ID, ["Parent", "Blocked by"]))

        relation: Dict[str, JsonValue] = {"relation": {"database_id": NotionStandIn.DATABASE_ID, "single_property": {}}}
        assert stand_in.calls == [("PATCH", f"/v1/databases/{NotionStandIn.DATABASE_ID}")]
        assert stand_in.bodies == [{"properties": {"Parent": relation, "Blocked by": relation}}]

    def test_users_are_read_as_models_across_every_page(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        answer = self._users(client)

        assert answer == [
            NotionUser(id="account-a", name="Account A", email="a@example.com", person=True),
            NotionUser(id="account-b", name="Account B", email="b@example.com", person=True),
            NotionUser(id="c-person-id", name="Carol", email="carol@example.com", person=True),
            NotionUser(id="b0t00000-0000-4000-8000-000000000001", name="Harness-Scaffold", person=False),
        ]
        assert stand_in.calls == [("GET", "/v1/users"), ("GET", "/v1/users")]
        assert stand_in.bodies == [{}, {}]

    def test_users_follow_the_cursor_only_when_asked_for_more(
        self, client: NotionClient, stand_in: NotionStandIn
    ) -> None:
        async def first_user() -> None:
            users = client.users("find an account")

            assert (await anext(users)).id == "account-a"
            assert len(stand_in.calls) == 1

        asyncio.run(first_user())

    def test_a_user_without_an_id_is_skipped(self, client: NotionClient, stand_in: NotionStandIn) -> None:
        stand_in.users = [{"object": "user", "name": "Nameless"}, {"object": "user", "id": "u1"}]

        assert self._users(client) == [NotionUser(id="u1")]
