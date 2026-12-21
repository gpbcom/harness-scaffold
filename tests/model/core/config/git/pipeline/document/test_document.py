from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.git.pipeline.document.document import ApiDocument
from hscaffold.model.core.config.git.pipeline.document.exception import (
    SEApiDocumentInvalidExportCommand,
    SEApiDocumentInvalidPath,
    SEApiDocumentInvalidSeedVariable,
    SEInvalidApiDocumentException,
)
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey


class TestApiDocument:
    def test_defaults(self) -> None:
        document = ApiDocument.model_validate({"path": "docs/openapi.json", "export-command": "make openapi"})
        assert document.path == "docs/openapi.json"
        assert document.export_command == "make openapi"
        assert document.seed_variable == "PYTHONHASHSEED"
        assert ApiDocument.SECTION == "git.pipeline.api-documents"

    def test_full_valid_construction(self) -> None:
        document = ApiDocument.model_validate(
            {"path": " api/openapi.json ", "export-command": " make openapi ", "seed-variable": "MY_SEED_1"}
        )
        assert document.path == "api/openapi.json"
        assert document.export_command == "make openapi"
        assert document.seed_variable == "MY_SEED_1"

    def test_none_becomes_the_default(self) -> None:
        document = ApiDocument.model_validate({"path": "o.json", "export-command": "x", "seed-variable": None})
        assert document.seed_variable == "PYTHONHASHSEED"

    @pytest.mark.parametrize(
        ("field", "error", "value"),
        [
            ("path", SEApiDocumentInvalidPath, ""),
            ("path", SEApiDocumentInvalidPath, "  "),
            ("path", SEApiDocumentInvalidPath, "/openapi.json"),
            ("path", SEApiDocumentInvalidPath, "../openapi.json"),
            ("path", SEApiDocumentInvalidPath, "a/../openapi.json"),
            ("path", SEApiDocumentInvalidPath, True),
            ("path", SEApiDocumentInvalidPath, 5),
            ("export-command", SEApiDocumentInvalidExportCommand, ""),
            ("export-command", SEApiDocumentInvalidExportCommand, "   "),
            ("export-command", SEApiDocumentInvalidExportCommand, True),
            ("export-command", SEApiDocumentInvalidExportCommand, ["make"]),
            ("seed-variable", SEApiDocumentInvalidSeedVariable, ""),
            ("seed-variable", SEApiDocumentInvalidSeedVariable, "  "),
            ("seed-variable", SEApiDocumentInvalidSeedVariable, "seed"),
            ("seed-variable", SEApiDocumentInvalidSeedVariable, "MY-SEED"),
            ("seed-variable", SEApiDocumentInvalidSeedVariable, "1SEED"),
            ("seed-variable", SEApiDocumentInvalidSeedVariable, True),
            ("seed-variable", SEApiDocumentInvalidSeedVariable, 5),
        ],
    )
    def test_rejects_bad_values(self, field: str, error: Type[SEInvalidModelException], value: JsonValue) -> None:
        data: Dict[str, JsonValue] = {"path": "o.json", "export-command": "make openapi", field: value}
        with pytest.raises(error):
            ApiDocument.model_validate(data)

    def test_a_refusal_is_an_invalid_api_document_exception(self) -> None:
        with pytest.raises(SEInvalidApiDocumentException):
            ApiDocument.model_validate({"path": "", "export-command": "x"})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            ApiDocument.model_validate({"path": "o.json", "export-command": "x", "colour": "red"})

    def test_round_trip(self) -> None:
        document = ApiDocument.model_validate({"path": "o.json", "export-command": "x", "seed-variable": "SEED"})
        assert ApiDocument.model_validate(document.model_dump(mode="json")) == document
