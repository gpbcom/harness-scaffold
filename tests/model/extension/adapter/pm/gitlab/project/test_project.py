from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.project.exception import (
    SEGitLabProjectInvalidId,
    SEGitLabProjectInvalidNamespaceKind,
    SEGitLabProjectInvalidNamespacePath,
    SEGitLabProjectInvalidPathWithNamespace,
    SEGitLabProjectInvalidWebUrl,
    SEInvalidGitLabProjectException,
)
from hscaffold.model.extension.adapter.pm.gitlab.project.project import GitLabProject

VALID = {
    "id": 7,
    "path-with-namespace": "group/app",
    "web-url": "https://gitlab.example.com/group/app",
    "namespace-kind": "group",
    "namespace-path": "group",
}
REQUIRED = ("id", "path-with-namespace", "web-url")


class TestGitLabProject:
    def test_defaults(self) -> None:
        project = GitLabProject.model_validate({key: VALID[key] for key in REQUIRED})
        assert project.namespace_kind is None
        assert project.namespace_path is None
        for missing in REQUIRED:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                GitLabProject.model_validate(data)

    def test_full_valid_construction(self) -> None:
        project = GitLabProject(
            id=1,
            path_with_namespace=" group/app ",
            web_url=" https://gitlab.example.com/group/app ",
            namespace_kind=" group ",
            namespace_path=" group ",
        )
        assert project.id == 1
        assert project.path_with_namespace == "group/app"
        assert project.web_url == "https://gitlab.example.com/group/app"
        assert project.namespace_kind == "group"
        assert project.namespace_path == "group"

    def test_none_becomes_the_default(self) -> None:
        project = GitLabProject.model_validate({**VALID, "namespace-kind": None, "namespace-path": None})
        assert project.namespace_kind is None
        assert project.namespace_path is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SEGitLabProjectInvalidId),
            ("path-with-namespace", SEGitLabProjectInvalidPathWithNamespace),
            ("web-url", SEGitLabProjectInvalidWebUrl),
        ],
    )
    def test_a_required_field_that_is_none_is_refused(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            GitLabProject.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 0, SEGitLabProjectInvalidId),
            ("id", -1, SEGitLabProjectInvalidId),
            ("id", True, SEGitLabProjectInvalidId),
            ("id", "7", SEGitLabProjectInvalidId),
            ("id", 1.5, SEGitLabProjectInvalidId),
            ("path-with-namespace", "", SEGitLabProjectInvalidPathWithNamespace),
            ("path-with-namespace", "   ", SEGitLabProjectInvalidPathWithNamespace),
            ("path-with-namespace", 3, SEGitLabProjectInvalidPathWithNamespace),
            ("path-with-namespace", True, SEGitLabProjectInvalidPathWithNamespace),
            ("web-url", "", SEGitLabProjectInvalidWebUrl),
            ("web-url", "   ", SEGitLabProjectInvalidWebUrl),
            ("web-url", 3, SEGitLabProjectInvalidWebUrl),
            ("web-url", True, SEGitLabProjectInvalidWebUrl),
            ("namespace-kind", "", SEGitLabProjectInvalidNamespaceKind),
            ("namespace-kind", "   ", SEGitLabProjectInvalidNamespaceKind),
            ("namespace-kind", 3, SEGitLabProjectInvalidNamespaceKind),
            ("namespace-kind", True, SEGitLabProjectInvalidNamespaceKind),
            ("namespace-path", "", SEGitLabProjectInvalidNamespacePath),
            ("namespace-path", "   ", SEGitLabProjectInvalidNamespacePath),
            ("namespace-path", 3, SEGitLabProjectInvalidNamespacePath),
            ("namespace-path", True, SEGitLabProjectInvalidNamespacePath),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GitLabProject.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGitLabProjectException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidGitLabProjectException, ValidationError)):
            GitLabProject.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        project = GitLabProject.model_validate(VALID)
        assert project.model_dump() == VALID
        assert GitLabProject.model_validate(project.model_dump()) == project
        assert GitLabProject.model_validate_json(project.model_dump_json()) == project

    def test_the_model_is_frozen(self) -> None:
        project = GitLabProject.model_validate(VALID)
        with pytest.raises(ValidationError):
            project.web_url = "https://gitlab.example.com/group/app"
