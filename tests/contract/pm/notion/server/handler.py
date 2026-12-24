from __future__ import annotations

# Standard library imports
import json
from http.server import BaseHTTPRequestHandler
from typing import Dict, List, Optional
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

# Third-party imports
from pydantic import JsonValue


class NotionHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self._handle("GET")

    def do_POST(self) -> None:
        self._handle("POST")

    def do_PATCH(self) -> None:
        self._handle("PATCH")

    def log_message(self, format: str, *args: str) -> None:
        return None

    def _handle(self, method: str) -> None:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        parts = urlsplit(self.path)
        stand_in.calls.append((method, parts.path))
        stand_in.headers.append({key: value for key, value in self.headers.items()})
        body = self._body()
        stand_in.bodies.append(body)
        if self.headers.get("Authorization") != f"Bearer {stand_in.TOKEN}":
            self._recorded(401, "unauthorized.json")
            return
        if stand_in.rate_limited > 0:
            stand_in.rate_limited -= 1
            self._recorded(429, "rate-limited.json", {"Retry-After": "0"})
            return
        if stand_in.server_errors > 0:
            stand_in.server_errors -= 1
            self._send(
                503,
                {"object": "error", "status": 503, "code": "service_unavailable", "message": "Notion is unavailable."},
            )
            return
        query = parse_qs(parts.query)
        segments = [segment for segment in parts.path.split("/") if segment]
        database_path = ["v1", "databases", stand_in.DATABASE_ID]
        if method == "GET" and segments == ["v1", "users", "me"]:
            self._send(200, stand_in.bot)
        elif method == "GET" and segments == ["v1", "users"]:
            size = int(query.get("page_size", ["2"])[0])
            self._send(200, self._listing(stand_in.users, query.get("start_cursor", [None])[0], size))
        elif method == "GET" and segments == database_path:
            self._send(200, stand_in.database)
        elif method == "PATCH" and segments == database_path:
            self._patch_database(body)
        elif method == "POST" and segments == [*database_path, "query"]:
            self._query(body)
        elif method == "POST" and segments == ["v1", "pages"]:
            self._create_page(body)
        elif len(segments) == 3 and segments[:2] == ["v1", "pages"] and method in ("GET", "PATCH"):
            self._page(method, segments[2], body)
        else:
            self._recorded(404, "not-found.json")

    def _body(self) -> Dict[str, JsonValue]:
        length = int(self.headers.get("Content-Length", "0"))
        loaded: Dict[str, JsonValue] = json.loads(self.rfile.read(length) or b"{}")
        return loaded

    def _recorded(self, status: int, name: str, headers: Optional[Dict[str, str]] = None) -> None:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        recorded: Dict[str, JsonValue] = json.loads((stand_in.RECORDING / name).read_text(encoding="utf-8"))
        self._send(status, recorded, headers)

    def _send(self, status: int, payload: Dict[str, JsonValue], headers: Optional[Dict[str, str]] = None) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def _listing(self, items: List[Dict[str, JsonValue]], cursor: Optional[str], size: int) -> Dict[str, JsonValue]:
        start = int(cursor) if cursor else 0
        end = start + size
        more = end < len(items)
        results: List[JsonValue] = [dict(item) for item in items[start:end]]
        return {"object": "list", "results": results, "has_more": more, "next_cursor": str(end) if more else None}

    def _list(self, value: JsonValue) -> List[JsonValue]:
        return value if isinstance(value, list) else []

    def _properties(self, container: JsonValue) -> Dict[str, Dict[str, JsonValue]]:
        found: Dict[str, Dict[str, JsonValue]] = {}
        if isinstance(container, dict):
            for key, value in container.items():
                if isinstance(value, dict):
                    found[key] = value
        return found

    def _schema(self) -> Dict[str, Dict[str, JsonValue]]:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        return self._properties(stand_in.database.get("properties"))

    def _patch_database(self, body: Dict[str, JsonValue]) -> None:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        schema = self._schema()
        for name, config in self._properties(body.get("properties")).items():
            if name in schema:
                multi = config.get("multi_select")
                if isinstance(multi, dict) and "options" in multi and schema[name].get("type") == "multi_select":
                    schema[name]["multi_select"] = {"options": multi["options"]}
                continue
            kind = next(iter(config), "rich_text")
            schema[name] = {"id": f"prop{len(schema) + 1:02d}", "name": name, "type": kind, kind: config.get(kind, {})}
        stand_in.database["properties"] = dict(schema)
        self._send(200, stand_in.database)

    def _empty(self, kind: str) -> JsonValue:
        return None if kind in ("status", "select") else []

    def _full(self, page: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        held = self._properties(page.get("properties"))
        complete: Dict[str, JsonValue] = {}
        for name, config in self._schema().items():
            kind = str(config["type"])
            complete[name] = held.get(name) or {"id": config["id"], "type": kind, kind: self._empty(kind)}
        page["properties"] = complete
        return page

    def _normalise(self, name: str, raw: JsonValue) -> Optional[Dict[str, JsonValue]]:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        config = self._schema()[name]
        kind = str(config["type"])
        value = raw.get(kind) if isinstance(raw, dict) else None
        result: JsonValue = None
        if kind == "title":
            text = "".join(
                str(part["text"]["content"]) if isinstance(part["text"], dict) else ""
                for part in (value if isinstance(value, list) else [])
                if isinstance(part, dict) and "text" in part
            )
            result = [{"type": "text", "text": {"content": text}, "plain_text": text}]
        elif kind in ("status", "select"):
            if isinstance(value, dict):
                chosen = value.get("name")
                holder = config.get(kind)
                listed = holder.get("options") if isinstance(holder, dict) else None
                allowed = [option.get("name") for option in self._list(listed) if isinstance(option, dict)]
                if chosen not in allowed:
                    return None
                result = {"name": chosen}
        elif kind == "multi_select":
            result = [{"name": item["name"]} for item in self._list(value) if isinstance(item, dict) and "name" in item]
        elif kind == "people":
            names = {user["id"]: user.get("name") for user in stand_in.users}
            result = []
            for item in value if isinstance(value, list) else []:
                if isinstance(item, dict):
                    person: Dict[str, JsonValue] = {"object": "user", "id": item.get("id")}
                    if item.get("id") in names:
                        person["name"] = names[item.get("id")]
                    result.append(person)
        elif kind == "relation":
            result = [{"id": item["id"]} for item in self._list(value) if isinstance(item, dict) and "id" in item]
        return {"id": config["id"], "type": kind, kind: result}

    def _merge(self, page: Dict[str, JsonValue], body: Dict[str, JsonValue]) -> bool:
        schema = self._schema()
        held = self._properties(page.get("properties"))
        incoming = body.get("properties")
        updates: Dict[str, Dict[str, JsonValue]] = {}
        for name, raw in incoming.items() if isinstance(incoming, dict) else []:
            normalised = self._normalise(name, raw) if name in schema else None
            if normalised is None:
                return False
            updates[name] = normalised
        held.update(updates)
        page["properties"] = dict(held)
        return True

    def _status_name(self, page: Dict[str, JsonValue]) -> Optional[str]:
        for entry in self._properties(page.get("properties")).values():
            if entry.get("type") == "status":
                value = entry.get("status")
                return str(value["name"]) if isinstance(value, dict) else None
        return None

    def _create_page(self, body: Dict[str, JsonValue]) -> None:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        parent = body.get("parent")
        if not isinstance(parent, dict) or parent.get("database_id") != stand_in.DATABASE_ID:
            self._recorded(404, "not-found.json")
            return
        identifier = str(uuid4())
        page: Dict[str, JsonValue] = {
            "object": "page",
            "id": identifier,
            "url": "https://www.notion.so/" + identifier.replace("-", ""),
            "archived": False,
            "parent": {"type": "database_id", "database_id": stand_in.DATABASE_ID},
            "properties": {},
        }
        if not self._merge(page, body):
            self._recorded(400, "validation-error.json")
            return
        stand_in.pages[identifier] = self._full(page)
        self._send(200, page)

    def _page(self, method: str, identifier: str, body: Dict[str, JsonValue]) -> None:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        page = stand_in.pages.get(identifier)
        if page is None:
            self._recorded(404, "not-found.json")
            return
        if method == "PATCH":
            candidate: Dict[str, JsonValue] = {"properties": {}}
            if not self._merge(candidate, body):
                self._recorded(400, "validation-error.json")
                return
            new_status = self._status_name(candidate)
            current = self._status_name(self._full(page))
            if current in stand_in.forbidden_moves and new_status in stand_in.forbidden_moves[current]:
                self._recorded(400, "forbidden-move.json")
                return
            self._merge(page, body)
        self._send(200, self._full(page))

    def _title_text(self, page: Dict[str, JsonValue]) -> str:
        for entry in self._properties(page.get("properties")).values():
            if entry.get("type") == "title":
                parts = entry.get("title")
                return "".join(str(part["plain_text"]) for part in self._list(parts) if isinstance(part, dict))
        return ""

    def _query(self, body: Dict[str, JsonValue]) -> None:
        stand_in = getattr(self.server, "stand_in")  # noqa: B009
        pages = [self._full(page) for page in stand_in.pages.values()]
        criteria = body.get("filter")
        if isinstance(criteria, dict) and isinstance(criteria.get("title"), dict):
            title = criteria["title"]
            assert isinstance(title, dict)
            prefix, inside = title.get("starts_with"), title.get("contains")
            pages = [
                page
                for page in pages
                if (prefix is None or self._title_text(page).startswith(str(prefix)))
                and (inside is None or str(inside) in self._title_text(page))
            ]
        size, cursor = body.get("page_size", 100), body.get("start_cursor")
        self._send(200, self._listing(pages, str(cursor) if cursor else None, int(str(size))))
