from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.release.manifest.exception import (
    SEInvalidReleaseManifestException,
    SEReleaseManifestInvalidBuild,
    SEReleaseManifestInvalidDelivers,
    SEReleaseManifestInvalidLater,
    SEReleaseManifestInvalidRelease,
    SEReleaseManifestInvalidSpecChecksum,
    SEReleaseManifestOverlap,
    SEReleaseManifestUnknownSpecId,
)
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest


def a_manifest_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "release": "2026.1",
        "build": "build-42",
        "spec-checksum": ("a" * 64),
        "delivers": ["UC-F8-02", "BR-F8-03"],
        "later": {"UC-F8-03": "2026.2"},
    }
    data.update(changes)
    return data


def a_manifest(**changes: JsonValue) -> ReleaseManifest:
    return ReleaseManifest.model_validate(a_manifest_data(**changes))


class TestReleaseManifest:
    def test_defaults(self) -> None:
        manifest = ReleaseManifest.model_validate(
            {"release": "2026.1", "build": "build-42", "spec-checksum": ("a" * 64), "delivers": ["UC-F8-02"]}
        )
        assert manifest.later == {}

    @pytest.mark.parametrize("key", ["release", "build", "spec-checksum", "delivers"])
    def test_a_missing_required_key_is_located_at_its_kebab_case_key(self, key: str) -> None:
        data = a_manifest_data()
        del data[key]
        with pytest.raises(ValidationError) as caught:
            ReleaseManifest.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (key,)

    def test_full_valid_construction(self) -> None:
        manifest = ReleaseManifest(
            release="2026.1",
            build="build-42",
            spec_checksum=("a" * 64),
            delivers=["UC-F8-02", "BR-F8-03"],
            later={"UC-F8-03": "2026.2"},
        )
        assert manifest.release == "2026.1"
        assert manifest.build == "build-42"
        assert manifest.spec_checksum == ("a" * 64)
        assert manifest.delivers == ["UC-F8-02", "BR-F8-03"]
        assert manifest.later == {"UC-F8-03": "2026.2"}

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("release", SEReleaseManifestInvalidRelease),
            ("build", SEReleaseManifestInvalidBuild),
            ("spec-checksum", SEReleaseManifestInvalidSpecChecksum),
            ("delivers", SEReleaseManifestInvalidDelivers),
        ],
    )
    def test_none_for_a_required_field_raises_its_exception(
        self, field: str, exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception):
            a_manifest(**{field: None})

    def test_none_becomes_the_default(self) -> None:
        assert a_manifest(later=None).later == {}

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("release", "", SEReleaseManifestInvalidRelease),
            ("release", "   ", SEReleaseManifestInvalidRelease),
            ("release", "two words", SEReleaseManifestInvalidRelease),
            ("release", 3, SEReleaseManifestInvalidRelease),
            ("release", True, SEReleaseManifestInvalidRelease),
            ("build", "", SEReleaseManifestInvalidBuild),
            ("build", "two words", SEReleaseManifestInvalidBuild),
            ("build", 3, SEReleaseManifestInvalidBuild),
            ("spec-checksum", "", SEReleaseManifestInvalidSpecChecksum),
            ("spec-checksum", "abc", SEReleaseManifestInvalidSpecChecksum),
            ("spec-checksum", "A" * 64, SEReleaseManifestInvalidSpecChecksum),
            ("spec-checksum", "g" * 64, SEReleaseManifestInvalidSpecChecksum),
            ("spec-checksum", "a" * 65, SEReleaseManifestInvalidSpecChecksum),
            ("spec-checksum", 3, SEReleaseManifestInvalidSpecChecksum),
            ("delivers", [], SEReleaseManifestInvalidDelivers),
            ("delivers", "UC-F8-02", SEReleaseManifestInvalidDelivers),
            ("delivers", ["not an id"], SEReleaseManifestInvalidDelivers),
            ("delivers", ["UC-F8-02", "UC-F8-02"], SEReleaseManifestInvalidDelivers),
            ("delivers", [3], SEReleaseManifestInvalidDelivers),
            ("delivers", [""], SEReleaseManifestInvalidDelivers),
            ("later", ["UC-F8-03"], SEReleaseManifestInvalidLater),
            ("later", "2026.2", SEReleaseManifestInvalidLater),
            ("later", {"not an id": "2026.2"}, SEReleaseManifestInvalidLater),
            ("later", {"UC-F8-03": ""}, SEReleaseManifestInvalidLater),
            ("later", {"UC-F8-03": "two words"}, SEReleaseManifestInvalidLater),
            ("later", {"UC-F8-03": 2}, SEReleaseManifestInvalidLater),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_manifest(**{field: bad})

    @pytest.mark.parametrize(
        ("field", "bad"),
        [("release", ""), ("build", "two words"), ("spec-checksum", "abc"), ("delivers", []), ("later", ["x"])],
    )
    def test_the_message_of_a_refusal_names_the_kebab_case_key(self, field: str, bad: JsonValue) -> None:
        with pytest.raises(SEInvalidReleaseManifestException) as caught:
            a_manifest(**{field: bad})
        assert field in str(caught.value)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_manifest(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_manifest().release = "2026.2"

    def test_a_key_is_also_read_by_its_field_name(self) -> None:
        data = a_manifest_data()
        data["spec_checksum"] = data.pop("spec-checksum")
        assert ReleaseManifest.model_validate(data).spec_checksum == ("a" * 64)

    def test_a_loaded_manifest_lists_the_delivered_ids_in_the_order_of_the_file(self) -> None:
        ids: List[JsonValue] = ["UC-F8-03", "BR-F8-03", "UC-F8-02", "D21"]
        text = json.dumps(a_manifest_data(delivers=ids, later={}))
        assert ReleaseManifest.model_validate_json(text).delivers == ids

    def test_an_id_both_delivered_and_later_is_refused(self) -> None:
        with pytest.raises(SEReleaseManifestOverlap):
            a_manifest(later={"UC-F8-02": "2026.2"})

    def test_the_overlap_names_the_id(self) -> None:
        with pytest.raises(SEReleaseManifestOverlap) as caught:
            a_manifest(later={"UC-F8-02": "2026.2"})
        assert "UC-F8-02" in str(caught.value)

    def test_known_ids_accept_every_listed_id(self) -> None:
        known = ["UC-F8-02", "BR-F8-03", "UC-F8-03"]
        manifest = ReleaseManifest.model_validate(a_manifest_data(), context={"known-ids": known})
        assert manifest.delivers == ["UC-F8-02", "BR-F8-03"]

    def test_without_a_context_no_id_is_checked(self) -> None:
        assert a_manifest(delivers=["UC-F9-99"], later={"UC-F9-98": "2026.2"}).delivers == ["UC-F9-99"]

    @pytest.mark.parametrize(
        ("changes", "missing"),
        [
            ({"delivers": ["UC-F8-02", "UC-F9-99"]}, "UC-F9-99"),
            ({"later": {"UC-F9-98": "2026.2"}}, "UC-F9-98"),
        ],
    )
    def test_an_absent_id_is_refused_and_named(self, changes: Dict[str, JsonValue], missing: str) -> None:
        known = ["UC-F8-02", "BR-F8-03", "UC-F8-03"]
        with pytest.raises(SEReleaseManifestUnknownSpecId) as caught:
            ReleaseManifest.model_validate(a_manifest_data(**changes), context={"known-ids": known})
        assert missing in str(caught.value)

    def test_each_manifest_exception_derives_from_the_model_base(self) -> None:
        assert issubclass(SEInvalidReleaseManifestException, SEInvalidModelException)
        for exception in (
            SEReleaseManifestInvalidBuild,
            SEReleaseManifestInvalidDelivers,
            SEReleaseManifestInvalidLater,
            SEReleaseManifestInvalidRelease,
            SEReleaseManifestInvalidSpecChecksum,
            SEReleaseManifestOverlap,
            SEReleaseManifestUnknownSpecId,
        ):
            assert issubclass(exception, SEInvalidReleaseManifestException)

    def test_round_trip(self) -> None:
        manifest = a_manifest()
        assert ReleaseManifest.model_validate(manifest.model_dump(by_alias=True)) == manifest
        assert ReleaseManifest.model_validate_json(manifest.model_dump_json(by_alias=True)) == manifest
