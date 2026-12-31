from __future__ import annotations

# Standard library imports
import ast
import inspect
from pathlib import Path
from typing import Callable, List

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.enums import PmCapability
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.pm.gitlab.fake.server import GitLabStandIn


class TestGitLabIssueAdapter:
    FOLDER = Path(__file__).resolve().parents[5] / "src" / "hscaffold" / "extension" / "adapter" / "pm" / "gitlab"
    ALLOWED = (
        "hscaffold.extension.adapter.pm.assignee",
        "hscaffold.extension.adapter.pm.tool",
        "hscaffold.extension.adapter.http",
    )

    def _project(self, site: str) -> ProjectManagementConfig:
        return ProjectManagementConfig(tool=ProjectManagementTool.GITLAB, site=site, project=GitLabStandIn.PROJECT)

    def test_the_adapter_declares_its_id_and_name(self) -> None:
        assert GitLabIssueAdapter.ID == "gitlab"
        assert GitLabIssueAdapter.DISPLAY_NAME == "GitLab issues and boards"

    def test_the_adapter_declares_the_six_capabilities(self) -> None:
        expected = frozenset(
            {
                PmCapability.ASSIGNEES,
                PmCapability.BLOCKED_BY_LINKS,
                PmCapability.LABELS,
                PmCapability.MILESTONES,
                PmCapability.PARENT_LINKS,
                PmCapability.TRANSITIONS,
            }
        )

        assert expected == GitLabIssueAdapter.CAPABILITIES

    def test_the_adapter_declares_its_scopes_marker_and_self_link(self) -> None:
        assert GitLabIssueAdapter.TOKEN_SCOPES == {"board": ("api",), "epics": ("api",), "issues": ("api",)}
        assert GitLabIssueAdapter.FINGERPRINT_MARKER == "<!-- hscaffold-fingerprint: {fingerprint} -->"
        assert GitLabIssueAdapter.SELF_LINK == "none"

    def test_the_adapter_speaks_version_two_with_every_tool_call_a_coroutine(self) -> None:
        synchronous = {"describe", "board_url"}
        operations = [*ProjectToolAdapter.OPERATIONS, "assignee", "comment", "comments"]
        calling = [name for name in operations if name not in synchronous]

        assert GitLabIssueAdapter.INTERFACE_VERSION == "2"
        assert [name for name in calling if not inspect.iscoroutinefunction(getattr(GitLabIssueAdapter, name))] == []
        assert [name for name in synchronous if inspect.iscoroutinefunction(getattr(GitLabIssueAdapter, name))] == []

    def test_describe_needs_no_network(self) -> None:
        description = GitLabIssueAdapter().describe()

        assert description.tool_id == "gitlab"
        assert description.interface_version == "2"
        assert set(description.capabilities) == set(GitLabIssueAdapter.CAPABILITIES)

    def test_the_constructor_makes_no_call_and_reads_no_credential(self, gitlab_stand_in: GitLabStandIn) -> None:
        adapter = GitLabIssueAdapter(project=self._project(gitlab_stand_in.url))

        assert adapter.ID == "gitlab"
        assert gitlab_stand_in.requests == []

    def test_the_constructor_keeps_the_client_it_is_given(self, gitlab_stand_in: GitLabStandIn) -> None:
        client = GitLabIssueAdapter(project=self._project(gitlab_stand_in.url)).client

        assert GitLabIssueAdapter(client=client).client is client

    def test_the_constructor_builds_a_client_on_the_site_and_project(self, gitlab_stand_in: GitLabStandIn) -> None:
        adapter = GitLabIssueAdapter(project=self._project(gitlab_stand_in.url))

        assert type(adapter.client).__name__ == "GitLabIssueClient"
        held = [str(value) for value in vars(adapter.client).values()]
        assert gitlab_stand_in.url in held
        assert GitLabStandIn.PROJECT in held

    def test_the_constructor_builds_a_client_on_gitlab_com_with_no_site(self) -> None:
        adapter = GitLabIssueAdapter(
            project=ProjectManagementConfig(tool=ProjectManagementTool.GITLAB, project=GitLabStandIn.PROJECT)
        )

        held = [str(value) for value in vars(adapter.client).values()]
        assert any(value.startswith("https://gitlab.com") for value in held)

    def test_the_board_url_is_none_with_no_project_and_makes_no_call(self, gitlab_stand_in: GitLabStandIn) -> None:
        adapter = GitLabIssueAdapter(
            project=ProjectManagementConfig(tool=ProjectManagementTool.GITLAB, site=gitlab_stand_in.url)
        )

        assert adapter.board_url() is None
        assert gitlab_stand_in.requests == []

    def test_the_registry_gives_the_issue_adapter_for_gitlab_in_the_project_tools(self) -> None:
        registry = Registry(contracts=[ProjectToolAdapter.CONTRACT])

        assert registry.get(RegistryKind.PM_TOOL, "gitlab") is GitLabIssueAdapter

    def test_the_registry_still_gives_the_git_host_adapter_for_gitlab_in_the_git_hosts(self) -> None:
        registry = Registry(contracts=[GitHostAdapter.CONTRACT])

        assert registry.get(RegistryKind.GIT_HOST, "gitlab") is GitLabAdapter

    def test_the_lookup_gives_a_gitlab_issue_adapter_for_a_gitlab_project(
        self, harness_config_for: Callable[[str], HarnessConfig]
    ) -> None:
        config = harness_config_for("gitlab")

        adapter = AdapterLookup().project_tool(config)

        assert isinstance(adapter, GitLabIssueAdapter)
        assert adapter.project == config.project_management

    def test_no_module_of_the_folder_imports_another_adapter(self) -> None:
        files = sorted(self.FOLDER.rglob("*.py"))
        modules: List[str] = []
        for file in files:
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    modules.append(node.module)
                elif isinstance(node, ast.Import):
                    modules.extend(alias.name for alias in node.names)
        others = [
            module
            for module in modules
            if module.startswith("hscaffold.extension.adapter.")
            and not module.startswith("hscaffold.extension.adapter.pm.gitlab")
            and not module.startswith(self.ALLOWED)
        ]

        assert files != []
        assert others == []
