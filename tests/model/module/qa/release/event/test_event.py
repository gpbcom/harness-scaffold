from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.release.event.event import ReleaseEvent
from hscaffold.model.module.qa.release.event.exception import (
    SEInvalidReleaseEventException,
    SEReleaseEventInvalidBuild,
    SEReleaseEventInvalidManifest,
    SEReleaseEventInvalidRelease,
    SEReleaseEventInvalidTarget,
)


def an_event_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "release": "2026.1",
        "build": "build-42",
        "manifest": "docs/releases/2026.1.yaml",
        "target": "https://test.example.com",
    }
    data.update(changes)
    return data


def an_event(**changes: JsonValue) -> ReleaseEvent:
    return ReleaseEvent.model_validate(an_event_data(**changes))


class TestReleaseEvent:
    def test_defaults(self) -> None:
        event = ReleaseEvent.model_validate(
            {"release": "2026.1", "build": "build-42", "manifest": "docs/releases/2026.1.yaml"}
        )
        assert event.target is None

    @pytest.mark.parametrize("key", ["release", "build", "manifest"])
    def test_a_missing_required_key_is_located_at_its_key(self, key: str) -> None:
        data = an_event_data()
        del data[key]
        with pytest.raises(ValidationError) as caught:
            ReleaseEvent.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (key,)

    def test_full_valid_construction(self) -> None:
        event = ReleaseEvent(
            release="2026.1",
            build="build-42",
            manifest="docs/releases/2026.1.yaml",
            target="https://test.example.com",
        )
        assert event.release == "2026.1"
        assert event.build == "build-42"
        assert event.manifest == "docs/releases/2026.1.yaml"
        assert event.target == "https://test.example.com"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("release", SEReleaseEventInvalidRelease),
            ("build", SEReleaseEventInvalidBuild),
            ("manifest", SEReleaseEventInvalidManifest),
        ],
    )
    def test_none_for_a_required_field_raises_its_exception(
        self, field: str, exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception):
            an_event(**{field: None})

    def test_none_becomes_the_default(self) -> None:
        assert an_event(target=None).target is None

    def test_the_address_may_be_left_out(self) -> None:
        data = an_event_data()
        del data["target"]
        assert ReleaseEvent.model_validate(data).target is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("release", "", SEReleaseEventInvalidRelease),
            ("release", "two words", SEReleaseEventInvalidRelease),
            ("release", 3, SEReleaseEventInvalidRelease),
            ("build", "", SEReleaseEventInvalidBuild),
            ("build", "two words", SEReleaseEventInvalidBuild),
            ("build", 3, SEReleaseEventInvalidBuild),
            ("manifest", "", SEReleaseEventInvalidManifest),
            ("manifest", "   ", SEReleaseEventInvalidManifest),
            ("manifest", 3, SEReleaseEventInvalidManifest),
            ("manifest", "a\\b.yaml", SEReleaseEventInvalidManifest),
            ("manifest", "/a/b.yaml", SEReleaseEventInvalidManifest),
            ("manifest", "a/../b.yaml", SEReleaseEventInvalidManifest),
            ("manifest", "a//b.yaml", SEReleaseEventInvalidManifest),
            ("target", "", SEReleaseEventInvalidTarget),
            ("target", "test.example.com", SEReleaseEventInvalidTarget),
            ("target", "ftp://test.example.com", SEReleaseEventInvalidTarget),
            ("target", 3, SEReleaseEventInvalidTarget),
            ("target", "https://test.example.com/a b", SEReleaseEventInvalidTarget),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_event(**{field: bad})

    @pytest.mark.parametrize("field", ["release", "build", "manifest"])
    def test_the_message_of_a_refusal_names_the_key(self, field: str) -> None:
        with pytest.raises(SEInvalidReleaseEventException) as caught:
            an_event(**{field: ""})
        assert field in str(caught.value)

    @pytest.mark.parametrize(
        "target",
        [
            "https://user:s3cret-pass@test.example.com",
            "http://user:s3cret-pass@test.example.com/app",
            "https://user@test.example.com",
        ],
    )
    def test_an_address_with_user_information_is_refused_without_being_quoted(self, target: str) -> None:
        with pytest.raises(SEReleaseEventInvalidTarget) as caught:
            an_event(target=target)
        assert "s3cret-pass" not in str(caught.value)
        assert target not in str(caught.value)
        assert "target" in str(caught.value)

    @pytest.mark.parametrize("target", ["http://localhost:8080", "https://test.example.com/app"])
    def test_an_http_or_https_address_is_accepted(self, target: str) -> None:
        assert an_event(target=target).target == target

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_event(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_event().release = "2026.2"

    def test_each_event_exception_derives_from_the_model_base(self) -> None:
        assert issubclass(SEInvalidReleaseEventException, SEInvalidModelException)
        for exception in (
            SEReleaseEventInvalidBuild,
            SEReleaseEventInvalidManifest,
            SEReleaseEventInvalidRelease,
            SEReleaseEventInvalidTarget,
        ):
            assert issubclass(exception, SEInvalidReleaseEventException)

    def test_round_trip(self) -> None:
        event = an_event()
        assert ReleaseEvent.model_validate(event.model_dump(by_alias=True)) == event
        assert ReleaseEvent.model_validate_json(event.model_dump_json(by_alias=True)) == event
