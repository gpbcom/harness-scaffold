from __future__ import annotations

from pathlib import Path

import pytest

import hscaffold.extension.adapter.pm.github.client.query as query_package
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError


class TestGitHubApiClientDocuments:
    ADDRESSES = ("https://127.0.0.1:9/graphql", "https://127.0.0.1:9")
    OPERATIONS = [
        "AddAssignees",
        "AddProjectItem",
        "AddSubIssue",
        "CloseIssue",
        "CreateIssue",
        "CreateLabel",
        "CreateProject",
        "Issue",
        "ProjectItems",
        "Projects",
        "RemoveAssignees",
        "RemoveLabels",
        "Repository",
        "RepositoryIssues",
        "SetStatus",
        "UpdateIssue",
        "User",
        "Viewer",
    ]
    MUTATIONS = {
        "AddAssignees",
        "AddProjectItem",
        "AddSubIssue",
        "CloseIssue",
        "CreateIssue",
        "CreateLabel",
        "CreateProject",
        "RemoveAssignees",
        "RemoveLabels",
        "SetStatus",
        "UpdateIssue",
    }

    def test_the_names_are_the_eighteen_operations_sorted(self) -> None:
        assert GitHubApiClient(*self.ADDRESSES).names() == sorted(self.OPERATIONS)
        assert len(self.OPERATIONS) == 18

    @pytest.mark.parametrize("name", OPERATIONS)
    def test_each_document_declares_its_operation(self, name: str) -> None:
        keyword = "mutation" if name in self.MUTATIONS else "query"

        assert f"{keyword} {name}" in GitHubApiClient(*self.ADDRESSES).document(name)

    def test_create_project_reads_the_create_project_file(self) -> None:
        client = GitHubApiClient(*self.ADDRESSES)
        folder = Path(query_package.__file__).parent

        expected = (folder / "create-project.graphql").read_text(encoding="utf-8")

        assert client.document("CreateProject") == expected

    def test_an_unknown_name_is_refused(self) -> None:
        with pytest.raises(SEProjectToolRefusedError):
            GitHubApiClient(*self.ADDRESSES).document("Nonsense")

    def test_a_client_reads_the_files_of_its_own_folder(self, tmp_path: Path) -> None:
        (tmp_path / "my-query.graphql").write_text("query MyQuery { viewer { id } }", encoding="utf-8")
        client = GitHubApiClient(*self.ADDRESSES, folder=tmp_path)

        assert client.names() == ["MyQuery"]
        assert client.document("MyQuery") == "query MyQuery { viewer { id } }"
