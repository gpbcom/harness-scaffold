from __future__ import annotations

# Standard library imports
import json
from http.server import BaseHTTPRequestHandler
from typing import TYPE_CHECKING, Dict, List, Optional, Tuple, Union
from urllib.parse import parse_qs, urlsplit

# Third-party imports
from pydantic import JsonValue

# First-party imports
if TYPE_CHECKING:
    from tests.contract.pm.trello.server.server import TrelloStandIn


class RecordedApiHandler(BaseHTTPRequestHandler):
    NOT_FOUND = "The requested resource was not found."

    def do_GET(self) -> None:
        self._serve("GET")

    def do_POST(self) -> None:
        self._serve("POST")

    def do_PUT(self) -> None:
        self._serve("PUT")

    def do_DELETE(self) -> None:
        self._serve("DELETE")

    def log_message(self, format: str, *args: str) -> None:
        return None

    def _serve(self, method: str) -> None:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length else ""
        with stand_in.lock:
            stand_in.calls.append((method, self.path))
            stand_in.bodies.append(body)
            stand_in.forms.append({name: values[0] for name, values in parse_qs(body, keep_blank_values=True).items()})
            authorization = self.headers.get("Authorization", "")
            stand_in.authorizations.append(authorization)
            status, payload = self._answer(stand_in, method, authorization, body)
            cut = status == 200 and stand_in.cut_answers > 0
            if cut:
                stand_in.cut_answers -= 1
            page = status == 200 and not cut and stand_in.not_json > 0
            if page:
                stand_in.not_json -= 1
        if page:
            status, payload = 200, "<html>A proxy page.</html>"
        if isinstance(payload, str):
            data, kind = payload.encode("utf-8"), "text/plain"
        else:
            data, kind = json.dumps(payload).encode("utf-8"), "application/json"
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data) + (100 if cut else 0)))
        self.end_headers()
        self.wfile.write(data)
        if cut:
            self.wfile.flush()
            self.close_connection = True

    def _answer(
        self, stand_in: TrelloStandIn, method: str, authorization: str, body: str
    ) -> Tuple[int, Union[str, JsonValue]]:
        if len(self.path) > stand_in.ADDRESS_CHARS_MAX:
            return 414, "Request-URI Too Large"
        if stand_in.rate_limited > 0:
            stand_in.rate_limited -= 1
            return 429, "API_TOKEN_LIMIT_EXCEEDED"
        if stand_in.credentials_refused:
            return 401, "invalid token"
        expected = f'OAuth oauth_consumer_key="{stand_in.KEY}", oauth_token="{stand_in.TOKEN}"'
        if authorization != expected:
            return 401, "invalid key"
        parsed = urlsplit(self.path)
        query = {name: values[0] for name, values in parse_qs(parsed.query, keep_blank_values=True).items()}
        form = parse_qs(body, keep_blank_values=True) if method in ("POST", "PUT") else {}
        query.update({name: values[0] for name, values in form.items()})
        if "key" in query or "token" in query:
            return 400, "Send the key and the token in the Authorization header."
        parts = [part for part in parsed.path.split("/") if part]
        route = self._route(stand_in, method, parts[1:], query) if parts[:1] == ["1"] else None
        if route is None:
            return 404, f"Cannot {method} {parsed.path}"
        return route

    def _member(self, stand_in: TrelloStandIn, member: Tuple[str, str, str]) -> Dict[str, JsonValue]:
        body = stand_in.template("GET /1/members/me")
        body.update({"id": member[0], "fullName": member[1], "username": member[2]})
        return body

    def _route(
        self, stand_in: TrelloStandIn, method: str, rest: List[str], query: Dict[str, str]
    ) -> Optional[Tuple[int, Union[str, JsonValue]]]:
        if method == "GET" and rest == ["members", "me"]:
            return 200, self._member(stand_in, stand_in.MEMBERS[0])
        if method == "GET" and len(rest) == 2 and rest[0] == "tokens":
            if rest[1] != stand_in.TOKEN:
                return 404, self.NOT_FOUND
            body = stand_in.template("GET /1/tokens/{token}")
            permissions = body["permissions"]
            assert isinstance(permissions, list)
            permission = permissions[0]
            assert isinstance(permission, dict)
            permission["write"] = stand_in.write
            return 200, body
        if method == "GET" and rest == ["members", "me", "boards"]:
            if stand_in.board_name is None:
                return 200, []
            board = stand_in.list_template("GET /1/members/me/boards")
            board["name"] = stand_in.board_name
            return 200, [board]
        if method == "POST" and rest == ["boards"]:
            stand_in.board_name = query.get("name", stand_in.BOARD_NAME)
            stand_in.lists.clear()
            body = stand_in.template("POST /1/boards")
            body["name"] = stand_in.board_name
            return 200, body
        if len(rest) >= 3 and rest[0] == "boards":
            return self._board(stand_in, method, rest, query)
        if rest[:1] == ["cards"]:
            return self._card(stand_in, method, rest, query)
        return None

    def _board(
        self, stand_in: TrelloStandIn, method: str, rest: List[str], query: Dict[str, str]
    ) -> Optional[Tuple[int, Union[str, JsonValue]]]:
        if stand_in.board_name is None or rest[1] != "board-1":
            return 404, self.NOT_FOUND
        tail = rest[2:]
        if method == "GET" and tail == ["lists"]:
            return 200, [dict(item) for item in stand_in.lists if not item["closed"]]
        if method == "GET" and tail == ["labels"]:
            return 200, [dict(item) for item in stand_in.labels]
        if method == "POST" and tail == ["labels"]:
            label = stand_in.list_template("GET /1/boards/{id}/labels")
            label.update(
                {
                    "id": f"label-{len(stand_in.labels) + 1}",
                    "name": query.get("name", ""),
                    "color": query.get("color", ""),
                }
            )
            stand_in.labels.append(label)
            return 200, dict(label)
        if method == "GET" and tail == ["members"]:
            return 200, [self._member(stand_in, member) for member in stand_in.MEMBERS]
        if method == "GET" and tail == ["cards", "all"]:
            return 200, [stand_in.card(card_id) for card_id in stand_in.cards]
        return None

    def _list_id(self, stand_in: TrelloStandIn, value: str) -> Optional[str]:
        for item in stand_in.lists:
            if item["id"] == value and not item["closed"]:
                return value
        return None

    def _members_of(self, stand_in: TrelloStandIn, card_id: str) -> List[JsonValue]:
        chosen = stand_in.card_members[card_id]
        return [self._member(stand_in, member) for member in stand_in.MEMBERS if member[0] in chosen]

    def _create(self, stand_in: TrelloStandIn, query: Dict[str, str]) -> Tuple[int, Union[str, JsonValue]]:
        list_id = self._list_id(stand_in, query.get("idList", ""))
        if list_id is None:
            return 400, "invalid value for idList"
        card_id = f"card-{len(stand_in.cards) + 1}"
        card = stand_in.template("GET /1/cards/{id}")
        card.update(
            {
                "id": card_id,
                "name": query.get("name", ""),
                "desc": query.get("desc", ""),
                "idList": list_id,
                "url": f"https://trello.com/c/{card_id}",
            }
        )
        card.pop("idMembers")
        card.pop("idLabels")
        stand_in.cards[card_id] = card
        stand_in.card_members[card_id] = []
        stand_in.card_labels[card_id] = [item for item in query.get("idLabels", "").split(",") if item]
        return 200, stand_in.card(card_id)

    def _card(
        self, stand_in: TrelloStandIn, method: str, rest: List[str], query: Dict[str, str]
    ) -> Optional[Tuple[int, Union[str, JsonValue]]]:
        if rest == ["cards"]:
            return self._create(stand_in, query) if method == "POST" else None
        card_id = rest[1]
        if card_id not in stand_in.cards:
            return 404, self.NOT_FOUND
        tail = rest[2:]
        if not tail and method == "GET":
            return 200, stand_in.card(card_id)
        if not tail and method == "PUT":
            return self._update(stand_in, card_id, query)
        if method == "POST" and tail == ["idMembers"]:
            value = query.get("value", "")
            if value not in [member[0] for member in stand_in.MEMBERS]:
                return 400, "member not on the board"
            if value not in stand_in.card_members[card_id]:
                stand_in.card_members[card_id].append(value)
            return 200, self._members_of(stand_in, card_id)
        if method == "DELETE" and len(tail) == 2 and tail[0] == "idMembers":
            if tail[1] in stand_in.card_members[card_id]:
                stand_in.card_members[card_id].remove(tail[1])
            return 200, self._members_of(stand_in, card_id)
        if method == "DELETE" and len(tail) == 2 and tail[0] == "idLabels":
            if tail[1] in stand_in.card_labels[card_id]:
                stand_in.card_labels[card_id].remove(tail[1])
            return 200, []
        if method == "GET" and tail == ["attachments"]:
            return 200, [dict(item) for item in stand_in.attachment_store.get(card_id, [])]
        if method == "POST" and tail == ["attachments"]:
            total = sum(len(items) for items in stand_in.attachment_store.values())
            attachment = stand_in.list_template("GET /1/cards/{id}/attachments")
            attachment.update(
                {
                    "id": f"attachment-{total + 1}",
                    "url": query.get("url", ""),
                    "name": query.get("name", query.get("url", "")),
                }
            )
            stand_in.attachment_store.setdefault(card_id, []).append(attachment)
            return 200, dict(attachment)
        return None

    def _update(
        self, stand_in: TrelloStandIn, card_id: str, query: Dict[str, str]
    ) -> Tuple[int, Union[str, JsonValue]]:
        card = stand_in.cards[card_id]
        if "idList" in query:
            target = self._list_id(stand_in, query["idList"])
            if target is None:
                return 400, "invalid value for idList"
            names = [str(item["name"]) for item in stand_in.lists if item["id"] == target]
            if names[0] in stand_in.forbidden_lists:
                return 400, "This move is not allowed by the board's rules."
            card["idList"] = target
        for field in ("name", "desc"):
            if field in query:
                card[field] = query[field]
        if "idLabels" in query:
            stand_in.card_labels[card_id] = [item for item in query["idLabels"].split(",") if item]
        for field in ("dueComplete", "closed"):
            if field in query:
                card[field] = query[field] == "true"
        return 200, stand_in.card(card_id)
