from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import List
from urllib.parse import quote

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.gitlab.link.link import GitLabIssueLinks
from hscaffold.extension.adapter.pm.gitlab.reader.reader import GitLabIssueReader
from hscaffold.model.extension.adapter.pm.enums import LinkKind
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError, SEProjectToolUnauthorizedError
from hscaffold.model.extension.adapter.pm.gitlab.epic.epic import GitLabEpic
from hscaffold.model.extension.adapter.pm.gitlab.issue.issue import GitLabIssue
from hscaffold.model.extension.adapter.pm.gitlab.link.link import GitLabIssueLink
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from tests.contract.pm.gitlab.fake.server import GitLabStandIn


class TestGitLabIssueLinks:
    GROUP = "/groups/acme/tools/epics"
    ISSUES = "/projects/acme/tools/demo/issues"

    def _client(self, stand_in: GitLabStandIn, store: CredentialStore) -> GitLabIssueClient:
        return GitLabIssueClient(site=stand_in.url, project=GitLabStandIn.PROJECT, store=store, retry_wait_s=0.0)

    def _links(self, stand_in: GitLabStandIn, store: CredentialStore) -> GitLabIssueLinks:
        return GitLabIssueLinks(self._client(stand_in, store), GitLabIssueReader())

    def _issue(self, client: GitLabIssueClient, title: str) -> GitLabIssue:
        path = "/projects/" + quote(GitLabStandIn.PROJECT, safe="") + "/issues"
        return asyncio.run(client.request("create", "POST", path, GitLabIssue, body={"title": title}))

    def _epics(self, client: GitLabIssueClient) -> List[GitLabEpic]:
        return asyncio.run(client.get_all("read", "/groups/" + quote("acme/tools", safe="") + "/epics", GitLabEpic))

    def _attached(self, stand_in: GitLabStandIn, client: GitLabIssueClient, child: GitLabIssue) -> int:
        total = 0
        for epic in self._epics(client):
            total += stand_in.count("POST", f"{self.GROUP}/{epic.iid}/issues/{child.id}")
        return total

    @pytest.mark.parametrize(
        ("child_title", "parent_title"),
        [("T4.11 GitLab adapter", "E4.2 Project tools"), ("E4.2 Project tools", "P4 Adapters")],
    )
    def test_a_child_goes_in_a_gitlab_epic_of_the_parents_exact_title(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, child_title: str, parent_title: str
    ) -> None:
        links = self._links(gitlab_stand_in, gitlab_store)
        client = self._client(gitlab_stand_in, gitlab_store)
        child = self._issue(client, child_title)
        parent = self._issue(client, parent_title)
        link = asyncio.run(links.parent(str(child.iid), str(parent.iid)))
        assert link == ItemLink(
            kind=LinkKind.PARENT, from_id=str(child.iid), to_id=str(parent.iid), tool_link="epic", exact=True
        )
        assert [body["title"] for body in gitlab_stand_in.bodies("POST", self.GROUP)] == [parent_title]
        assert self._attached(gitlab_stand_in, client, child) == 1

    def test_the_epic_holds_the_marker_of_this_project_on_a_line_of_its_own(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        links = self._links(gitlab_stand_in, gitlab_store)
        client = self._client(gitlab_stand_in, gitlab_store)
        child = self._issue(client, "T4.11 GitLab adapter")
        parent = self._issue(client, "E4.2 Project tools")
        asyncio.run(links.parent(str(child.iid), str(parent.iid)))
        marker = GitLabIssueLinks.EPIC_MARKER.format(project=GitLabStandIn.PROJECT, roadmap_id="E4.2")
        description = str(gitlab_stand_in.bodies("POST", self.GROUP)[0]["description"])
        assert marker in description.splitlines()

    def test_two_tickets_of_one_parent_share_one_gitlab_epic(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        links = self._links(gitlab_stand_in, gitlab_store)
        client = self._client(gitlab_stand_in, gitlab_store)
        first = self._issue(client, "T4.11 GitLab adapter")
        second = self._issue(client, "T4.12 Another adapter")
        parent = self._issue(client, "E4.2 Project tools")
        asyncio.run(links.parent(str(first.iid), str(parent.iid)))
        asyncio.run(links.parent(str(second.iid), str(parent.iid)))
        assert gitlab_stand_in.count("POST", self.GROUP) == 1
        assert self._attached(gitlab_stand_in, client, first) == 1
        assert self._attached(gitlab_stand_in, client, second) == 1

    @pytest.mark.parametrize("new_object", [False, True])
    def test_linking_twice_creates_no_second_epic_and_no_second_attachment(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, new_object: bool
    ) -> None:
        client = self._client(gitlab_stand_in, gitlab_store)
        child = self._issue(client, "T4.11 GitLab adapter")
        parent = self._issue(client, "E4.2 Project tools")
        links = GitLabIssueLinks(client, GitLabIssueReader())
        asyncio.run(links.parent(str(child.iid), str(parent.iid)))
        again = self._links(gitlab_stand_in, gitlab_store) if new_object else links
        link = asyncio.run(again.parent(str(child.iid), str(parent.iid)))
        assert link.exact is True
        assert gitlab_stand_in.count("POST", self.GROUP) == 1
        assert self._attached(gitlab_stand_in, client, child) == 1

    def test_a_group_epic_of_the_same_title_without_the_marker_is_never_used(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        client = self._client(gitlab_stand_in, gitlab_store)
        asyncio.run(
            client.send(
                "create",
                "POST",
                "/groups/" + quote("acme/tools", safe="") + "/epics",
                body={"title": "E4.2 Project tools", "description": "Somebody else's epic."},
            )
        )
        child = self._issue(client, "T4.11 GitLab adapter")
        parent = self._issue(client, "E4.2 Project tools")
        asyncio.run(self._links(gitlab_stand_in, gitlab_store).parent(str(child.iid), str(parent.iid)))
        bodies = gitlab_stand_in.bodies("POST", self.GROUP)
        assert len(bodies) == 2
        assert "hscaffold-epic" in str(bodies[1]["description"])
        assert len(self._epics(client)) == 2

    @pytest.mark.parametrize("namespace", ["without_epics", "in_user_namespace"])
    def test_without_epics_a_parent_is_a_relates_to_link_with_one_warning(
        self,
        gitlab_stand_in: GitLabStandIn,
        gitlab_store: CredentialStore,
        caplog: pytest.LogCaptureFixture,
        namespace: str,
    ) -> None:
        getattr(gitlab_stand_in, namespace)()
        client = self._client(gitlab_stand_in, gitlab_store)
        links = GitLabIssueLinks(client, GitLabIssueReader())
        child = self._issue(client, "T4.11 GitLab adapter")
        parent = self._issue(client, "E4.2 Project tools")
        with caplog.at_level(logging.DEBUG):
            link = asyncio.run(links.parent(str(child.iid), str(parent.iid)))
            asyncio.run(links.parent(str(child.iid), str(parent.iid)))
        assert link.kind == LinkKind.PARENT
        assert link.tool_link == "relates_to"
        assert link.exact is False
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert len(warnings) == 1
        assert "relates_to" in warnings[0].getMessage()
        assert len(asyncio.run(links.of_issue("link", str(child.iid)))) == 1

    def test_in_a_user_namespace_no_request_goes_to_the_groups(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        gitlab_stand_in.in_user_namespace()
        client = self._client(gitlab_stand_in, gitlab_store)
        child = self._issue(client, "T4.11 GitLab adapter")
        parent = self._issue(client, "E4.2 Project tools")
        asyncio.run(self._links(gitlab_stand_in, gitlab_store).parent(str(child.iid), str(parent.iid)))
        assert not [request for request in gitlab_stand_in.requests if "/groups" in str(request)]

    def test_a_blocked_by_link_is_posted_once_from_the_blocked_issue(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        client = self._client(gitlab_stand_in, gitlab_store)
        links = GitLabIssueLinks(client, GitLabIssueReader())
        blocked = self._issue(client, "T4.12 Another adapter")
        blocker = self._issue(client, "T4.11 GitLab adapter")
        link = asyncio.run(links.blocked_by(str(blocked.iid), str(blocker.iid)))
        asyncio.run(links.blocked_by(str(blocked.iid), str(blocker.iid)))
        assert link == ItemLink(
            kind=LinkKind.BLOCKED_BY,
            from_id=str(blocked.iid),
            to_id=str(blocker.iid),
            tool_link="is_blocked_by",
            exact=True,
        )
        path = f"{self.ISSUES}/{blocked.iid}/links"
        assert gitlab_stand_in.bodies("POST", path) == [
            {
                "target_project_id": GitLabStandIn.PROJECT,
                "target_issue_iid": str(blocker.iid),
                "link_type": "is_blocked_by",
            }
        ]

    def test_without_blocking_a_blocked_by_link_is_a_relates_to_link_with_a_warning(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, caplog: pytest.LogCaptureFixture
    ) -> None:
        gitlab_stand_in.without_blocking()
        client = self._client(gitlab_stand_in, gitlab_store)
        links = GitLabIssueLinks(client, GitLabIssueReader())
        blocked = self._issue(client, "T4.12 Another adapter")
        blocker = self._issue(client, "T4.11 GitLab adapter")
        with caplog.at_level(logging.DEBUG):
            link = asyncio.run(links.blocked_by(str(blocked.iid), str(blocker.iid)))
        assert link.kind == LinkKind.BLOCKED_BY
        assert link.tool_link == "relates_to"
        assert link.exact is False
        assert [record.levelno for record in caplog.records].count(logging.WARNING) == 1

    @pytest.mark.parametrize("method", ["parent", "blocked_by"])
    def test_an_issue_gitlab_does_not_have_is_refused_not_degraded(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, method: str
    ) -> None:
        client = self._client(gitlab_stand_in, gitlab_store)
        links = GitLabIssueLinks(client, GitLabIssueReader())
        known = self._issue(client, "E4.2 Project tools")
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(getattr(links, method)("9999", str(known.iid)))

    def test_a_refused_token_is_raised_as_unauthorised(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        client = self._client(gitlab_stand_in, gitlab_store)
        links = GitLabIssueLinks(client, GitLabIssueReader())
        blocked = self._issue(client, "T4.12 Another adapter")
        blocker = self._issue(client, "T4.11 GitLab adapter")
        gitlab_stand_in.fail_next(401)
        with pytest.raises(SEProjectToolUnauthorizedError):
            asyncio.run(links.blocked_by(str(blocked.iid), str(blocker.iid)))

    def test_of_issue_returns_the_links_of_an_issue(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore
    ) -> None:
        client = self._client(gitlab_stand_in, gitlab_store)
        links = GitLabIssueLinks(client, GitLabIssueReader())
        blocked = self._issue(client, "T4.12 Another adapter")
        blocker = self._issue(client, "T4.11 GitLab adapter")
        asyncio.run(links.blocked_by(str(blocked.iid), str(blocker.iid)))
        found = asyncio.run(links.of_issue("link", str(blocked.iid)))
        assert found == [
            GitLabIssueLink(
                iid=blocker.iid,
                project_id=blocker.project_id,
                title="T4.11 GitLab adapter",
                link_type="is_blocked_by",
            )
        ]

    def test_of_issue_skips_an_entry_that_is_not_a_link_with_a_warning(
        self, gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore, caplog: pytest.LogCaptureFixture
    ) -> None:
        client = self._client(gitlab_stand_in, gitlab_store)
        links = GitLabIssueLinks(client, GitLabIssueReader())
        blocked = self._issue(client, "T4.12 Another adapter")
        broken = self._issue(client, "T4.10 Jira adapter")
        blocker = self._issue(client, "T4.11 GitLab adapter")
        asyncio.run(links.blocked_by(str(blocked.iid), str(broken.iid)))
        asyncio.run(links.blocked_by(str(blocked.iid), str(blocker.iid)))
        for issue in gitlab_stand_in.workspace.issues:
            if issue["iid"] == broken.iid:
                issue["title"] = ""
        with caplog.at_level(logging.DEBUG):
            found = asyncio.run(links.of_issue("link", str(blocked.iid)))
        assert [entry.iid for entry in found] == [blocker.iid]
        assert [record.levelno for record in caplog.records].count(logging.WARNING) == 1
