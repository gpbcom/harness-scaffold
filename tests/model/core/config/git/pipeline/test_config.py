from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.git.pipeline.config import PipelineConfig
from hscaffold.model.core.config.git.pipeline.document.document import ApiDocument
from hscaffold.model.core.config.git.pipeline.exception import (
    SEInvalidPipelineConfigException,
    SEPipelineConfigInvalidApiDocuments,
    SEPipelineConfigInvalidFrontEnds,
    SEPipelineConfigInvalidImages,
    SEPipelineConfigInvalidPlaywrightCommand,
    SEPipelineConfigInvalidScanCommand,
    SEPipelineConfigInvalidSignCommand,
    SEPipelineConfigInvalidStackFiles,
    SEPipelineConfigNoImage,
    SEPipelineConfigNoPlaywright,
)
from hscaffold.model.core.config.git.pipeline.image.exception import SEPipelineImageInvalidName
from hscaffold.model.core.config.git.pipeline.image.image import PipelineImage
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey


class TestPipelineConfig:
    def test_defaults(self) -> None:
        config = PipelineConfig.model_validate({})
        assert config.images == []
        assert config.sign_command is None
        assert config.scan_command is None
        assert config.api_documents == []
        assert config.front_ends == []
        assert config.stack_files == []
        assert config.playwright_command is None
        assert PipelineConfig.SECTION == "git.pipeline"

    def test_full_valid_construction(self) -> None:
        config = PipelineConfig.model_validate(
            {
                "images": [{"name": "acme/api"}],
                "sign-command": " cosign sign ",
                "scan-command": " trivy image ",
                "api-documents": [{"path": "o.json", "export-command": "make openapi"}],
                "front-ends": [" frontend/app "],
                "stack-files": ["compose.yaml"],
                "playwright-command": " pnpm exec playwright test ",
            }
        )
        assert config.images == [PipelineImage.model_validate({"name": "acme/api"})]
        assert config.sign_command == "cosign sign"
        assert config.scan_command == "trivy image"
        assert config.api_documents == [
            ApiDocument.model_validate({"path": "o.json", "export-command": "make openapi"})
        ]
        assert config.front_ends == ["frontend/app"]
        assert config.stack_files == ["compose.yaml"]
        assert config.playwright_command == "pnpm exec playwright test"

    def test_none_becomes_the_default(self) -> None:
        config = PipelineConfig.model_validate(
            {
                "images": None,
                "sign-command": None,
                "scan-command": None,
                "api-documents": None,
                "front-ends": None,
                "stack-files": None,
                "playwright-command": None,
            }
        )
        assert config == PipelineConfig.model_validate({})

    @pytest.mark.parametrize(
        ("field", "error", "value"),
        [
            ("images", SEPipelineConfigInvalidImages, "acme/api"),
            ("images", SEPipelineConfigInvalidImages, {"name": "acme/api"}),
            ("images", SEPipelineConfigInvalidImages, True),
            ("api-documents", SEPipelineConfigInvalidApiDocuments, "o.json"),
            ("api-documents", SEPipelineConfigInvalidApiDocuments, {"path": "o.json"}),
            ("sign-command", SEPipelineConfigInvalidSignCommand, ""),
            ("sign-command", SEPipelineConfigInvalidSignCommand, "   "),
            ("sign-command", SEPipelineConfigInvalidSignCommand, True),
            ("scan-command", SEPipelineConfigInvalidScanCommand, ""),
            ("scan-command", SEPipelineConfigInvalidScanCommand, "   "),
            ("scan-command", SEPipelineConfigInvalidScanCommand, 5),
            ("playwright-command", SEPipelineConfigInvalidPlaywrightCommand, ""),
            ("playwright-command", SEPipelineConfigInvalidPlaywrightCommand, "  "),
            ("playwright-command", SEPipelineConfigInvalidPlaywrightCommand, False),
            ("front-ends", SEPipelineConfigInvalidFrontEnds, "frontend"),
            ("front-ends", SEPipelineConfigInvalidFrontEnds, [""]),
            ("front-ends", SEPipelineConfigInvalidFrontEnds, ["  "]),
            ("front-ends", SEPipelineConfigInvalidFrontEnds, ["/abs"]),
            ("front-ends", SEPipelineConfigInvalidFrontEnds, ["a/../b"]),
            ("front-ends", SEPipelineConfigInvalidFrontEnds, [True]),
            ("stack-files", SEPipelineConfigInvalidStackFiles, "compose.yaml"),
            ("stack-files", SEPipelineConfigInvalidStackFiles, [""]),
            ("stack-files", SEPipelineConfigInvalidStackFiles, ["/compose.yaml"]),
            ("stack-files", SEPipelineConfigInvalidStackFiles, ["../compose.yaml"]),
            ("stack-files", SEPipelineConfigInvalidStackFiles, [5]),
        ],
    )
    def test_rejects_bad_values(self, field: str, error: Type[SEInvalidModelException], value: JsonValue) -> None:
        data: Dict[str, JsonValue] = {field: value}
        with pytest.raises(error):
            PipelineConfig.model_validate(data)

    def test_a_bad_image_raises_its_own_exception(self) -> None:
        with pytest.raises(SEPipelineImageInvalidName):
            PipelineConfig.model_validate({"images": [{"name": ""}]})

    def test_a_refusal_is_an_invalid_pipeline_config_exception(self) -> None:
        with pytest.raises(SEInvalidPipelineConfigException):
            PipelineConfig.model_validate({"sign-command": ""})

    @pytest.mark.parametrize("key", ["sign-command", "scan-command"])
    def test_a_sign_or_scan_command_without_images_is_refused(self, key: str) -> None:
        with pytest.raises(SEPipelineConfigNoImage):
            PipelineConfig.model_validate({key: "run it"})

    @pytest.mark.parametrize("key", ["sign-command", "scan-command"])
    def test_a_sign_or_scan_command_with_an_image_is_accepted(self, key: str) -> None:
        config = PipelineConfig.model_validate({key: "run it", "images": [{"name": "acme/api"}]})
        assert len(config.images) == 1

    def test_front_ends_without_a_playwright_command_are_refused(self) -> None:
        with pytest.raises(SEPipelineConfigNoPlaywright):
            PipelineConfig.model_validate({"front-ends": ["frontend/app"]})

    def test_a_playwright_command_without_front_ends_is_refused(self) -> None:
        with pytest.raises(SEPipelineConfigNoPlaywright):
            PipelineConfig.model_validate({"playwright-command": "pnpm exec playwright test"})

    def test_front_ends_with_a_playwright_command_are_accepted(self) -> None:
        config = PipelineConfig.model_validate({"front-ends": ["f"], "playwright-command": "pw"})
        assert config.front_ends == ["f"]

    @pytest.mark.parametrize(
        ("data", "expected"),
        [
            ({}, True),
            ({"stack-files": ["compose.yaml"]}, True),
            ({"images": [{"name": "acme/api"}]}, False),
            ({"api-documents": [{"path": "o.json", "export-command": "x"}]}, False),
            ({"front-ends": ["f"], "playwright-command": "pw"}, False),
        ],
    )
    def test_is_empty_tells_whether_a_safeguard_is_set(self, data: Dict[str, JsonValue], expected: bool) -> None:
        assert PipelineConfig.model_validate(data).is_empty() is expected

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            PipelineConfig.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        config = PipelineConfig.model_validate(
            {
                "images": [{"name": "acme/api", "file": "a/Dockerfile"}],
                "sign-command": "cosign sign",
                "api-documents": [{"path": "o.json", "export-command": "x", "seed-variable": "SEED"}],
                "front-ends": ["f"],
                "stack-files": ["compose.yaml"],
                "playwright-command": "pw",
            }
        )
        assert PipelineConfig.model_validate(config.model_dump(mode="json")) == config
