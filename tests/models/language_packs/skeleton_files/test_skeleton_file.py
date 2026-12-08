from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.language_packs.skeleton_files.exceptions import (
    SEInvalidSkeletonFileException,
    SESkeletonFileInvalidKind,
    SESkeletonFileInvalidTargetPath,
    SESkeletonFileInvalidTemplate,
)
from hscaffold.models.language_packs.skeleton_files.skeleton_file import SkeletonFile
from hscaffold.models.managed.enums import ManagedFileKind


class TestSkeletonFile:
    @pytest.fixture
    def values(self) -> Dict[str, Union[str, int, bool, ManagedFileKind, None]]:
        return {"target_path": "src/app/main.py", "template": "main.py.tmpl"}

    def test_defaults(self, values: Dict[str, Union[str, int, bool, ManagedFileKind, None]]) -> None:
        skeleton_file = SkeletonFile.model_validate(values)
        assert skeleton_file.kind is ManagedFileKind.SKELETON

    @pytest.mark.parametrize("missing", ["target_path", "template"])
    def test_a_missing_required_field_is_refused(
        self, values: Dict[str, Union[str, int, bool, ManagedFileKind, None]], missing: str
    ) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            SkeletonFile.model_validate(values)

    def test_full_valid_construction(self) -> None:
        skeleton_file = SkeletonFile.model_validate(
            {"target_path": "  src/app/main.py ", "template": "  main.py.tmpl ", "kind": "skeleton"}
        )
        assert skeleton_file.target_path == "src/app/main.py"
        assert skeleton_file.template == "main.py.tmpl"
        assert skeleton_file.kind is ManagedFileKind.SKELETON

    def test_a_kind_given_as_an_enum_member_is_kept(
        self, values: Dict[str, Union[str, int, bool, ManagedFileKind, None]]
    ) -> None:
        values["kind"] = ManagedFileKind.CI
        assert SkeletonFile.model_validate(values).kind is ManagedFileKind.CI

    def test_none_becomes_the_default(self, values: Dict[str, Union[str, int, bool, ManagedFileKind, None]]) -> None:
        values["kind"] = None
        assert SkeletonFile.model_validate(values).kind is ManagedFileKind.SKELETON

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("target_path", SESkeletonFileInvalidTargetPath),
            ("template", SESkeletonFileInvalidTemplate),
        ],
    )
    def test_none_for_a_required_field_raises_its_own_exception(
        self,
        values: Dict[str, Union[str, int, bool, ManagedFileKind, None]],
        field: str,
        exception: Type[SEInvalidSkeletonFileException],
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            SkeletonFile.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("target_path", True, SESkeletonFileInvalidTargetPath),
            ("target_path", 7, SESkeletonFileInvalidTargetPath),
            ("target_path", "", SESkeletonFileInvalidTargetPath),
            ("target_path", "   ", SESkeletonFileInvalidTargetPath),
            ("target_path", ".", SESkeletonFileInvalidTargetPath),
            ("target_path", "/etc/passwd", SESkeletonFileInvalidTargetPath),
            ("target_path", "../outside.py", SESkeletonFileInvalidTargetPath),
            ("template", True, SESkeletonFileInvalidTemplate),
            ("template", 7, SESkeletonFileInvalidTemplate),
            ("template", "", SESkeletonFileInvalidTemplate),
            ("template", "   ", SESkeletonFileInvalidTemplate),
            ("kind", "unknown-kind", SESkeletonFileInvalidKind),
            ("kind", "", SESkeletonFileInvalidKind),
            ("kind", 3, SESkeletonFileInvalidKind),
            ("kind", True, SESkeletonFileInvalidKind),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Union[str, int, bool, ManagedFileKind, None]],
        field: str,
        value: Union[str, int, bool],
        exception: Type[SEInvalidSkeletonFileException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            SkeletonFile.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, Union[str, int, bool, ManagedFileKind, None]]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            SkeletonFile.model_validate(values)

    def test_round_trip(self, values: Dict[str, Union[str, int, bool, ManagedFileKind, None]]) -> None:
        skeleton_file = SkeletonFile.model_validate(values)
        assert SkeletonFile.model_validate(skeleton_file.model_dump()) == skeleton_file

    def test_the_model_is_frozen(self, values: Dict[str, Union[str, int, bool, ManagedFileKind, None]]) -> None:
        skeleton_file = SkeletonFile.model_validate(values)
        with pytest.raises(ValidationError):
            skeleton_file.template = "other"

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidSkeletonFileException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate],
    )
    def test_every_field_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidSkeletonFileException]
    ) -> None:
        assert isinstance(exception("Invalid field: 'x'.", "Must be valid."), SEInvalidSkeletonFileException)
