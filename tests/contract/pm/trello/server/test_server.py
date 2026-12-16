from __future__ import annotations

# Standard library imports
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, Iterator, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.trello.server.server import TrelloStandIn


class TestTrelloStandIn:
    AUTHORIZATION = f'OAuth oauth_consumer_key="{TrelloStandIn.KEY}", oauth_token="{TrelloStandIn.TOKEN}"'

    @pytest.fixture
    def stand_in(self) -> Iterator[TrelloStandIn]:
        server = TrelloStandIn()
        server.listen()
        yield server
        server.close()

    def call(
        self,
        stand_in: TrelloStandIn,
        method: str,
        path: str,
        authorization: Optional[str] = AUTHORIZATION,
    ) -> Tuple[int, str]:
        request = urllib.request.Request(f"{stand_in.url}{path}", method=method, data=b"" if method != "GET" else None)
        if authorization is not None:
            request.add_header("Authorization", authorization)
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.status, response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            return error.code, error.read().decode("utf-8")

    def json_call(self, stand_in: TrelloStandIn, method: str, path: str) -> JsonValue:
        status, body = self.call(stand_in, method, path)
        assert status == 200, body
        return json.loads(body)

    def make_card(self, stand_in: TrelloStandIn, name: str = "T1.01") -> Dict[str, JsonValue]:
        body = self.json_call(stand_in, "POST", f"/cards?idList=list-1&name={name}&desc=text&idLabels=label-1,label-2")
        assert isinstance(body, dict)
        return body

    def test_the_url_points_to_a_local_port_once_listening(self, stand_in: TrelloStandIn) -> None:
        assert stand_in.url.startswith("http://127.0.0.1:")
        assert stand_in.url.endswith("/1")

    def test_closing_twice_or_before_listening_is_safe(self) -> None:
        server = TrelloStandIn()
        server.close()
        server.listen()
        server.close()
        server.close()

    def test_the_first_member_is_the_current_member(self, stand_in: TrelloStandIn) -> None:
        assert self.json_call(stand_in, "GET", "/members/me") == {
            "id": "account-a",
            "fullName": "Account A",
            "username": "accounta",
        }

    @pytest.mark.parametrize("write", [True, False])
    def test_the_token_reports_its_permissions(self, write: bool) -> None:
        server = TrelloStandIn(write=write)
        server.listen()
        try:
            body = self.json_call(server, "GET", f"/tokens/{TrelloStandIn.TOKEN}")
        finally:
            server.close()
        assert body == {
            "id": "token-1",
            "permissions": [{"idModel": "*", "modelType": "Board", "read": True, "write": write}],
        }

    def test_an_unknown_token_is_not_found(self, stand_in: TrelloStandIn) -> None:
        assert self.call(stand_in, "GET", "/tokens/other")[0] == 404

    def test_the_board_is_listed_with_its_url(self, stand_in: TrelloStandIn) -> None:
        assert self.json_call(stand_in, "GET", "/members/me/boards") == [
            {
                "id": "board-1",
                "name": "Harness roadmap",
                "url": "https://trello.com/b/board1/harness-roadmap",
                "closed": False,
            }
        ]

    def test_no_board_is_listed_until_one_is_created_and_it_has_no_list(self) -> None:
        server = TrelloStandIn(board=False)
        server.listen()
        try:
            assert self.json_call(server, "GET", "/members/me/boards") == []
            created = self.json_call(server, "POST", "/boards?name=Mine&defaultLists=false")
            assert created == {
                "id": "board-1",
                "name": "Mine",
                "url": "https://trello.com/b/board1/harness-roadmap",
                "closed": False,
            }
            assert self.json_call(server, "GET", "/boards/board-1/lists") == []
        finally:
            server.close()

    def test_the_lists_are_open_and_in_order(self, stand_in: TrelloStandIn) -> None:
        body = self.json_call(stand_in, "GET", "/boards/board-1/lists?filter=open&fields=name")
        assert isinstance(body, list)
        assert body[0] == {"id": "list-1", "name": "Backlog", "closed": False, "idBoard": "board-1"}
        assert len(body) == 6
        assert body[1] == {"id": "list-2", "name": "Ready", "closed": False, "idBoard": "board-1"}
        assert stand_in.list_names() == list(TrelloStandIn.LISTS)

    def test_custom_lists_replace_the_default_ones(self) -> None:
        server = TrelloStandIn(lists=["One", "Two"])
        assert server.list_names() == ["One", "Two"]

    def test_labels_are_created_and_listed(self, stand_in: TrelloStandIn) -> None:
        assert self.json_call(stand_in, "GET", "/boards/board-1/labels") == []
        created = self.json_call(stand_in, "POST", "/boards/board-1/labels?name=phase-0&color=green")
        assert created == {"id": "label-1", "name": "phase-0", "color": "green", "idBoard": "board-1"}
        assert self.json_call(stand_in, "GET", "/boards/board-1/labels") == [created]

    def test_the_board_members_are_the_two_accounts(self, stand_in: TrelloStandIn) -> None:
        body = self.json_call(stand_in, "GET", "/boards/board-1/members")
        assert body == [
            {"id": "account-a", "fullName": "Account A", "username": "accounta"},
            {"id": "account-b", "fullName": "Account B", "username": "accountb"},
        ]

    def test_a_created_card_has_the_recorded_shape(self, stand_in: TrelloStandIn) -> None:
        assert self.make_card(stand_in) == {
            "id": "card-1",
            "name": "T1.01",
            "desc": "text",
            "idList": "list-1",
            "idBoard": "board-1",
            "closed": False,
            "dueComplete": False,
            "idMembers": [],
            "idLabels": ["label-1", "label-2"],
            "url": "https://trello.com/c/card-1",
        }

    def test_a_card_is_read_back_and_listed(self, stand_in: TrelloStandIn) -> None:
        card = self.make_card(stand_in)
        assert self.json_call(stand_in, "GET", "/cards/card-1?fields=name") == card
        assert self.json_call(stand_in, "GET", "/boards/board-1/cards/all") == [card]
        assert stand_in.card("card-1") == card

    def test_a_card_in_an_unknown_list_is_refused(self, stand_in: TrelloStandIn) -> None:
        status, body = self.call(stand_in, "POST", "/cards?idList=list-99&name=x")
        assert (status, body) == (400, "invalid value for idList")

    def test_an_unknown_card_is_not_found(self, stand_in: TrelloStandIn) -> None:
        assert self.call(stand_in, "GET", "/cards/card-9") == (404, "The requested resource was not found.")

    def test_an_unknown_card_in_the_stand_in_raises_key_error(self, stand_in: TrelloStandIn) -> None:
        with pytest.raises(KeyError):
            stand_in.card("card-9")

    def test_a_card_is_updated_field_by_field(self, stand_in: TrelloStandIn) -> None:
        self.make_card(stand_in)
        body = self.json_call(
            stand_in, "PUT", "/cards/card-1?name=New&desc=d&idList=list-3&idLabels=label-2&dueComplete=true&closed=true"
        )
        assert isinstance(body, dict)
        assert (body["name"], body["desc"], body["idList"], body["idLabels"]) == ("New", "d", "list-3", ["label-2"])
        assert (body["dueComplete"], body["closed"]) == (True, True)
        self.json_call(stand_in, "PUT", "/cards/card-1?closed=false")
        assert stand_in.card("card-1")["closed"] is False
        assert stand_in.card("card-1")["name"] == "New"

    def test_a_move_to_an_unknown_list_is_refused(self, stand_in: TrelloStandIn) -> None:
        self.make_card(stand_in)
        assert self.call(stand_in, "PUT", "/cards/card-1?idList=list-99") == (400, "invalid value for idList")

    def test_a_forbidden_move_is_refused_and_the_card_stays(self, stand_in: TrelloStandIn) -> None:
        self.make_card(stand_in)
        stand_in.forbid_move("Done")
        status, body = self.call(stand_in, "PUT", "/cards/card-1?idList=list-6")
        assert (status, body) == (400, "This move is not allowed by the board's rules.")
        assert stand_in.card("card-1")["idList"] == "list-1"
        assert self.call(stand_in, "PUT", "/cards/card-1?idList=list-2")[0] == 200

    def test_members_are_added_and_removed(self, stand_in: TrelloStandIn) -> None:
        self.make_card(stand_in)
        added = self.json_call(stand_in, "POST", "/cards/card-1/idMembers?value=account-b")
        assert added == [{"id": "account-b", "fullName": "Account B", "username": "accountb"}]
        assert stand_in.card("card-1")["idMembers"] == ["account-b"]
        assert self.json_call(stand_in, "DELETE", "/cards/card-1/idMembers/account-b") == []
        assert stand_in.card("card-1")["idMembers"] == []

    def test_an_unknown_member_is_refused(self, stand_in: TrelloStandIn) -> None:
        self.make_card(stand_in)
        assert self.call(stand_in, "POST", "/cards/card-1/idMembers?value=nobody") == (400, "member not on the board")

    def test_a_label_is_removed_from_a_card(self, stand_in: TrelloStandIn) -> None:
        self.make_card(stand_in)
        assert self.json_call(stand_in, "DELETE", "/cards/card-1/idLabels/label-1") == []
        assert stand_in.card("card-1")["idLabels"] == ["label-2"]

    def test_attachments_are_added_and_listed(self, stand_in: TrelloStandIn) -> None:
        self.make_card(stand_in)
        assert self.json_call(stand_in, "GET", "/cards/card-1/attachments") == []
        created = self.json_call(stand_in, "POST", "/cards/card-1/attachments?url=https://example.test/pr/1&name=PR")
        assert created == {"id": "attachment-1", "name": "PR", "url": "https://example.test/pr/1"}
        assert self.json_call(stand_in, "GET", "/cards/card-1/attachments") == [created]
        assert stand_in.attachments("card-1") == ["https://example.test/pr/1"]

    @pytest.mark.parametrize("authorization", [None, "", 'OAuth oauth_consumer_key="x", oauth_token="y"'])
    def test_a_wrong_or_missing_authorization_gets_401(
        self, stand_in: TrelloStandIn, authorization: Optional[str]
    ) -> None:
        assert self.call(stand_in, "GET", "/members/me", authorization) == (401, "invalid key")

    @pytest.mark.parametrize("query", ["key=abc", "token=abc"])
    def test_a_key_or_token_query_parameter_gets_400(self, stand_in: TrelloStandIn, query: str) -> None:
        status, body = self.call(stand_in, "GET", f"/members/me?{query}")
        assert (status, body) == (400, "Send the key and the token in the Authorization header.")

    def test_rate_limit_answers_429_the_given_number_of_times(self, stand_in: TrelloStandIn) -> None:
        stand_in.rate_limit(2)
        for _ in range(2):
            assert self.call(stand_in, "GET", "/members/me") == (429, "API_TOKEN_LIMIT_EXCEEDED")
        assert self.call(stand_in, "GET", "/members/me")[0] == 200

    def test_a_rate_limited_answer_has_no_retry_after_header(self, stand_in: TrelloStandIn) -> None:
        stand_in.rate_limit(1)
        request = urllib.request.Request(f"{stand_in.url}/members/me", headers={"Authorization": self.AUTHORIZATION})
        with pytest.raises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request, timeout=10)
        assert caught.value.headers.get("Retry-After") is None

    def test_refused_credentials_give_401_to_every_request(self, stand_in: TrelloStandIn) -> None:
        stand_in.refuse_credentials()
        assert self.call(stand_in, "GET", "/members/me") == (401, "invalid token")
        assert self.call(stand_in, "GET", "/boards/board-1/lists") == (401, "invalid token")

    def test_an_unknown_board_or_route_is_not_found(self, stand_in: TrelloStandIn) -> None:
        assert self.call(stand_in, "GET", "/boards/board-9/lists") == (404, "The requested resource was not found.")
        assert self.call(stand_in, "GET", "/nothing") == (404, "Cannot GET /1/nothing")

    def test_no_route_creates_a_list(self, stand_in: TrelloStandIn) -> None:
        assert self.call(stand_in, "POST", "/lists?name=X&idBoard=board-1")[0] == 404
        assert self.call(stand_in, "POST", "/boards/board-1/lists?name=X")[0] == 404
        assert stand_in.list_names() == list(TrelloStandIn.LISTS)

    def test_calls_and_authorizations_record_every_request(self, stand_in: TrelloStandIn) -> None:
        self.call(stand_in, "GET", "/members/me")
        self.call(stand_in, "GET", "/cards/card-1?fields=name", authorization=None)
        calls: List[Tuple[str, str]] = [("GET", "/1/members/me"), ("GET", "/1/cards/card-1?fields=name")]
        assert stand_in.calls == calls
        assert stand_in.authorizations == [self.AUTHORIZATION, ""]

    def test_a_form_body_is_read_like_a_query_string(self, stand_in: TrelloStandIn) -> None:
        data = urllib.parse.urlencode({"idList": "list-1", "name": "T1.01", "desc": "text"}).encode("utf-8")
        request = urllib.request.Request(f"{stand_in.url}/cards", method="POST", data=data)
        request.add_header("Authorization", self.AUTHORIZATION)
        with urllib.request.urlopen(request, timeout=10) as response:
            card = json.loads(response.read().decode("utf-8"))
        assert card["name"] == "T1.01"
        assert card["desc"] == "text"
        assert stand_in.forms[-1] == {"idList": "list-1", "name": "T1.01", "desc": "text"}

    def test_an_address_over_the_limit_gets_414(self, stand_in: TrelloStandIn) -> None:
        status, _body = self.call(
            stand_in, "POST", f"/cards?idList=list-1&desc={'x' * TrelloStandIn.ADDRESS_CHARS_MAX}"
        )
        assert status == 414
