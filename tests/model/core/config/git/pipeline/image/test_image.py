from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.git.pipeline.image.exception import (
    SEInvalidPipelineImageException,
    SEPipelineImageInvalidContext,
    SEPipelineImageInvalidFile,
    SEPipelineImageInvalidName,
)
from hscaffold.model.core.config.git.pipeline.image.image import PipelineImage
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey


class TestPipelineImage:
    def test_defaults(self) -> None:
        image = PipelineImage.model_validate({"name": "registry.example.com/acme/api"})
        assert image.name == "registry.example.com/acme/api"
        assert image.file == "Dockerfile"
        assert image.context == "."
        assert PipelineImage.SECTION == "git.pipeline.images"

    def test_full_valid_construction(self) -> None:
        image = PipelineImage.model_validate(
            {"name": " registry.example.com/acme/api ", "file": " docker/api.Dockerfile ", "context": " services/api "}
        )
        assert image.name == "registry.example.com/acme/api"
        assert image.file == "docker/api.Dockerfile"
        assert image.context == "services/api"

    def test_none_becomes_the_default(self) -> None:
        image = PipelineImage.model_validate({"name": "acme/api", "file": None, "context": None})
        assert image.file == "Dockerfile"
        assert image.context == "."

    @pytest.mark.parametrize(
        ("field", "error", "value"),
        [
            ("name", SEPipelineImageInvalidName, ""),
            ("name", SEPipelineImageInvalidName, "   "),
            ("name", SEPipelineImageInvalidName, "acme/ api"),
            ("name", SEPipelineImageInvalidName, True),
            ("name", SEPipelineImageInvalidName, 5),
            ("name", SEPipelineImageInvalidName, ["acme/api"]),
            ("file", SEPipelineImageInvalidFile, ""),
            ("file", SEPipelineImageInvalidFile, "  "),
            ("file", SEPipelineImageInvalidFile, "/etc/Dockerfile"),
            ("file", SEPipelineImageInvalidFile, "../Dockerfile"),
            ("file", SEPipelineImageInvalidFile, "a/../../Dockerfile"),
            ("file", SEPipelineImageInvalidFile, True),
            ("file", SEPipelineImageInvalidFile, 5),
            ("context", SEPipelineImageInvalidContext, ""),
            ("context", SEPipelineImageInvalidContext, "  "),
            ("context", SEPipelineImageInvalidContext, "/srv"),
            ("context", SEPipelineImageInvalidContext, ".."),
            ("context", SEPipelineImageInvalidContext, "a/../b"),
            ("context", SEPipelineImageInvalidContext, False),
            ("context", SEPipelineImageInvalidContext, ["."]),
        ],
    )
    def test_rejects_bad_values(self, field: str, error: Type[SEInvalidModelException], value: JsonValue) -> None:
        data: Dict[str, JsonValue] = {"name": "acme/api", field: value}
        with pytest.raises(error):
            PipelineImage.model_validate(data)

    def test_a_missing_name_is_refused(self) -> None:
        with pytest.raises(SEInvalidModelException):
            PipelineImage.model_validate({"file": "Dockerfile"})

    def test_a_refusal_is_an_invalid_pipeline_image_exception(self) -> None:
        with pytest.raises(SEInvalidPipelineImageException):
            PipelineImage.model_validate({"name": ""})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            PipelineImage.model_validate({"name": "acme/api", "colour": "red"})

    def test_round_trip(self) -> None:
        image = PipelineImage.model_validate({"name": "acme/api", "file": "a/Dockerfile", "context": "a"})
        assert PipelineImage.model_validate(image.model_dump(mode="json")) == image
