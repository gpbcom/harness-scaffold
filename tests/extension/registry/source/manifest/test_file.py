from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceManifestError
from hscaffold.extension.registry.source.manifest.manifest import PackManifestFile
from hscaffold.model.extension.registry.source.manifest.manifest import PackManifest

GOOD: str = "kind: workflow\nname: default\nengine: '>=0.1'\n"


class TestPackManifestFile:
    def test_a_good_manifest_loads(self, tmp_path: Path) -> None:
        (tmp_path / PackManifest.FILE_NAME).write_text(GOOD, encoding="utf-8")
        manifest = PackManifestFile().load(tmp_path)
        assert manifest.kind.value == "workflow"
        assert manifest.name == "default"
        assert manifest.engine == ">=0.1"

    def test_the_file_name_is_pinned(self) -> None:
        assert PackManifest.FILE_NAME == "hscaffold-pack.yaml"

    def test_a_missing_manifest_is_refused_naming_the_file(self, tmp_path: Path) -> None:
        with pytest.raises(SEPackSourceManifestError) as caught:
            PackManifestFile().load(tmp_path)
        assert "hscaffold-pack.yaml" in caught.value.cause

    @pytest.mark.parametrize(
        "text",
        [
            "kind: [unclosed\n",
            "- kind\n- name\n",
            "just text\n",
            "",
            "kind: workflow\nname: default\n",
            "kind: unknown-kind\nname: default\nengine: '>=0.1'\n",
            "kind: workflow\nname: default\nengine: '>=0.1'\nextra: key\n",
        ],
    )
    def test_a_non_yaml_non_mapping_or_invalid_manifest_is_refused_naming_the_file(
        self, tmp_path: Path, text: str
    ) -> None:
        (tmp_path / PackManifest.FILE_NAME).write_text(text, encoding="utf-8")
        with pytest.raises(SEPackSourceManifestError) as caught:
            PackManifestFile().load(tmp_path)
        assert "hscaffold-pack.yaml" in caught.value.cause

    def test_a_manifest_that_is_not_utf8_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / PackManifest.FILE_NAME).write_bytes(b"name: \xff\xfe\n")
        with pytest.raises(SEPackSourceManifestError):
            PackManifestFile().load(tmp_path)

    def test_a_manifest_that_is_a_folder_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / PackManifest.FILE_NAME).mkdir()
        with pytest.raises(SEPackSourceManifestError):
            PackManifestFile().load(tmp_path)
