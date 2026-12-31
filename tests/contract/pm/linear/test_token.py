from __future__ import annotations

import asyncio
import logging
from typing import List

import pytest

from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.linear.client.client import LinearGraphqlClient
from hscaffold.extension.adapter.pm.linear.linear import LinearAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.linear.fake.server import LinearStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestLinearToken:
    def _adapter(
        self,
        stand_in: LinearStandIn,
        mapping: ColumnMapping,
        store: CredentialStore,
    ) -> LinearAdapter:
        return LinearAdapter(
            project=ProjectManagementConfig.model_validate({"tool": "linear", "project": "ENG"}),
            mapping=mapping,
            client=LinearGraphqlClient(endpoint=stand_in.url, store=store, retry_wait_s=0.0),
        )

    def _create(self, adapter: LinearAdapter, roadmap_id: str = "T0.01") -> str:
        item = asyncio.run(
            adapter.create_item(BoardItemKind.TICKET, roadmap_id, f"{roadmap_id} A ticket", "Body", [], None)
        )
        assert item.tool_id is not None
        return item.tool_id

    def test_a_missing_token_is_refused_naming_the_variable_and_the_command(
        self, linear_stand_in: LinearStandIn, column_mapping: ColumnMapping
    ) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
        adapter = self._adapter(linear_stand_in, column_mapping, store)

        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            self._create(adapter)

        message = str(caught.value)
        assert "linear" in message
        assert "HSCAFFOLD_LINEAR_TOKEN" in message
        assert "hscaffold credentials set linear" in message
        assert linear_stand_in.requests == []

    def test_the_token_is_read_from_the_environment(
        self, linear_stand_in: LinearStandIn, column_mapping: ColumnMapping
    ) -> None:
        store = CredentialStore(
            environment={"HSCAFFOLD_LINEAR_TOKEN": LinearStandIn.TOKEN}, backend=StandInKeyring(), masks=[]
        )

        check = asyncio.run(self._adapter(linear_stand_in, column_mapping, store).check_access())

        assert check is not None
        assert any(LinearStandIn.TOKEN in authorization for authorization in linear_stand_in.authorizations)

    def test_the_token_is_read_from_the_keyring(
        self, linear_stand_in: LinearStandIn, column_mapping: ColumnMapping
    ) -> None:
        keyring = StandInKeyring()
        keyring.entries[("hscaffold", "linear")] = LinearStandIn.TOKEN
        store = CredentialStore(environment={}, backend=keyring, masks=[])

        check = asyncio.run(self._adapter(linear_stand_in, column_mapping, store).check_access())

        assert check is not None
        assert any(LinearStandIn.TOKEN in authorization for authorization in linear_stand_in.authorizations)

    def test_the_token_is_not_taken_from_the_project_configuration(
        self, linear_stand_in: LinearStandIn, column_mapping: ColumnMapping
    ) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
        adapter = self._adapter(linear_stand_in, column_mapping, store)

        with pytest.raises(SEProjectToolUnauthorizedError):
            asyncio.run(adapter.check_access())

        assert not linear_stand_in.authorizations

    def test_an_authentication_error_is_refused_as_unauthorised(
        self, linear_stand_in: LinearStandIn, linear_adapter: LinearAdapter
    ) -> None:
        linear_stand_in.fail_next(401, "AUTHENTICATION_ERROR")

        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            asyncio.run(linear_adapter.check_access())

        assert LinearStandIn.TOKEN not in str(caught.value)

    def test_a_rate_limited_call_is_retried_and_succeeds(
        self, linear_stand_in: LinearStandIn, linear_adapter: LinearAdapter
    ) -> None:
        linear_stand_in.fail_next(400, "RATELIMITED", 2)

        item_id = self._create(linear_adapter)

        assert item_id

    def test_a_call_still_rate_limited_after_the_retries_is_refused(
        self, linear_stand_in: LinearStandIn, linear_adapter: LinearAdapter
    ) -> None:
        linear_stand_in.fail_next(429, None, 10)

        with pytest.raises(SEProjectToolRateLimitedError) as caught:
            asyncio.run(linear_adapter.check_access())

        assert LinearStandIn.TOKEN not in str(caught.value)

    def test_a_closed_stand_in_is_unreachable_naming_the_operation(
        self, linear_stand_in: LinearStandIn, linear_adapter: LinearAdapter
    ) -> None:
        linear_stand_in.close()

        with pytest.raises(SEProjectToolUnreachableError) as caught:
            asyncio.run(linear_adapter.check_access())

        assert "check_access" in str(caught.value)
        assert LinearStandIn.TOKEN not in str(caught.value)

    def test_an_error_quoting_the_token_shows_it_masked(
        self, linear_stand_in: LinearStandIn, linear_adapter: LinearAdapter
    ) -> None:
        linear_stand_in.fail_next(400, LinearStandIn.TOKEN)

        with pytest.raises(SEProjectToolRefusedError) as caught:
            asyncio.run(linear_adapter.check_access())

        assert LinearStandIn.TOKEN not in str(caught.value)

    def test_the_token_is_in_no_answer_log_line_or_error_of_a_full_run(
        self,
        linear_stand_in: LinearStandIn,
        linear_adapter: LinearAdapter,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        answers: List[str] = []
        errors: List[str] = []
        first = self._create(linear_adapter, "T0.01")
        second = self._create(linear_adapter, "T0.02")
        account = ToolAccount(id="account-a", display_name="Account A")

        for answer in (
            asyncio.run(linear_adapter.check_access()),
            asyncio.run(linear_adapter.ensure_project()),
            asyncio.run(linear_adapter.link(LinkKind.PARENT, second, first)),
            asyncio.run(linear_adapter.link(LinkKind.BLOCKED_BY, second, first)),
            asyncio.run(linear_adapter.move_item(first, TicketState.READY)),
            asyncio.run(linear_adapter.assign(first, account)),
            asyncio.run(linear_adapter.read_item(first)),
            asyncio.run(linear_adapter.file_issue("A bug", "Body", [], "fingerprint-1", FiledIssueKind.BUG)),
        ):
            answers.append(str(answer))
            answers.append(answer.model_dump_json())
        for item in asyncio.run(linear_adapter.list_items()):
            answers.append(str(item))
            answers.append(item.model_dump_json())
        linear_stand_in.fail_next(401, "AUTHENTICATION_ERROR")
        with pytest.raises(SEProjectToolUnauthorizedError) as unauthorised:
            asyncio.run(linear_adapter.read_item(first))
        errors.append(str(unauthorised.value))
        linear_stand_in.fail_next(429, None, 10)
        with pytest.raises(SEProjectToolRateLimitedError) as limited:
            asyncio.run(linear_adapter.read_item(first))
        errors.append(str(limited.value))
        lines = [record.getMessage() for record in caplog.records]
        lines.extend(str(record.exc_info) for record in caplog.records if record.exc_info)

        assert LinearStandIn.TOKEN in "".join(linear_stand_in.authorizations)
        for text in [*answers, *errors, *lines]:
            assert LinearStandIn.TOKEN not in text
