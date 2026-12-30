from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.module.board.release.artefact.record.enums import ArtefactState
from hscaffold.model.module.board.release.artefact.record.exception import (
    SEReleaseArtefactRecordInvalidAddress,
    SEReleaseArtefactRecordInvalidFile,
    SEReleaseArtefactRecordInvalidKind,
    SEReleaseArtefactRecordInvalidName,
    SEReleaseArtefactRecordInvalidPublishTo,
    SEReleaseArtefactRecordInvalidSha256,
    SEReleaseArtefactRecordInvalidState,
)
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord

SHA256 = "0123456789abcdef" * 4


def a_data() -> Dict[str, JsonValue]:
    return {"name": "demo", "kind": "package", "file": "dist/demo-1.0.0.tar.gz", "sha256": SHA256}


class TestReleaseArtefactRecord:
    def test_defaults(self) -> None:
        record = ReleaseArtefactRecord.model_validate(a_data())

        assert record.name == "demo"
        assert record.kind == ArtefactKind.PACKAGE
        assert record.file == "dist/demo-1.0.0.tar.gz"
        assert record.sha256 == SHA256
        assert record.publish_to is None
        assert record.address is None
        assert record.state == ArtefactState.BUILT

    def test_full_valid_construction(self) -> None:
        record = ReleaseArtefactRecord(
            name="  demo  ",
            kind=ArtefactKind.IMAGE,
            file="  dist/demo.tar  ",
            sha256="  " + SHA256.upper() + "  ",
            publish_to="  registry  ",
            address="  https://example.org/demo.tar  ",
            state=ArtefactState.PUBLISHED,
        )

        assert record.name == "demo"
        assert record.kind == ArtefactKind.IMAGE
        assert record.file == "dist/demo.tar"
        assert record.sha256 == SHA256
        assert record.publish_to == "registry"
        assert record.address == "https://example.org/demo.tar"
        assert record.state == ArtefactState.PUBLISHED

    @pytest.mark.parametrize("key", ["publish-to", "publish_to"])
    def test_the_publication_target_is_read_by_name_and_by_alias(self, key: str) -> None:
        record = ReleaseArtefactRecord.model_validate({**a_data(), key: "registry"})

        assert record.publish_to == "registry"

    @pytest.mark.parametrize("kind", list(ArtefactKind))
    def test_each_kind_is_read_from_its_value(self, kind: ArtefactKind) -> None:
        record = ReleaseArtefactRecord.model_validate({**a_data(), "kind": kind.value})

        assert record.kind == kind

    @pytest.mark.parametrize("state", list(ArtefactState))
    def test_each_state_is_read_from_its_value(self, state: ArtefactState) -> None:
        record = ReleaseArtefactRecord.model_validate({**a_data(), "state": state.value})

        assert record.state == state

    def test_none_becomes_the_default(self) -> None:
        record = ReleaseArtefactRecord.model_validate({**a_data(), "publish-to": None, "address": None, "state": None})

        assert record.publish_to is None
        assert record.address is None
        assert record.state == ArtefactState.BUILT

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SEReleaseArtefactRecordInvalidName),
            ("kind", SEReleaseArtefactRecordInvalidKind),
            ("file", SEReleaseArtefactRecordInvalidFile),
            ("sha256", SEReleaseArtefactRecordInvalidSha256),
        ],
    )
    def test_a_required_field_set_to_none_is_refused(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ReleaseArtefactRecord.model_validate({**a_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SEReleaseArtefactRecordInvalidName),
            ("kind", SEReleaseArtefactRecordInvalidKind),
            ("file", SEReleaseArtefactRecordInvalidFile),
            ("sha256", SEReleaseArtefactRecordInvalidSha256),
        ],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        data = a_data()
        del data[field]

        with pytest.raises(exception):
            ReleaseArtefactRecord.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEReleaseArtefactRecordInvalidName),
            ("name", "   ", SEReleaseArtefactRecordInvalidName),
            ("name", 5, SEReleaseArtefactRecordInvalidName),
            ("name", True, SEReleaseArtefactRecordInvalidName),
            ("kind", "", SEReleaseArtefactRecordInvalidKind),
            ("kind", "Package", SEReleaseArtefactRecordInvalidKind),
            ("kind", "wheel", SEReleaseArtefactRecordInvalidKind),
            ("kind", 5, SEReleaseArtefactRecordInvalidKind),
            ("file", "", SEReleaseArtefactRecordInvalidFile),
            ("file", "   ", SEReleaseArtefactRecordInvalidFile),
            ("file", ".", SEReleaseArtefactRecordInvalidFile),
            ("file", "../x", SEReleaseArtefactRecordInvalidFile),
            ("file", "a/../x", SEReleaseArtefactRecordInvalidFile),
            ("file", "/x", SEReleaseArtefactRecordInvalidFile),
            ("file", "~/x", SEReleaseArtefactRecordInvalidFile),
            ("file", "C:/x", SEReleaseArtefactRecordInvalidFile),
            ("file", "a\\b", SEReleaseArtefactRecordInvalidFile),
            ("file", 5, SEReleaseArtefactRecordInvalidFile),
            ("sha256", "", SEReleaseArtefactRecordInvalidSha256),
            ("sha256", "a" * 63, SEReleaseArtefactRecordInvalidSha256),
            ("sha256", "a" * 65, SEReleaseArtefactRecordInvalidSha256),
            ("sha256", "g" * 64, SEReleaseArtefactRecordInvalidSha256),
            ("sha256", 5, SEReleaseArtefactRecordInvalidSha256),
            ("publish-to", "", SEReleaseArtefactRecordInvalidPublishTo),
            ("publish-to", "   ", SEReleaseArtefactRecordInvalidPublishTo),
            ("publish-to", 5, SEReleaseArtefactRecordInvalidPublishTo),
            ("address", "", SEReleaseArtefactRecordInvalidAddress),
            ("address", "   ", SEReleaseArtefactRecordInvalidAddress),
            ("address", 5, SEReleaseArtefactRecordInvalidAddress),
            ("state", "", SEReleaseArtefactRecordInvalidState),
            ("state", "Built", SEReleaseArtefactRecordInvalidState),
            ("state", "skipped", SEReleaseArtefactRecordInvalidState),
            ("state", 5, SEReleaseArtefactRecordInvalidState),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ReleaseArtefactRecord.model_validate({**a_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReleaseArtefactRecord.model_validate({**a_data(), "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        record = ReleaseArtefactRecord.model_validate(a_data())

        with pytest.raises(ValidationError):
            record.state = ArtefactState.FAILED

    def test_round_trip(self) -> None:
        record = ReleaseArtefactRecord.model_validate(
            {**a_data(), "publish-to": "registry", "address": "https://example.org/demo", "state": "attached"}
        )

        dumped = record.model_dump(by_alias=True)

        assert dumped["publish-to"] == "registry"
        assert "publish_to" in record.model_dump()
        assert ReleaseArtefactRecord.model_validate(dumped) == record
        assert ReleaseArtefactRecord.model_validate(record.model_dump()) == record
        assert ReleaseArtefactRecord.model_validate_json(record.model_dump_json(by_alias=True)) == record
