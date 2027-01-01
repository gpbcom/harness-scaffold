from __future__ import annotations

# Standard library imports
import tomllib
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.managed.override.enums import OverrideFormat, OverrideMode
from hscaffold.model.engine.managed.override.override import Override
from tests.engine.managed.override.override.helpers import write_override

TOML_TARGET = ".codex/config.toml"
TOML_HEADER = "# hscaffold-override: extend"
GENERATED = """# The settings the harness writes.
model = "base"  # the default model
approval_policy = "on-request"

# The servers of the harness.
[mcp_servers.harness]
command = "hscaffold"
args = ["mcp"]
"""


def extend(content: str, path: str = TOML_TARGET) -> Override:
    return Override(path=path, mode=OverrideMode.EXTEND, content=content)


class TestTomlOverride:
    def texts(self, entries: List[TextEntry]) -> Dict[str, str]:
        return {entry.key: entry.value for entry in entries}

    @pytest.mark.parametrize("path", [TOML_TARGET, ".grok/config.toml", "settings.TOML"])
    def test_a_toml_suffix_is_the_toml_format(self, override_folder: OverrideFolder, path: str) -> None:
        assert override_folder.target_format(path) is OverrideFormat.TOML

    def test_the_header_of_a_toml_target_is_a_hash_comment(self, override_folder: OverrideFolder) -> None:
        assert override_folder.header(TOML_TARGET) == TOML_HEADER

    def test_the_toml_header_makes_an_override_extend(self, override_folder: OverrideFolder) -> None:
        override = override_folder.parse(TOML_TARGET, f'{TOML_HEADER}\nmodel = "team"\n')
        assert override.mode is OverrideMode.EXTEND
        assert override.content == 'model = "team"\n'

    def test_tables_are_merged_key_by_key(self, override_folder: OverrideFolder) -> None:
        content = '[mcp_servers.team]\ncommand = "team-server"\n\n[mcp_servers.harness]\ncwd = "here"\n'
        result = tomllib.loads(override_folder.merge_override(GENERATED, extend(content)))
        assert result["mcp_servers"] == {
            "harness": {"command": "hscaffold", "args": ["mcp"], "cwd": "here"},
            "team": {"command": "team-server"},
        }
        assert result["model"] == "base"

    @pytest.mark.parametrize(
        ("generated", "content", "expected"),
        [
            ("a = [1, 2]\n", "a = [3]\n", {"a": [1, 2, 3]}),
            ("a = [1]\n", "a = [1]\n", {"a": [1, 1]}),
            ("[t]\na = ['x']\n", "[t]\na = ['y']\n", {"t": {"a": ["x", "y"]}}),
            ("[[h]]\nn = 1\n", "[[h]]\nn = 2\n", {"h": [{"n": 1}, {"n": 2}]}),
        ],
    )
    def test_arrays_are_appended_with_the_generated_items_first(
        self, override_folder: OverrideFolder, generated: str, content: str, expected: Dict[str, JsonValue]
    ) -> None:
        assert tomllib.loads(override_folder.merge_override(generated, extend(content))) == expected

    @pytest.mark.parametrize(
        ("generated", "content", "expected"),
        [
            ("a = 1\n", "a = 2\n", {"a": 2}),
            ('a = "x"\n', "a = false\n", {"a": False}),
            ("[t]\nk = 1\n", "t = 5\n", {"t": 5}),
            ("t = 5\n", "[t]\nk = 1\n", {"t": {"k": 1}}),
            ("a = [1]\n", "a = 2\n", {"a": 2}),
            ("a = 2\n", "a = [1]\n", {"a": [1]}),
        ],
    )
    def test_the_value_of_the_override_replaces_any_other_value(
        self, override_folder: OverrideFolder, generated: str, content: str, expected: Dict[str, JsonValue]
    ) -> None:
        assert tomllib.loads(override_folder.merge_override(generated, extend(content))) == expected

    def test_the_comments_of_the_generated_text_are_kept(self, override_folder: OverrideFolder) -> None:
        content = 'model = "team"\n\n[mcp_servers.team]\ncommand = "team-server"\n'
        result = override_folder.merge_override(GENERATED, extend(content))
        assert "# The settings the harness writes." in result
        assert "# the default model" in result
        assert "# The servers of the harness." in result
        assert tomllib.loads(result)["model"] == "team"

    def test_the_key_order_of_the_generated_text_is_kept_with_new_keys_after(
        self, override_folder: OverrideFolder
    ) -> None:
        generated = "z = 1\na = 2\n\n[t]\ny = 1\nb = 2\n"
        content = "n = 3\na = 9\n\n[t]\nc = 3\ny = 7\n"
        result = tomllib.loads(override_folder.merge_override(generated, extend(content)))
        assert list(result) == ["z", "a", "n", "t"]
        assert list(result["t"]) == ["y", "b", "c"]

    def test_non_ascii_characters_are_kept(self, override_folder: OverrideFolder) -> None:
        result = override_folder.merge_override("a = 1\n", extend('b = "caf\u00e9"\n'))
        assert "caf\u00e9" in result

    @pytest.mark.parametrize(
        ("generated", "content"),
        [
            (GENERATED, 'model = "team"\n'),
            (GENERATED, 'model = "team"\n\n\n'),
            ("a = 1", "b = 2"),
            ("", "b = 2\n"),
            ("a = 1\n\n\n", ""),
        ],
    )
    def test_the_merged_text_ends_with_one_line_feed(
        self, override_folder: OverrideFolder, generated: str, content: str
    ) -> None:
        result = override_folder.merge_override(generated, extend(content))
        assert result.endswith("\n")
        assert not result.endswith("\n\n")
        tomllib.loads(result)

    @pytest.mark.parametrize("mode", [OverrideMode.REPLACE, OverrideMode.THREE_WAY])
    def test_a_whole_file_override_that_is_toml_is_returned_unchanged(
        self, override_folder: OverrideFolder, mode: OverrideMode
    ) -> None:
        content = '# mine\nmodel = "team"\n\n\n'
        override = Override(path=TOML_TARGET, mode=mode, content=content)
        assert override_folder.merge_override(GENERATED, override) == content

    @pytest.mark.parametrize("mode", [OverrideMode.REPLACE, OverrideMode.THREE_WAY])
    def test_a_whole_file_override_that_is_not_toml_is_refused(
        self, override_folder: OverrideFolder, mode: OverrideMode
    ) -> None:
        override = Override(path=TOML_TARGET, mode=mode, content="model = \n")
        with pytest.raises(SEOverrideInvalid) as raised:
            override_folder.merge_override(GENERATED, override)
        assert raised.value.cause == f"The override of {TOML_TARGET} is not valid TOML."

    @pytest.mark.parametrize(
        ("generated", "content"),
        [
            ("a = 1\n", "[broken\n"),
            ("a = 1\n", "a = 1\na = 2\n"),
            ("[broken\n", "a = 1\n"),
        ],
    )
    def test_an_extend_with_invalid_toml_on_either_side_is_refused(
        self, override_folder: OverrideFolder, generated: str, content: str
    ) -> None:
        with pytest.raises(SEOverrideInvalid) as raised:
            override_folder.merge_override(generated, extend(content))
        assert raised.value.cause == f"The override of {TOML_TARGET} is not valid TOML."

    def test_merge_all_merges_a_toml_override_from_the_overrides_folder(
        self, override_folder: OverrideFolder, scope_root: Path
    ) -> None:
        write_override(scope_root, TOML_TARGET, f'{TOML_HEADER}\n[mcp_servers.team]\ncommand = "t"\n'.encode())
        report = override_folder.merge_all({TOML_TARGET: GENERATED})
        assert report.applied == [TOML_TARGET]
        assert self.texts(report.skipped) == {}
        assert sorted(tomllib.loads(self.texts(report.merged)[TOML_TARGET])["mcp_servers"]) == ["harness", "team"]

    @pytest.mark.parametrize(
        "text",
        [f"{TOML_HEADER}\n[broken\n", "[broken\n"],
    )
    def test_merge_all_skips_an_invalid_toml_override_with_its_cause(
        self, override_folder: OverrideFolder, scope_root: Path, text: str
    ) -> None:
        write_override(scope_root, TOML_TARGET, text.encode())
        report = override_folder.merge_all({TOML_TARGET: GENERATED})
        assert self.texts(report.skipped) == {TOML_TARGET: f"The override of {TOML_TARGET} is not valid TOML."}
        assert TOML_TARGET not in self.texts(report.merged)
        assert report.applied == []

    def test_the_same_inputs_give_the_same_bytes(self, override_folder: OverrideFolder, tmp_path: Path) -> None:
        content = 'model = "team"\n\n[mcp_servers.team]\ncommand = "t"\nargs = ["a"]\n'
        first = override_folder.merge_override(GENERATED, extend(content))
        second = OverrideFolder(tmp_path / "other").merge_override(GENERATED, extend(content))
        assert first.encode() == second.encode()
