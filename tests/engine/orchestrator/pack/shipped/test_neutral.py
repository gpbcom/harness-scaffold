from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, TypeAdapter

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile


@pytest.mark.parametrize("name", ["quick", "thorough"])
class TestShippedNeutral:
    def test_a_shipped_pack_holds_no_vendor_word(self, name: str) -> None:
        WorkflowPackFile().read(name)
        catalogue = TypeAdapter(Dict[str, List[str]]).validate_python(AppConfigFile().section("vendor-words"))
        words: List[str] = [word for group in ("providers", "tools", "models") for word in catalogue[group]]
        pack = TypeAdapter(Dict[str, JsonValue]).validate_python(AppConfigFile().section("workflow-pack", name))
        text = yaml.safe_dump({key: value for key, value in pack.items() if key != "name"}).lower()

        assert words
        assert [word for word in words if word.lower() in text] == []

    def test_a_shipped_pack_holds_no_model_name_of_the_model_catalogues(self, name: str) -> None:
        WorkflowPackFile().read(name)
        catalogues = TypeAdapter(Dict[str, Dict[str, JsonValue]]).validate_python(
            AppConfigFile().section("model-catalog")
        )
        entries = TypeAdapter(List[Dict[str, JsonValue]])
        models: List[str] = [
            str(model["name"])
            for catalogue in catalogues.values()
            for model in entries.validate_python(catalogue["models"])
        ]
        pack = TypeAdapter(Dict[str, JsonValue]).validate_python(AppConfigFile().section("workflow-pack", name))
        text = yaml.safe_dump({key: value for key, value in pack.items() if key != "name"}).lower()

        assert models
        assert [model for model in models if model.lower() in text] == []
