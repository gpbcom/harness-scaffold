from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceContentError
from hscaffold.extension.registry.source.server.server import PackServerFile
from tests.extension.registry.source.content.helpers import SERVERS, build, server_files


class TestPackServerFile:
    def test_a_valid_file_is_read(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", server_files())

        servers = PackServerFile().read(folder)

        assert [entry.name for entry in servers.servers] == ["docs-search"]
        assert servers.servers[0].command == "npx"
        assert servers.servers[0].env == ["DOCS_TOKEN"]

    def test_a_missing_file_is_refused_naming_it(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", {})

        with pytest.raises(SEPackSourceContentError) as caught:
            PackServerFile().read(folder)

        assert "servers.yaml" in caught.value.cause

    def test_a_file_that_cannot_be_read_is_refused(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", {})
        (folder / "servers.yaml").mkdir()

        with pytest.raises(SEPackSourceContentError) as caught:
            PackServerFile().read(folder)

        assert "servers.yaml" in caught.value.cause

    @pytest.mark.parametrize(
        "text",
        ["servers: [unclosed\n", "- name\n- command\n", "just text\n", "", b"servers: \xff\xfe\n"],
    )
    def test_a_file_that_is_not_a_yaml_mapping_is_refused_naming_it(
        self, tmp_path: Path, text: Union[str, bytes]
    ) -> None:
        folder = build(tmp_path / "pack", {"servers.yaml": text})

        with pytest.raises(SEPackSourceContentError) as caught:
            PackServerFile().read(folder)

        assert "servers.yaml" in caught.value.cause

    @pytest.mark.parametrize(
        ("text", "field"),
        [
            ("servers: []\n", "servers"),
            (SERVERS.replace("[DOCS_TOKEN]", "['TOKEN=value']"), "env"),
            (
                SERVERS.replace("command: npx", "url: ftp://example.org/mcp").replace(
                    "    args: [docs-search@1.0.0]\n", ""
                ),
                "url",
            ),
            (SERVERS + "colour: red\n", "colour"),
        ],
    )
    def test_an_invalid_model_is_refused_naming_the_file_and_the_field(
        self, tmp_path: Path, text: str, field: str
    ) -> None:
        folder = build(tmp_path / "pack", {"servers.yaml": text})

        with pytest.raises(SEPackSourceContentError) as caught:
            PackServerFile().read(folder)

        message = f"{caught.value.cause} {caught.value.action}"
        assert "servers.yaml" in message
        assert field in message
