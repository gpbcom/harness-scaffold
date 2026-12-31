from __future__ import annotations

# Standard library imports
import asyncio
import json
import logging
import socket
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.exception import SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.gitlab.client.client import GitLabApi
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring
from tests.extension.adapter.git.gitlab.client.conftest import TOKEN

PROJECT = "/projects/hscaffold%2Fdemo"
ACTION = "Run hscaffold credentials set gitlab, or set HSCAFFOLD_GITLAB_TOKEN."


class TestGitLabApi:
    def test_the_base_url_is_the_site_and_the_api_path(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        assert api.api_address == f"{recorded.url}/api/v4"

    def test_the_default_site_is_gitlab_com(self, store: CredentialStore) -> None:
        api = GitLabApi(None, None, store)
        assert api.address == GitLabApi.DEFAULT_SITE == "https://gitlab.com"
        assert api.api_address == "https://gitlab.com/api/v4"

    def test_the_project_path_encodes_the_repository(self, api: GitLabApi) -> None:
        assert api.project_path("read") == PROJECT
        assert api.project_path("read", "/merge_requests") == f"{PROJECT}/merge_requests"

    def test_the_project_path_is_refused_without_a_repository(self, store: CredentialStore) -> None:
        api = GitLabApi(None, None, store)
        with pytest.raises(SEGitHostRefusedError) as raised:
            api.project_path("open", "/merge_requests")
        assert raised.value.adapter_id == "gitlab"
        assert raised.value.operation == "open"
        assert "No git.repository is set." in raised.value.cause
        assert "Set git.repository in harness.yaml, such as group/project." in raised.value.action

    def test_get_reads_the_json_without_a_query(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        assert asyncio.run(api.get("read", PROJECT)) == {"id": 1, "path_with_namespace": "hscaffold/demo"}
        assert recorded.received == ["GET /api/v4/projects/hscaffold%2Fdemo"]

    def test_get_sends_the_query_after_a_question_mark(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        query = {"state": "opened", "target_branch": "develop"}
        assert asyncio.run(api.get("list", f"{PROJECT}/merge_requests", query)) == [{"iid": 5}]
        assert recorded.unmatched == []

    def test_an_empty_query_adds_no_question_mark(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        asyncio.run(api.get("read", PROJECT, {}))
        assert recorded.received == ["GET /api/v4/projects/hscaffold%2Fdemo"]

    def test_post_sends_a_json_body(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        body: Dict[str, JsonValue] = {"title": "Add a thing", "source_branch": "feature/x"}
        assert asyncio.run(api.post("open", f"{PROJECT}/merge_requests", body)) == {"iid": 6, "title": "Add a thing"}
        assert [json.loads(item) for item in recorded.bodies] == [body]

    def test_put_sends_a_json_body(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        body: Dict[str, JsonValue] = {"state_event": "close"}
        assert asyncio.run(api.put("close", f"{PROJECT}/merge_requests/6", body)) == {"iid": 6, "state": "closed"}
        assert [json.loads(item) for item in recorded.bodies] == [body]
        assert recorded.received == ["PUT /api/v4/projects/hscaffold%2Fdemo/merge_requests/6"]

    def test_delete_gives_nothing(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        asyncio.run(api.delete("delete-branch", f"{PROJECT}/repository/branches/old"))
        assert recorded.received == ["DELETE /api/v4/projects/hscaffold%2Fdemo/repository/branches/old"]

    def test_get_all_follows_the_next_page_header(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        pipelines = asyncio.run(api.get_all("list", f"{PROJECT}/pipelines", {"ref": "main"}))
        assert pipelines == [{"id": 1}, {"id": 2}, {"id": 3}]
        assert len(recorded.received) == 2
        assert recorded.unmatched == []

    def test_the_token_is_sent_only_in_the_header(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        asyncio.run(api.get("read", PROJECT))
        asyncio.run(api.post("open", f"{PROJECT}/merge_requests", {"title": "Add a thing"}))
        assert recorded.tokens == [TOKEN, TOKEN]
        assert all(TOKEN not in line for line in recorded.received)

    def test_the_token_is_read_from_the_environment_by_default(
        self, recorded: RecordedGitLab, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_GITLAB_TOKEN", TOKEN)
        asyncio.run(GitLabApi(recorded.url, "hscaffold/demo").get("read", PROJECT))
        assert recorded.tokens == [TOKEN]

    def test_a_rate_limited_call_is_retried_then_succeeds(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        assert asyncio.run(api.get("read", "/limited")) == {"ok": True}
        assert recorded.received == ["GET /api/v4/limited", "GET /api/v4/limited"]

    def test_a_rate_limited_call_fails_after_the_retries(self, api: GitLabApi, recorded: RecordedGitLab) -> None:
        with pytest.raises(SEGitHostRateLimitedError) as raised:
            asyncio.run(api.get("read", "/throttled"))
        assert raised.value.adapter_id == "gitlab"
        assert raised.value.operation == "read"
        assert len(recorded.received) == GitLabApi.RETRIES_MAX + 1

    @pytest.mark.parametrize(
        ("path", "error"),
        [
            ("/failure/404", SEGitHostNotFoundError),
            ("/failure/400", SEGitHostRefusedError),
            ("/failure/403", SEGitHostRefusedError),
            ("/failure/405", SEGitHostRefusedError),
            ("/failure/406", SEGitHostRefusedError),
            ("/failure/409", SEGitHostRefusedError),
            ("/failure/422", SEGitHostRefusedError),
            ("/failure/401", SEGitHostUnauthorizedError),
            ("/failure/scope", SEGitHostUnauthorizedError),
            ("/failure/500", SEGitHostUnreachableError),
            ("/failure/502", SEGitHostUnreachableError),
        ],
    )
    def test_a_status_gives_its_error(self, failing_api: GitLabApi, path: str, error: Type[SEGitHostError]) -> None:
        query = {"secret": "query-value"} if path.endswith("404") else None
        with pytest.raises(error) as raised:
            asyncio.run(failing_api.get("fetch", path, query))
        assert type(raised.value) is error
        assert raised.value.adapter_id == "gitlab"
        assert raised.value.operation == "fetch"

    def test_a_not_found_quotes_the_path_without_its_query(self, failing_api: GitLabApi) -> None:
        with pytest.raises(SEGitHostNotFoundError) as raised:
            asyncio.run(failing_api.get("fetch", "/failure/404", {"secret": "query-value"}))
        assert "/failure/404" in raised.value.cause
        assert "query-value" not in raised.value.cause

    def test_a_401_asks_for_the_credential(self, failing_api: GitLabApi) -> None:
        with pytest.raises(SEGitHostUnauthorizedError) as raised:
            asyncio.run(failing_api.get("fetch", "/failure/401"))
        assert raised.value.action == ACTION

    def test_an_insufficient_scope_names_the_scope(self, failing_api: GitLabApi) -> None:
        with pytest.raises(SEGitHostUnauthorizedError) as raised:
            asyncio.run(failing_api.get("fetch", "/failure/scope"))
        assert "gitlab" in raised.value.cause
        assert "fetch" in raised.value.cause
        assert "read_repository" in raised.value.cause
        assert "read_repository" in raised.value.action

    def test_an_insufficient_scope_defaults_to_api(self, failing_api: GitLabApi) -> None:
        with pytest.raises(SEGitHostUnauthorizedError) as raised:
            asyncio.run(failing_api.get("fetch", "/failure/scope-default"))
        assert "api" in raised.value.cause
        assert "api" in raised.value.action

    @pytest.mark.parametrize(
        ("path", "reason"),
        [
            ("/failure/400", "Bad branch name"),
            ("/failure/409", "Branch already exists"),
            ("/failure/list", "source branch is invalid"),
            ("/failure/dict", "cannot merge"),
            ("/failure/error", "title is missing"),
            ("/failure/bare", "409"),
        ],
    )
    def test_a_refusal_quotes_the_reason_of_the_host(self, failing_api: GitLabApi, path: str, reason: str) -> None:
        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(failing_api.get("fetch", path))
        assert reason in raised.value.cause

    def test_a_server_error_names_the_site_and_the_operation(
        self, failing_api: GitLabApi, failing: RecordedGitLab
    ) -> None:
        with pytest.raises(SEGitHostUnreachableError) as raised:
            asyncio.run(failing_api.get("fetch", "/failure/500"))
        assert failing.url in raised.value.cause
        assert "fetch" in raised.value.cause

    def test_an_unreachable_site_gives_unreachable(self, store: CredentialStore) -> None:
        with socket.socket() as closed:
            closed.bind(("127.0.0.1", 0))
            port = closed.getsockname()[1]
        api = GitLabApi(f"http://127.0.0.1:{port}", "hscaffold/demo", store)
        with pytest.raises(SEGitHostUnreachableError) as raised:
            asyncio.run(api.get("read", PROJECT))
        assert raised.value.adapter_id == "gitlab"
        assert raised.value.operation == "read"
        assert f"http://127.0.0.1:{port}" in raised.value.cause

    def test_a_missing_token_gives_unauthorized(self, recorded: RecordedGitLab) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring())
        api = GitLabApi(recorded.url, "hscaffold/demo", store)
        with pytest.raises(SEGitHostUnauthorizedError) as raised:
            asyncio.run(api.get("read", PROJECT))
        assert raised.value.adapter_id == "gitlab"
        assert raised.value.operation == "read"
        assert "gitlab" in raised.value.cause
        assert "HSCAFFOLD_GITLAB_TOKEN" in raised.value.cause
        assert raised.value.action == ACTION
        assert isinstance(raised.value.__cause__, SECredentialMissingError)
        assert recorded.received == []

    def test_a_failing_keyring_gives_unauthorized(self, recorded: RecordedGitLab) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(failing=True))
        api = GitLabApi(recorded.url, "hscaffold/demo", store)
        with pytest.raises(SEGitHostUnauthorizedError) as raised:
            asyncio.run(api.get("read", PROJECT))
        assert "HSCAFFOLD_GITLAB_TOKEN" in raised.value.cause
        assert raised.value.__cause__ is not None

    @pytest.mark.parametrize(
        "path", ["/failure/401", "/failure/scope", "/failure/404", "/failure/500", "/failure/bare"]
    )
    def test_the_token_never_appears_in_an_error_or_a_log(
        self, failing_api: GitLabApi, caplog: pytest.LogCaptureFixture, path: str
    ) -> None:
        caplog.set_level(logging.DEBUG)
        with pytest.raises(SEGitHostError) as raised:
            asyncio.run(failing_api.get("fetch", path))
        assert TOKEN not in str(raised.value)
        assert TOKEN not in repr(raised.value)
        assert TOKEN not in caplog.text
        assert TOKEN not in repr(failing_api)

    def test_the_token_never_appears_in_the_repr_of_the_client(self, api: GitLabApi) -> None:
        asyncio.run(api.get("read", PROJECT))
        assert TOKEN not in repr(api)
        assert TOKEN not in str(api)

    def test_the_class_variables(self) -> None:
        assert GitLabApi.ADAPTER_ID == "gitlab"
        assert GitLabApi.API_PATH == "/api/v4"
        assert GitLabApi.TOKEN_HEADER == "PRIVATE-TOKEN"
        assert GitLabApi.PAGE_SIZE_ITEMS == 100
        assert GitLabApi.RETRIES_MAX == 3
