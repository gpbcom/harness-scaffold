from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Optional, Tuple, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer
from tests.contract.git.host.github.replay.server import GitHubReplay
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab
from tests.extension.adapter.git.account.ci_host import CiHost

CI_VARIABLES = (
    "GITHUB_ACTIONS",
    "GITHUB_ACTOR",
    "GITLAB_CI",
    "GITLAB_USER_LOGIN",
    "BITBUCKET_BUILD_NUMBER",
    "BITBUCKET_STEP_TRIGGERER_UUID",
)


@pytest.fixture(autouse=True)
def clean_ci_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in CI_VARIABLES:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def ci_host() -> Callable[..., CiHost]:
    def build(
        credential: Union[GitAccount, SEGitHostError],
        known: Optional[Dict[str, Union[GitAccount, SEGitHostError]]] = None,
    ) -> CiHost:
        return CiHost(GitConfig.model_validate({"host": "github"}), credential, known)

    return build


@pytest.fixture(params=["github", "gitlab", "bitbucket"])
def automation_host(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Tuple[GitHostAdapter, Dict[str, str], str]]:
    """The adapter whose token belongs to an automation, the CI variables of its host naming ``ana``, its token."""
    token = f"recorded-{request.param}-token"
    cassette = Path(__file__).resolve().parent / "cassette"
    adapter: GitHostAdapter
    if request.param == "github":
        token = "ghp_recorded0000000000000000000000000000"
        monkeypatch.setenv("HSCAFFOLD_GITHUB_TOKEN", token)
        exchanges: List[Dict[str, JsonValue]] = [
            {
                "method": "GET",
                "path": "/api/v3/user",
                "status": 200,
                "headers": {"X-OAuth-Scopes": "repo, workflow"},
                "body": {"login": "ci-bot", "id": 9, "type": "Bot", "name": "CI Bot"},
                "repeat": True,
            },
            {
                "method": "GET",
                "path": "/api/v3/users/ana",
                "status": 200,
                "body": {"login": "ana", "id": 1, "type": "User", "name": "Ana Martin"},
                "repeat": True,
            },
        ]
        replay = GitHubReplay(exchanges)
        replay.listen()
        config = GitConfig.model_validate({"host": "github", "site": replay.site, "repository": "octo/demo"})
        adapter = GitHubAdapter(config, GitCaller.PERSON)
        yield adapter, {"GITHUB_ACTIONS": "true", "GITHUB_ACTOR": "ana"}, token
        replay.close()
    elif request.param == "gitlab":
        monkeypatch.setenv("HSCAFFOLD_GITLAB_TOKEN", token)
        gitlab = RecordedGitLab(cassette / "gitlab-actor.yaml")
        gitlab.start()
        config = GitConfig.model_validate({"host": "gitlab", "site": gitlab.url, "repository": "hscaffold/demo"})
        adapter = GitLabAdapter(config, GitCaller.PERSON)
        yield adapter, {"GITLAB_CI": "true", "GITLAB_USER_LOGIN": "ana"}, token
        gitlab.stop()
    else:
        bitbucket = RecordedBitbucketServer(cassette / "bitbucket-actor.yaml")
        bitbucket.listen()
        monkeypatch.setattr(RecordedBitbucketHost, "SITE_URL", bitbucket.url)
        token = RecordedBitbucketHost.TOKEN
        config = GitConfig.model_validate({"host": "bitbucket", "repository": "acme/demo"})
        adapter = RecordedBitbucketHost(config, GitCaller.PERSON)
        yield adapter, {"BITBUCKET_BUILD_NUMBER": "12", "BITBUCKET_STEP_TRIGGERER_UUID": "{ana-uuid}"}, token
        bitbucket.close()
