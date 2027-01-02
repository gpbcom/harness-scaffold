from __future__ import annotations

# Standard library imports
import json
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction
from tests.core.instruction.setting.setting.stand_in_setting import StandInSettingReader


class TestSettingLine:
    JSON_TEXT = (
        "{\n"
        '  "hooks": {\n'
        '    "PreToolUse": [{"command": "guard.sh"}],\n'
        '    "Stop": [\n'
        '      {"command": "guard.sh"}\n'
        "    ]\n"
        "  },\n"
        '  "permissions": {\n'
        '    "deny": [\n'
        '      "ls",\n'
        '      "ls"\n'
        "    ]\n"
        "  }\n"
        "}\n"
    )
    TOML_TEXT = "# settings\n[permission]\ndeny = [\n  'curl',\n  \"wget\",\n]\n"

    def read(self, path: str, text: str) -> List[ToolInstruction]:
        found = StandInSettingReader().setting_instructions(path, text)
        assert found is not None
        return found

    def lines(self, path: str, text: str) -> List[Tuple[int, int, str]]:
        return [(found.line_start, found.line_end, found.text) for found in self.read(path, text)]

    def test_each_instruction_cites_the_line_of_its_value_and_they_are_sorted_by_line(self) -> None:
        assert self.lines("settings.json", self.JSON_TEXT) == [
            (3, 3, "Run guard.sh on PreToolUse."),
            (5, 5, "Run guard.sh on Stop."),
            (10, 10, "Deny ls."),
            (11, 11, "Deny ls."),
        ]

    def test_a_toml_value_is_cited_between_double_or_single_quotes(self) -> None:
        assert self.lines("config.toml", self.TOML_TEXT) == [(4, 4, "Deny curl."), (5, 5, "Deny wget.")]

    def test_the_deny_leaves_of_a_map_cite_their_own_lines(self) -> None:
        text = '{\n"permission": {\n"edit": "deny",\n"bash": {\n"git push*": "deny",\n"ls": "allow"\n}\n}\n}\n'
        assert self.lines("settings.json", text) == [(3, 3, "Deny edit."), (5, 5, "Deny bash git push*.")]

    @pytest.mark.parametrize(
        "command",
        ['echo "done"', "C:\\tools\\check.cmd", "vérifier.sh"],
        ids=["quotes", "backslashes", "non-ascii"],
    )
    def test_a_value_the_file_escapes_is_found(self, command: str) -> None:
        written = json.dumps(command, ensure_ascii=False)
        text = '{\n"hooks": {\n"Stop": [\n{"command": ' + written + "}\n]\n}\n}\n"
        assert [found.line_start for found in self.read("settings.json", text)] == [4]

    def test_a_value_the_file_writes_otherwise_cites_the_first_line(self) -> None:
        text = '{\n"permissions": {"deny": [\n"\\u007aap"]}}\n'
        assert self.lines("settings.json", text) == [(1, 1, "Deny zap.")]

    @pytest.mark.parametrize(
        ("path", "text", "line_end"),
        [
            ("settings.json", JSON_TEXT, "\r\n"),
            ("settings.json", JSON_TEXT, "\r"),
            ("config.toml", TOML_TEXT, "\r\n"),
        ],
        ids=["json-crlf", "json-cr", "toml-crlf"],
    )
    def test_the_lines_are_the_same_whatever_the_line_end(self, path: str, text: str, line_end: str) -> None:
        assert self.lines(path, text.replace("\n", line_end)) == self.lines(path, text)

    @pytest.mark.parametrize(
        ("path", "text"),
        [("settings.json", JSON_TEXT), ("config.toml", TOML_TEXT)],
        ids=["json", "toml"],
    )
    def test_a_byte_order_mark_is_ignored(self, path: str, text: str) -> None:
        assert self.lines(path, "\ufeff" + text) == self.lines(path, text)

    @pytest.mark.parametrize(
        ("path", "text"),
        [
            ("settings.json", "{"),
            ("config.toml", "[permission"),
            ("settings.yaml", "{}"),
            ("settings", "{}"),
            ("settings.json", "[]"),
            ("settings.json", '"deny"'),
            ("settings.json", "null"),
        ],
        ids=["bad-json", "bad-toml", "unknown-suffix", "no-suffix", "list", "text", "null"],
    )
    def test_a_file_that_cannot_be_read_as_settings_gives_none(self, path: str, text: str) -> None:
        assert StandInSettingReader().setting_instructions(path, text) is None
