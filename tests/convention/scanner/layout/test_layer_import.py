from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from tests.convention.scanner.layout.layer_import import LayerImportScanner


class TestLayerImport:
    def _breaches(self, root: Path, file: str, line: str) -> List[str]:
        path = root / "src" / "hscaffold" / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{line}\n", encoding="utf-8")
        return LayerImportScanner(root).breaches()

    @pytest.mark.parametrize(
        ("layer", "above"),
        [
            (layer, above)
            for position, layer in enumerate(LayerImportScanner.LAYERS)
            for above in LayerImportScanner.LAYERS[position + 1 :]
        ],
    )
    def test_an_import_from_a_layer_above_is_refused(self, layer: str, above: str, tmp_path: Path) -> None:
        breaches = self._breaches(tmp_path, f"{layer}/thing/thing.py", f"from hscaffold.{above}.other import Other")
        assert breaches == [
            f"src/hscaffold/{layer}/thing/thing.py:1 {layer} imports hscaffold.{above}.other, of a layer above it"
        ]

    @pytest.mark.parametrize(
        ("layer", "below"),
        [
            (layer, below)
            for position, layer in enumerate(LayerImportScanner.LAYERS)
            for below in LayerImportScanner.LAYERS[: position + 1]
        ],
    )
    def test_an_import_from_the_same_layer_or_one_below_passes(self, layer: str, below: str, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, f"{layer}/thing/thing.py", f"import hscaffold.{below}.other") == []

    @pytest.mark.parametrize(
        "line",
        [
            "import hscaffold.engine.managed.manifest",
            "from hscaffold import engine",
            "from ...engine.managed import manifest",
            "from ... import engine",
        ],
    )
    def test_every_form_of_import_is_read(self, line: str, tmp_path: Path) -> None:
        assert len(self._breaches(tmp_path, "core/file/text.py", line)) == 1

    def test_an_import_inside_a_function_is_read(self, tmp_path: Path) -> None:
        line = "def load() -> None:\n    from hscaffold.module.rule import rule"
        assert len(self._breaches(tmp_path, "core/file/text.py", line)) == 1

    def test_a_model_may_use_the_root_exceptions(self, tmp_path: Path) -> None:
        line = "from hscaffold.core.exception import SEInvalidModelException"
        assert self._breaches(tmp_path, "model/core/config/config.py", line) == []

    @pytest.mark.parametrize("line", ["from hscaffold.core.file.text import TextFile", "from logging import getLogger"])
    def test_a_model_uses_nothing_else_of_the_core_and_never_logs(self, line: str, tmp_path: Path) -> None:
        assert len(self._breaches(tmp_path, "model/core/config/config.py", line)) == 1

    @pytest.mark.parametrize("file", ["brand/brand.py", "brand/__init__.py", "brand.py"])
    def test_a_file_beside_the_layers_is_refused(self, file: str, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, file, "") == [f"src/hscaffold/{file}:1 is in no layer"]

    def test_the_package_file_of_the_engine_passes(self, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, "__init__.py", "") == []
