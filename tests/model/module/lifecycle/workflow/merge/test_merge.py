from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.merge.merge import PackMerge
from hscaffold.model.module.lifecycle.workflow.merge.exception import (
    SEExtensionMergeInvalidVersion,
    SEInvalidExtensionMergeException,
)
from hscaffold.model.module.lifecycle.workflow.merge.merge import ExtensionMerge

Values = Dict[str, Union[str, PackExtension, PackMerge]]


class TestExtensionMerge:
    @pytest.fixture
    def values(self) -> Values:
        extension = PackExtension.model_validate(
            {
                "name": "team",
                "version": "1.0.0",
                "engine": ">=0.4",
                "extends": "default@>=1.0,<2",
                "base": "1.0.0",
                "changes": [{"operation": "remove", "key": "explain"}],
            }
        )
        merge = PackMerge.model_validate(
            {
                "items": [{"key": "plan", "fields": {"kind": "run-agent"}, "origin": "default"}],
                "overlaps": [{"key": "explain", "setting": "*"}],
            }
        )
        return {"extension": extension, "version": "1.1.0", "merge": merge}

    def test_defaults(self) -> None:
        required = {name for name, field in ExtensionMerge.model_fields.items() if field.is_required()}
        assert required == {"extension", "version", "merge"}

    def test_full_valid_construction(self, values: Values) -> None:
        merged = ExtensionMerge.model_validate({**values, "version": " 1.1.0 "})
        assert merged.extension == values["extension"]
        assert merged.version == "1.1.0"
        assert merged.merge == values["merge"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("extension", ValidationError),
            ("version", SEExtensionMergeInvalidVersion),
            ("merge", ValidationError),
        ],
    )
    def test_none_becomes_the_default(self, values: Values, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ExtensionMerge.model_validate({**values, field: None})

    @pytest.mark.parametrize("value", ["", "   ", 7, 1.1, True])
    def test_rejects_bad_values(self, values: Values, value: Union[str, int, float]) -> None:
        with pytest.raises(SEExtensionMergeInvalidVersion) as caught:
            ExtensionMerge.model_validate({**values, "version": value})
        assert caught.value.cause == f"Invalid version: {value!r}."
        assert caught.value.action.startswith("Must be")

    def test_rejects_unknown_keys(self, values: Values) -> None:
        with pytest.raises(ValidationError):
            ExtensionMerge.model_validate({**values, "colour": "red"})

    def test_round_trip(self, values: Values) -> None:
        merged = ExtensionMerge.model_validate(values)
        assert ExtensionMerge.model_validate(merged.model_dump()) == merged

    def test_the_model_is_frozen(self, values: Values) -> None:
        merged = ExtensionMerge.model_validate(values)
        with pytest.raises(ValidationError):
            merged.version = "2.0.0"

    def test_every_exception_belongs_to_the_invalid_model_family(self) -> None:
        assert issubclass(SEExtensionMergeInvalidVersion, SEInvalidExtensionMergeException)
        assert issubclass(SEInvalidExtensionMergeException, SEInvalidModelException)
