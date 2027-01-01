from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.exception import SESettingsFileUnparsable, SESettingsFileUnsupported
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.file.settings.settings import SettingsFile
from hscaffold.engine.managed.file.toml.toml import TomlSettingsFile


class TestKeyManagedDispatch:
    JSON = b'{"model": "a", "permissions": {"deny": ["x", "y"]}}'
    REORDERED_JSON = b'{"permissions": {"deny": ["x", "y"]}, "model": "a"}'
    TOML = b'model = "a"\n\n[permissions]\ndeny = ["x", "y"]\n'
    DATA = {"model": "a", "permissions": {"deny": ["x", "y"]}}

    @pytest.mark.parametrize("path", [".codex/config.toml", ".grok/config.toml"])
    def test_a_toml_path_goes_to_the_toml_handler(self, path: str) -> None:
        toml_file = TomlSettingsFile()

        assert KeyManagedFile(toml_file=toml_file).handler(path) is toml_file
        assert type(KeyManagedFile().handler(path)) is TomlSettingsFile

    @pytest.mark.parametrize("path", [".mcp.json", ".claude/settings.json", "opencode.json"])
    def test_a_json_path_goes_to_the_json_handler(self, path: str) -> None:
        json_file = SettingsFile()

        assert KeyManagedFile(json_file=json_file).handler(path) is json_file
        assert type(KeyManagedFile().handler(path)) is SettingsFile

    @pytest.mark.parametrize("path", ["README.md", "app.yaml", "Makefile", ".codex/config.toml.bak"])
    def test_any_other_path_is_refused(self, path: str) -> None:
        with pytest.raises(SESettingsFileUnsupported):
            KeyManagedFile().handler(path)

    def test_the_part_of_an_unsupported_path_is_refused(self) -> None:
        with pytest.raises(SESettingsFileUnsupported):
            KeyManagedFile().part("app.yaml", b"model: a\n")

    @pytest.mark.parametrize(
        ("path", "content"),
        [(".claude/settings.json", JSON), (".codex/config.toml", TOML)],
        ids=["json", "toml"],
    )
    @pytest.mark.parametrize("bom", [b"", b"\xef\xbb\xbf"], ids=["plain", "bom"])
    def test_the_part_of_a_render_is_its_data_with_any_bom_stripped(
        self, path: str, content: bytes, bom: bytes
    ) -> None:
        part = KeyManagedFile().part(path, bom + content)

        assert (part.path, part.model_dump()["data"]) == (path, self.DATA)

    @pytest.mark.parametrize(
        ("path", "content"),
        [(".mcp.json", b"{"), (".codex/config.toml", b"model = \n")],
        ids=["json", "toml"],
    )
    def test_a_render_that_cannot_be_parsed_is_refused(self, path: str, content: bytes) -> None:
        with pytest.raises(SESettingsFileUnparsable):
            KeyManagedFile().part(path, content)

    def test_the_keys_of_a_part_do_not_depend_on_its_order_or_its_format(self) -> None:
        managed = KeyManagedFile()

        keys = managed.keys(managed.part("a.json", self.JSON))

        assert [key.key for key in keys] == ["model", 'permissions.deny["x"]', 'permissions.deny["y"]']
        assert KeyManagedFile().keys(managed.part("a.json", self.REORDERED_JSON)) == keys
        assert managed.keys(managed.part("a.toml", self.TOML)) == keys

    def test_the_digest_of_a_part_does_not_depend_on_its_order_or_its_format(self) -> None:
        managed = KeyManagedFile()

        digest = managed.digest(managed.part("a.json", self.JSON))

        assert digest.startswith("sha256:")
        assert KeyManagedFile().digest(managed.part("a.json", self.REORDERED_JSON)) == digest
        assert managed.digest(managed.part("a.toml", self.TOML)) == digest

    def test_parts_with_different_values_have_different_digests(self) -> None:
        managed = KeyManagedFile()

        first = managed.digest(managed.part("a.json", b'{"model": "a"}'))
        second = managed.digest(managed.part("a.json", b'{"model": "b"}'))

        assert first != second
