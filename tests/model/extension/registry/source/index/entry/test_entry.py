from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.index.entry.entry import PackIndexEntry
from hscaffold.model.extension.registry.source.index.entry.exception import (
    SEInvalidPackIndexEntryException,
    SEPackIndexEntryInvalidHomepage,
    SEPackIndexEntryInvalidKind,
    SEPackIndexEntryInvalidLicence,
    SEPackIndexEntryInvalidName,
    SEPackIndexEntryInvalidOwner,
    SEPackIndexEntryInvalidSource,
    SEPackIndexEntryInvalidWithdrawn,
)
from hscaffold.model.extension.registry.source.licence.exception import SEPackLicenceInvalidText

Values = Dict[str, Union[str, int, bool, PackKind, None]]


class TestPackIndexEntry:
    @pytest.fixture
    def values(self) -> Values:
        return {
            "name": "strict-typing",
            "kind": "rule",
            "source": "https://example.com/team/packs.git",
            "owner": "platform-team",
        }

    def test_defaults(self, values: Values) -> None:
        entry = PackIndexEntry.model_validate(values)
        assert entry.licence is None
        assert entry.homepage is None
        assert entry.withdrawn is None
        assert entry.is_withdrawn is False

    def test_full_valid_construction(self) -> None:
        entry = PackIndexEntry.model_validate(
            {
                "name": " ci-flow ",
                "kind": "workflow",
                "source": " git@host:team/x.git ",
                "owner": " Ada ",
                "licence": " MIT OR Apache-2.0 ",
                "homepage": " https://example.org/ci-flow ",
                "withdrawn": " Superseded by ci-flow-two. ",
            }
        )
        assert entry.name == "ci-flow"
        assert entry.kind is PackKind.WORKFLOW
        assert entry.source == "git@host:team/x.git"
        assert entry.owner == "Ada"
        assert entry.licence == "MIT OR Apache-2.0"
        assert entry.homepage == "https://example.org/ci-flow"
        assert entry.withdrawn == "Superseded by ci-flow-two."

    def test_a_kind_given_as_an_enum_member_is_kept(self, values: Values) -> None:
        values["kind"] = PackKind.AGENT
        assert PackIndexEntry.model_validate(values).kind is PackKind.AGENT

    @pytest.mark.parametrize("field", ["licence", "homepage", "withdrawn"])
    def test_none_becomes_the_default(self, values: Values, field: str) -> None:
        values[field] = None
        assert getattr(PackIndexEntry.model_validate(values), field) is None

    @pytest.mark.parametrize("missing", ["name", "kind", "source", "owner"])
    def test_a_missing_required_field_is_refused(self, values: Values, missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            PackIndexEntry.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEPackIndexEntryInvalidName),
            ("name", "Upper", SEPackIndexEntryInvalidName),
            ("name", "snake_case", SEPackIndexEntryInvalidName),
            ("name", "-lead", SEPackIndexEntryInvalidName),
            ("name", "two--dashes", SEPackIndexEntryInvalidName),
            ("name", 7, SEPackIndexEntryInvalidName),
            ("name", None, SEPackIndexEntryInvalidName),
            ("kind", "unknown", SEPackIndexEntryInvalidKind),
            ("kind", "", SEPackIndexEntryInvalidKind),
            ("kind", 3, SEPackIndexEntryInvalidKind),
            ("kind", None, SEPackIndexEntryInvalidKind),
            ("source", "", SEPackIndexEntryInvalidSource),
            ("source", "   ", SEPackIndexEntryInvalidSource),
            ("source", "https://host/a b", SEPackIndexEntryInvalidSource),
            ("source", 7, SEPackIndexEntryInvalidSource),
            ("source", None, SEPackIndexEntryInvalidSource),
            ("owner", "", SEPackIndexEntryInvalidOwner),
            ("owner", "   ", SEPackIndexEntryInvalidOwner),
            ("owner", 7, SEPackIndexEntryInvalidOwner),
            ("owner", None, SEPackIndexEntryInvalidOwner),
            ("licence", "", SEPackIndexEntryInvalidLicence),
            ("licence", "proprietary", SEPackIndexEntryInvalidLicence),
            ("licence", "not stated", SEPackIndexEntryInvalidLicence),
            ("licence", "proprietary https://user:pw@example.org/terms", SEPackIndexEntryInvalidLicence),
            ("licence", 7, SEPackIndexEntryInvalidLicence),
            ("homepage", "", SEPackIndexEntryInvalidHomepage),
            ("homepage", "ftp://example.org", SEPackIndexEntryInvalidHomepage),
            ("homepage", "https://user@example.org", SEPackIndexEntryInvalidHomepage),
            ("homepage", 7, SEPackIndexEntryInvalidHomepage),
            ("withdrawn", "", SEPackIndexEntryInvalidWithdrawn),
            ("withdrawn", "   ", SEPackIndexEntryInvalidWithdrawn),
            ("withdrawn", True, SEPackIndexEntryInvalidWithdrawn),
            ("withdrawn", 7, SEPackIndexEntryInvalidWithdrawn),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, bool, None],
        exception: Type[SEInvalidPackIndexEntryException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PackIndexEntry.model_validate(values)

    def test_a_refused_licence_keeps_the_licence_error_as_its_cause(self, values: Values) -> None:
        values["licence"] = "proprietary"
        with pytest.raises(SEPackIndexEntryInvalidLicence) as caught:
            PackIndexEntry.model_validate(values)
        assert isinstance(caught.value.__cause__, SEPackLicenceInvalidText)

    def test_a_proprietary_licence_with_its_terms_is_kept(self, values: Values) -> None:
        values["licence"] = "proprietary https://example.org/terms"
        assert PackIndexEntry.model_validate(values).licence == "proprietary https://example.org/terms"

    @pytest.mark.parametrize(
        ("source", "secrets"),
        [
            ("https://alice:token@host/x", ["alice", "token"]),
            ("https://sekrettoken@host/x", ["sekrettoken"]),
            ("http://user:hunter2@host/x", ["hunter2"]),
            ("ssh://gitman:hunter2@host/x", ["gitman", "hunter2"]),
        ],
    )
    def test_a_source_holding_a_credential_is_refused_without_quoting_it(
        self, values: Values, source: str, secrets: List[str]
    ) -> None:
        values["source"] = source
        with pytest.raises(SEPackIndexEntryInvalidSource) as caught:
            PackIndexEntry.model_validate(values)
        for secret in secrets:
            assert secret not in str(caught.value)

    @pytest.mark.parametrize(
        "source",
        ["ssh://git@host/x", "git@host:team/x.git", "file:///srv/packs/x.git", "/srv/packs/x.git"],
    )
    def test_a_source_without_a_credential_is_accepted(self, values: Values, source: str) -> None:
        values["source"] = source
        assert PackIndexEntry.model_validate(values).source == source

    def test_a_withdrawn_entry_keeps_its_reason(self, values: Values) -> None:
        values["withdrawn"] = "It leaks a token."
        entry = PackIndexEntry.model_validate(values)
        assert entry.withdrawn == "It leaks a token."
        assert entry.is_withdrawn is True

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PackIndexEntry.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        values.update(licence="MIT", homepage="https://example.org", withdrawn="Retired.")
        entry = PackIndexEntry.model_validate(values)
        assert PackIndexEntry.model_validate(entry.model_dump()) == entry

    def test_the_model_is_frozen(self, values: Values) -> None:
        entry = PackIndexEntry.model_validate(values)
        with pytest.raises(ValidationError):
            entry.name = "other"

    @pytest.mark.parametrize(
        "exception",
        [
            SEPackIndexEntryInvalidHomepage,
            SEPackIndexEntryInvalidKind,
            SEPackIndexEntryInvalidLicence,
            SEPackIndexEntryInvalidName,
            SEPackIndexEntryInvalidOwner,
            SEPackIndexEntryInvalidSource,
            SEPackIndexEntryInvalidWithdrawn,
        ],
    )
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidPackIndexEntryException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackIndexEntryException)
        assert isinstance(error, SEInvalidModelException)
        assert error.exit_code == ExitCode.USAGE
