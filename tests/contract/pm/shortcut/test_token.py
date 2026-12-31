from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.shortcut.client.client import ShortcutRestClient
from hscaffold.extension.adapter.pm.shortcut.shortcut import ShortcutAdapter
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigCredential
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolTransitionError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from tests.contract.pm.shortcut.fake.server import ShortcutStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


def _adapter_with(
    store: CredentialStore, stand_in: ShortcutStandIn, project: ProjectManagementConfig
) -> ShortcutAdapter:
    client = ShortcutRestClient(endpoint=stand_in.url, store=store, retry_wait_s=0.0)
    return ShortcutAdapter(project=project, client=client)


class TestShortcutToken:
    def test_every_request_carries_the_token(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        asyncio.run(shortcut_adapter.check_access())
        asyncio.run(shortcut_adapter.list_items())
        assert shortcut_stand_in.tokens
        assert set(shortcut_stand_in.tokens) == {ShortcutStandIn.TOKEN}

    def test_the_token_comes_from_the_keyring_when_the_environment_has_none(
        self, shortcut_stand_in: ShortcutStandIn, shortcut_project: ProjectManagementConfig
    ) -> None:
        keyring = StandInKeyring()
        keyring.entries[(CredentialStore.SERVICE, CredentialName.SHORTCUT.value)] = ShortcutStandIn.TOKEN
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        adapter = _adapter_with(store, shortcut_stand_in, shortcut_project)
        access = asyncio.run(adapter.check_access())
        assert isinstance(access, AccessCheck)
        assert access.account is not None
        assert access.account.id == "member-viewer"
        assert set(shortcut_stand_in.tokens) == {ShortcutStandIn.TOKEN}

    def test_harness_yaml_cannot_hold_a_token(self) -> None:
        with pytest.raises(SEHarnessConfigCredential) as error:
            ProjectManagementConfig.model_validate({"tool": "shortcut", "token": ShortcutStandIn.TOKEN})
        assert "project-management.token" in error.value.cause
        assert ShortcutStandIn.TOKEN not in str(error.value)

    def test_a_missing_token_is_refused_naming_the_variable_and_the_command_and_sends_nothing(
        self, shortcut_stand_in: ShortcutStandIn, shortcut_project: ProjectManagementConfig
    ) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[])
        adapter = _adapter_with(store, shortcut_stand_in, shortcut_project)
        with pytest.raises(SEProjectToolUnauthorizedError) as error:
            asyncio.run(adapter.check_access())
        text = str(error.value)
        assert error.value.adapter_id == "shortcut"
        assert "shortcut" in text
        assert "HSCAFFOLD_SHORTCUT_TOKEN" in text
        assert "hscaffold credentials set shortcut" in text
        assert shortcut_stand_in.requests == []

    def test_a_wrong_token_is_refused_and_never_echoed(
        self, shortcut_stand_in: ShortcutStandIn, shortcut_project: ProjectManagementConfig
    ) -> None:
        wrong = "sc-wrong-token-0000"
        store = CredentialStore(environment={"HSCAFFOLD_SHORTCUT_TOKEN": wrong}, backend=StandInKeyring(), masks=[])
        adapter = _adapter_with(store, shortcut_stand_in, shortcut_project)
        with pytest.raises(SEProjectToolUnauthorizedError) as error:
            asyncio.run(adapter.check_access())
        assert wrong not in str(error.value)

    def test_the_token_is_in_no_log_record_no_answer_and_no_error(
        self,
        shortcut_adapter: ShortcutAdapter,
        shortcut_stand_in: ShortcutStandIn,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        token = ShortcutStandIn.TOKEN
        texts: List[str] = []
        epic = asyncio.run(shortcut_adapter.create_item(BoardItemKind.EPIC, "E1.1", "Epic", "Body", ["epic"], None))
        ticket = asyncio.run(
            shortcut_adapter.create_item(BoardItemKind.TICKET, "T1.01", "Ticket", "Body", ["ticket"], None)
        )
        assert isinstance(epic, BoardItem)
        assert isinstance(ticket, BoardItem)
        assert epic.tool_id is not None
        assert ticket.tool_id is not None
        answers = [
            epic,
            ticket,
            asyncio.run(shortcut_adapter.check_access()),
            asyncio.run(shortcut_adapter.link(LinkKind.PARENT, ticket.tool_id, epic.tool_id)),
            asyncio.run(shortcut_adapter.move_item(ticket.tool_id, TicketState.READY)),
            asyncio.run(shortcut_adapter.file_issue("Broken", "Details", ["bug"], "fp-1", FiledIssueKind.BUG)),
        ]
        account = asyncio.run(shortcut_adapter.find_account("alice"))
        assert account is not None
        answers.append(asyncio.run(shortcut_adapter.assign(ticket.tool_id, account)))
        texts.extend(answer.model_dump_json() for answer in answers if answer is not None)
        shortcut_stand_in.forbid("Ready", "Planned")
        with pytest.raises(SEProjectToolTransitionError) as refusal:
            asyncio.run(shortcut_adapter.move_item(ticket.tool_id, TicketState.PLANNED))
        texts.append(str(refusal.value))
        assert token not in "\n".join(texts)
        assert all(token not in record.getMessage() for record in caplog.records)

    def test_two_rate_limits_are_retried_and_the_call_succeeds(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        shortcut_stand_in.fail_next(429, count=2)
        item = asyncio.run(shortcut_adapter.create_item(BoardItemKind.TICKET, "T1.01", "Ticket", "Body", [], None))
        assert isinstance(item, BoardItem)
        assert item.roadmap_id == "T1.01"

    def test_four_rate_limits_are_refused_as_rate_limited(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        shortcut_stand_in.fail_next(429, count=4)
        with pytest.raises(SEProjectToolRateLimitedError):
            asyncio.run(shortcut_adapter.create_item(BoardItemKind.TICKET, "T1.01", "Ticket", "Body", [], None))

    def test_a_refused_call_quotes_the_answer_message(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        shortcut_stand_in.fail_next(400)
        with pytest.raises(SEProjectToolRefusedError) as error:
            asyncio.run(shortcut_adapter.create_item(BoardItemKind.TICKET, "T1.01", "Ticket", "Body", [], None))
        assert "Stand-in failure." in str(error.value)

    def test_a_closed_stand_in_is_unreachable(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        shortcut_stand_in.close()
        with pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(shortcut_adapter.check_access())
