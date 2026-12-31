from __future__ import annotations

import asyncio
import logging
import traceback
from typing import Callable, Type

import pytest

from hscaffold.core.credential.store import CredentialStore
from hscaffold.core.exception import SEException
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.extension.adapter.git.gitlab.client.client import GitLabApi
from hscaffold.extension.adapter.pm.linear.client.client import LinearGraphqlClient
from hscaffold.extension.adapter.pm.shortcut.client.client import ShortcutRestClient
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.core.credential.token.token import CredentialToken
from hscaffold.model.extension.adapter.git.exception import SEGitHostUnauthorizedError
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolUnauthorizedError
from hscaffold.model.extension.adapter.pm.linear.answer.viewer.viewer import LinearViewerAnswer
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestUnusableToken:
    UNREACHABLE = "http://127.0.0.1:9"
    TOKEN = "first-part\nsecond-part"

    @pytest.mark.parametrize(
        ("name", "call", "refusal"),
        [
            (
                CredentialName.BITBUCKET,
                lambda store, site: asyncio.run(BitbucketApi("team/shop", site, store).user("check")),
                SEGitHostUnauthorizedError,
            ),
            (
                CredentialName.GITHUB,
                lambda store, site: asyncio.run(
                    GitHubClient(GitConfig(host=GitHost.GITHUB, site=site), store).user("check")
                ),
                SEGitHostUnauthorizedError,
            ),
            (
                CredentialName.GITLAB,
                lambda store, site: asyncio.run(GitLabApi(site, "team/shop", store).get("check", "/user")),
                SEGitHostUnauthorizedError,
            ),
            (
                CredentialName.LINEAR,
                lambda store, site: asyncio.run(
                    LinearGraphqlClient(site, store).execute("check", "Q", "q", {}, LinearViewerAnswer)
                ),
                SEProjectToolUnauthorizedError,
            ),
            (
                CredentialName.SHORTCUT,
                lambda store, site: asyncio.run(ShortcutRestClient(site, store).request("check", "GET", "/member")),
                SEProjectToolUnauthorizedError,
            ),
        ],
    )
    def test_an_adapter_refuses_a_token_with_a_line_break_and_never_quotes_it(
        self,
        name: CredentialName,
        call: Callable[[CredentialStore, str], None],
        refusal: Type[SEException],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        environment = {CredentialToken.variable_of(name): self.TOKEN}
        store = CredentialStore(environment=environment, backend=StandInKeyring(), masks=[])
        with caplog.at_level(logging.DEBUG), pytest.raises(refusal) as raised:
            call(store, self.UNREACHABLE)
        shown = "".join(traceback.format_exception(raised.value)) + caplog.text
        assert f"hscaffold credentials set {name.value}" in shown
        assert "second-part" not in shown
