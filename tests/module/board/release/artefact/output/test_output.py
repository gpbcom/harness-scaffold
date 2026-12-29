from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.module.board.release.artefact.exception import SEArtefactFileMissingError
from hscaffold.module.board.release.artefact.output.output import ArtefactOutputs


class TestArtefactOutputs:
    def an_artefact(self, outputs: List[str], folder: str = ".") -> ReleaseArtefactConfig:
        return ReleaseArtefactConfig.model_validate(
            {"name": "cli", "kind": "binary", "folder": folder, "command": "make cli", "outputs": outputs}
        )

    def an_output(self, path: Path, content: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("app", "app-1.2.0"),
            ("app.exe", "app-1.2.0.exe"),
            ("tool.tar.gz", "tool-1.2.0.tar.gz"),
            ("app-1.2.0.exe", "app-1.2.0.exe"),
        ],
    )
    def test_a_name_is_given_the_version_once(self, name: str, expected: str) -> None:
        assert ArtefactOutputs().versioned_name(name, "1.2.0") == expected

    def test_each_output_is_copied_in_order_under_its_versioned_name(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        self.an_output(root / "bin" / "zeta.exe", b"MZ\x00\r\n\xff")
        self.an_output(root / "dist" / "app", b"\x7fELF\x00\n")
        out_dir = tmp_path / "build" / "artefacts"

        copies = ArtefactOutputs().collect(root, self.an_artefact(["bin/zeta.exe", "dist/app"]), "1.2.0", out_dir)

        assert copies == [out_dir / "zeta-1.2.0.exe", out_dir / "app-1.2.0"]
        assert [copy.read_bytes() for copy in copies] == [b"MZ\x00\r\n\xff", b"\x7fELF\x00\n"]

    def test_the_outputs_are_relative_to_the_folder_of_the_artefact(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        self.an_output(root / "tool" / "bin" / "app", b"built")

        copies = ArtefactOutputs().collect(
            root, self.an_artefact(["bin/app"], folder="tool"), "1.2.0", tmp_path / "out"
        )

        assert [copy.read_bytes() for copy in copies] == [b"built"]

    @pytest.mark.parametrize("output", ["bin/absent", "bin"])
    def test_an_output_that_is_not_a_file_is_refused(self, tmp_path: Path, output: str) -> None:
        root = tmp_path / "project"
        self.an_output(root / "bin" / "app", b"built")

        with pytest.raises(SEArtefactFileMissingError):
            ArtefactOutputs().collect(root, self.an_artefact([output]), "1.2.0", tmp_path / "out")
