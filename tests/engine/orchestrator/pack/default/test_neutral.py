from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import yaml
from pydantic import JsonValue, TypeAdapter

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile


class TestDefaultNeutral:
    def test_the_default_pack_holds_no_vendor_word(self) -> None:
        catalogue = TypeAdapter(Dict[str, List[str]]).validate_python(AppConfigFile().section("vendor-words"))
        words: List[str] = [word for group in ("providers", "tools", "models") for word in catalogue[group]]
        text = yaml.safe_dump(AppConfigFile().section("workflow-pack", "default")).lower()

        assert words
        assert [word for word in words if word.lower() in text] == []

    def test_the_default_pack_holds_no_model_name_of_the_model_catalogues(self) -> None:
        catalogues = TypeAdapter(Dict[str, Dict[str, JsonValue]]).validate_python(
            AppConfigFile().section("model-catalog")
        )
        entries = TypeAdapter(List[Dict[str, JsonValue]])
        models: List[str] = [
            str(model["name"])
            for catalogue in catalogues.values()
            for model in entries.validate_python(catalogue["models"])
        ]
        pack = TypeAdapter(Dict[str, JsonValue]).validate_python(AppConfigFile().section("workflow-pack", "default"))
        # A catalogue names a tool's own choice of model ``default``, which is also the name of this pack.
        text = yaml.safe_dump({key: value for key, value in pack.items() if key != "name"}).lower()

        assert models
        assert [model for model in models if model.lower() in text] == []
