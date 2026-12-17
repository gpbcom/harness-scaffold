from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.extension.adapter.git.pipeline.file.exception import (
    SEPipelineFileInvalidKind,
    SEPipelineFileInvalidPath,
    SEPipelineFileInvalidTemplate,
)
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile


class TestPipelineFile:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"path": ".github/workflows/ci.yml", "template": "ci.yml.j2"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        pipeline_file = PipelineFile.model_validate(values)
        assert pipeline_file.kind == ManagedFileKind.CI

    def test_full_valid_construction(self) -> None:
        pipeline_file = PipelineFile.model_validate(
            {"path": " .github/ISSUE_TEMPLATE/bug.yml ", "template": " bug.yml.j2 ", "kind": "ci"}
        )
        assert pipeline_file.path == ".github/ISSUE_TEMPLATE/bug.yml"
        assert pipeline_file.template == "bug.yml.j2"
        assert pipeline_file.kind == ManagedFileKind.CI

    def test_none_becomes_the_default(self, values: Dict[str, JsonValue]) -> None:
        values["kind"] = None
        assert PipelineFile.model_validate(values).kind == ManagedFileKind.CI

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", None, SEPipelineFileInvalidPath),
            ("path", "", SEPipelineFileInvalidPath),
            ("path", "   ", SEPipelineFileInvalidPath),
            ("path", 3, SEPipelineFileInvalidPath),
            ("path", "/abs", SEPipelineFileInvalidPath),
            ("path", "~/x", SEPipelineFileInvalidPath),
            ("path", "a\\b", SEPipelineFileInvalidPath),
            ("path", "../x", SEPipelineFileInvalidPath),
            ("path", "a/../b", SEPipelineFileInvalidPath),
            ("path", "C:/x", SEPipelineFileInvalidPath),
            ("template", None, SEPipelineFileInvalidTemplate),
            ("template", "", SEPipelineFileInvalidTemplate),
            ("template", "  ", SEPipelineFileInvalidTemplate),
            ("template", 3, SEPipelineFileInvalidTemplate),
            ("kind", "nonsense", SEPipelineFileInvalidKind),
            ("kind", 3, SEPipelineFileInvalidKind),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PipelineFile.model_validate(values)

    def test_a_relative_posix_path_is_accepted(self, values: Dict[str, JsonValue]) -> None:
        values["path"] = ".github/workflows/ci.yml"
        assert PipelineFile.model_validate(values).path == ".github/workflows/ci.yml"

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PipelineFile.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        pipeline_file = PipelineFile.model_validate(values)
        assert PipelineFile.model_validate(pipeline_file.model_dump(mode="json")) == pipeline_file

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        pipeline_file = PipelineFile.model_validate(values)
        with pytest.raises(ValidationError):
            pipeline_file.path = "x"
