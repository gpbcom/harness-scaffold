from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.pack.snapshot.exception import (
    SEInvalidRulePackSnapshotException,
    SERulePackSnapshotInvalidContent,
    SERulePackSnapshotInvalidPath,
)
from hscaffold.model.module.rule.pack.snapshot.snapshot import RulePackSnapshot


class TestRulePackSnapshot:
    def test_defaults(self) -> None:
        snapshot = RulePackSnapshot(path=Path("harness.yaml"))

        assert snapshot.content is None

    def test_full_valid_construction(self) -> None:
        snapshot = RulePackSnapshot.model_validate({"path": "  rules/index.md  ", "content": b"  data\r\n\xff\x00 "})

        assert snapshot.path == Path("rules/index.md")
        assert snapshot.content == b"  data\r\n\xff\x00 "

    def test_an_empty_file_is_not_an_absent_one(self) -> None:
        assert RulePackSnapshot(path=Path("empty.md"), content=b"").content == b""

    def test_none_becomes_the_default(self) -> None:
        assert RulePackSnapshot(path=Path("harness.yaml"), content=None).content is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", None, SERulePackSnapshotInvalidPath),
            ("path", "", SERulePackSnapshotInvalidPath),
            ("path", "   ", SERulePackSnapshotInvalidPath),
            ("path", 5, SERulePackSnapshotInvalidPath),
            ("path", True, SERulePackSnapshotInvalidPath),
            ("path", b"harness.yaml", SERulePackSnapshotInvalidPath),
            ("content", "data", SERulePackSnapshotInvalidContent),
            ("content", "", SERulePackSnapshotInvalidContent),
            ("content", 5, SERulePackSnapshotInvalidContent),
            ("content", True, SERulePackSnapshotInvalidContent),
            ("content", [1, 2], SERulePackSnapshotInvalidContent),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: Union[JsonValue, bytes], exception: Type[Exception]) -> None:
        data: Dict[str, Union[JsonValue, bytes]] = {"path": "harness.yaml", "content": b"data"}
        data[field] = value

        with pytest.raises(exception):
            RulePackSnapshot.model_validate(data)

    def test_a_snapshot_without_a_path_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            RulePackSnapshot.model_validate({"content": b"data"})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RulePackSnapshot.model_validate({"path": "harness.yaml", "colour": "red"})

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        snapshot = RulePackSnapshot(path=Path("harness.yaml"))

        with pytest.raises(ValidationError):
            snapshot.content = b"other"

    @pytest.mark.parametrize("exception", [SERulePackSnapshotInvalidContent, SERulePackSnapshotInvalidPath])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRulePackSnapshotException)
        assert issubclass(SEInvalidRulePackSnapshotException, SEInvalidModelException)

    @pytest.mark.parametrize("content", [None, b"data\xff"])
    def test_round_trip(self, content: bytes) -> None:
        snapshot = RulePackSnapshot(path=Path("rules/index.md"), content=content)

        assert RulePackSnapshot.model_validate(snapshot.model_dump()) == snapshot
