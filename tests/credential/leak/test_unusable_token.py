from __future__ import annotations

import logging
import traceback
from typing import Callable, Type

import pytest

from hscaffold.adapter.git.bitbucket.api.api import BitbucketApi
from hscaffold.adapter.git.github.client.client import GitHubClient
from hscaffold.adapter.git.gitlab.api.client import GitLabApi
from hscaffold.adapter.pm.linear.graphql.client import LinearGraphqlClient
from hscaffold.adapter.pm.shortcut.rest.client import ShortcutRestClient
from hscaffold.credential.store import CredentialStore
from hscaffold.exception import SEException
from hscaffold.model.config.git.config import GitConfig
from hscaffold.model.config.git.enums import GitHost
from hscaffold.model.credential.enums import CredentialName
from hscaffold.model.credential.token.token import CredentialToken
from hscaffold.model.git.exception import SEGitHostUnauthorizedError
from hscaffold.model.pm.exception import SEProjectToolUnauthorizedError
from tests.credential.keyring.stand_in_keyring import StandInKeyring


class TestUnusableToken:
    UNREACHABLE = "http://127.0.0.1:9"
    TOKEN = "first-part\nsecond-part"

    @pytest.mark.parametrize(
        ("name", "call", "refusal"),
        [
            (
                CredentialName.BITBUCKET,
                lambda store, site: BitbucketApi("team/shop", site, store).scopes("check"),
                SEGitHostUnauthorizedError,
            ),
            (
                CredentialName.GITHUB,
                lambda store, site: GitHubClient(GitConfig(host=GitHost.GITHUB, site=site), store).user("check"),
                SEGitHostUnauthorizedError,
            ),
            (
                CredentialName.GITLAB,
                lambda store, site: GitLabApi(site, "team/shop", store).get("check", "/user"),
                SEGitHostUnauthorizedError,
            ),
            (
                CredentialName.LINEAR,
                lambda store, site: LinearGraphqlClient(site, store).execute("check", "Q", "q", {}),
                SEProjectToolUnauthorizedError,
            ),
            (
                CredentialName.SHORTCUT,
                lambda store, site: ShortcutRestClient(site, store).request("check", "GET", "/member"),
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
