from __future__ import annotations

from pathlib import Path
from typing import List, Type

import pytest

import hscaffold.extension.adapter.pm.github.client.query as query_package
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.addition.addition import AddAssigneesAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.removal.removal import RemoveAssigneesAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.closure.closure import CloseIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.creation.creation import CreateIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.subissue.subissue import AddSubIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.update.update import UpdateIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.creation.creation import CreateLabelAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.removal.removal import RemoveLabelsAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.creation.creation import CreateProjectAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.item.item import AddProjectItemAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.status.status import SetStatusAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.issue.issue import IssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.project.item.item import ProjectItemsAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.project.project import ProjectsAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.backlog.backlog import RepositoryIssuesAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.repository import RepositoryAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.user.user import UserAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.viewer.viewer import ViewerAnswer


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
    ANSWERS: List[Type[GitHubAnswer]] = [
        AddAssigneesAnswer,
        AddProjectItemAnswer,
        AddSubIssueAnswer,
        CloseIssueAnswer,
        CreateIssueAnswer,
        CreateLabelAnswer,
        CreateProjectAnswer,
        IssueAnswer,
        ProjectItemsAnswer,
        ProjectsAnswer,
        RemoveAssigneesAnswer,
        RemoveLabelsAnswer,
        RepositoryAnswer,
        RepositoryIssuesAnswer,
        SetStatusAnswer,
        UpdateIssueAnswer,
        UserAnswer,
        ViewerAnswer,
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

    def test_every_document_has_one_answer_model(self) -> None:
        documents = [answer.DOCUMENT for answer in self.ANSWERS]

        assert sorted(documents) == GitHubApiClient(*self.ADDRESSES).names()
        assert len(set(documents)) == len(documents)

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
