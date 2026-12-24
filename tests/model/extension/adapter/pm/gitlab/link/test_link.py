from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.link.exception import (
    SEGitLabIssueLinkInvalidIid,
    SEGitLabIssueLinkInvalidLinkType,
    SEGitLabIssueLinkInvalidProjectId,
    SEGitLabIssueLinkInvalidTitle,
    SEInvalidGitLabIssueLinkException,
)
from hscaffold.model.extension.adapter.pm.gitlab.link.link import GitLabIssueLink

VALID = {"iid": 3, "project-id": 7, "title": "Write the adapter", "link-type": "blocks"}


class TestGitLabIssueLink:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                GitLabIssueLink.model_validate(data)

    @pytest.mark.parametrize("link_type", ["relates_to", "blocks", "is_blocked_by"])
    def test_full_valid_construction(self, link_type: str) -> None:
        link = GitLabIssueLink(iid=3, project_id=7, title=" Write the adapter ", link_type=f" {link_type} ")
        assert link.iid == 3
        assert link.project_id == 7
        assert link.title == "Write the adapter"
        assert link.link_type == link_type

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("iid", SEGitLabIssueLinkInvalidIid),
            ("project-id", SEGitLabIssueLinkInvalidProjectId),
            ("title", SEGitLabIssueLinkInvalidTitle),
            ("link-type", SEGitLabIssueLinkInvalidLinkType),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            GitLabIssueLink.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("iid", True, SEGitLabIssueLinkInvalidIid),
            ("iid", "3", SEGitLabIssueLinkInvalidIid),
            ("iid", 1.5, SEGitLabIssueLinkInvalidIid),
            ("project-id", True, SEGitLabIssueLinkInvalidProjectId),
            ("project-id", "3", SEGitLabIssueLinkInvalidProjectId),
            ("project-id", 1.5, SEGitLabIssueLinkInvalidProjectId),
            ("title", "", SEGitLabIssueLinkInvalidTitle),
            ("title", "   ", SEGitLabIssueLinkInvalidTitle),
            ("title", 3, SEGitLabIssueLinkInvalidTitle),
            ("title", True, SEGitLabIssueLinkInvalidTitle),
            ("link-type", "", SEGitLabIssueLinkInvalidLinkType),
            ("link-type", "   ", SEGitLabIssueLinkInvalidLinkType),
            ("link-type", 3, SEGitLabIssueLinkInvalidLinkType),
            ("link-type", True, SEGitLabIssueLinkInvalidLinkType),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GitLabIssueLink.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGitLabIssueLinkException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidGitLabIssueLinkException, ValidationError)):
            GitLabIssueLink.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        link = GitLabIssueLink.model_validate(VALID)
        assert link.model_dump() == VALID
        assert GitLabIssueLink.model_validate(link.model_dump()) == link
        assert GitLabIssueLink.model_validate_json(link.model_dump_json()) == link

    def test_the_model_is_frozen(self) -> None:
        link = GitLabIssueLink.model_validate(VALID)
        with pytest.raises(ValidationError):
            link.title = "Write the adapter"
