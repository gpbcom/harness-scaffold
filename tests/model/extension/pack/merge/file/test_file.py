from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.exception import (
    SEMergeableFileInvalidCommand,
    SEMergeableFileInvalidKind,
    SEMergeableFileInvalidPattern,
    SEMergeableFileListWithCommand,
)
from hscaffold.model.extension.pack.merge.file.file import MergeableFile


class TestMergeableFile:
    def test_defaults(self) -> None:
        mergeable = MergeableFile(pattern="pyproject.toml", kind=MergeKind.LIST)

        assert mergeable.pattern == "pyproject.toml"
        assert mergeable.kind == MergeKind.LIST
        assert mergeable.command is None

    def test_full_valid_construction(self) -> None:
        mergeable = MergeableFile.model_validate(
            {"pattern": "  .graphify/*  ", "kind": "generated", "command": "  install  "}
        )

        assert mergeable.pattern == ".graphify/*"
        assert mergeable.kind == MergeKind.GENERATED
        assert mergeable.command == "install"

    def test_none_becomes_the_default(self) -> None:
        mergeable = MergeableFile.model_validate({"pattern": "uv.lock", "kind": "generated", "command": None})

        assert mergeable.command is None

    def test_a_generated_file_may_have_no_command(self) -> None:
        assert MergeableFile(pattern="uv.lock", kind=MergeKind.GENERATED).command is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pattern", "", SEMergeableFileInvalidPattern),
            ("pattern", "   ", SEMergeableFileInvalidPattern),
            ("pattern", 5, SEMergeableFileInvalidPattern),
            ("pattern", True, SEMergeableFileInvalidPattern),
            ("kind", "enormous", SEMergeableFileInvalidKind),
            ("kind", "", SEMergeableFileInvalidKind),
            ("kind", 5, SEMergeableFileInvalidKind),
            ("kind", True, SEMergeableFileInvalidKind),
            ("command", "", SEMergeableFileInvalidCommand),
            ("command", "   ", SEMergeableFileInvalidCommand),
            ("command", 5, SEMergeableFileInvalidCommand),
            ("command", True, SEMergeableFileInvalidCommand),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"pattern": "uv.lock", "kind": "generated"}
        data[field] = value

        with pytest.raises(exception):
            MergeableFile.model_validate(data)

    def test_a_list_file_naming_a_command_is_refused(self) -> None:
        with pytest.raises(SEMergeableFileListWithCommand):
            MergeableFile.model_validate({"pattern": "requirements.txt", "kind": "list", "command": "install"})

    def test_a_kind_member_is_accepted(self) -> None:
        mergeable = MergeableFile(pattern="uv.lock", kind=MergeKind.GENERATED, command="install")

        assert mergeable.kind == MergeKind.GENERATED

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            MergeableFile.model_validate({"pattern": "uv.lock", "kind": "generated", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        mergeable = MergeableFile(pattern="uv.lock", kind=MergeKind.GENERATED)

        with pytest.raises(ValidationError):
            mergeable.pattern = "other"

    def test_round_trip(self) -> None:
        mergeable = MergeableFile(pattern="uv.lock", kind=MergeKind.GENERATED, command="install")

        assert MergeableFile.model_validate(mergeable.model_dump()) == mergeable
        assert MergeableFile.model_validate_json(mergeable.model_dump_json()) == mergeable
