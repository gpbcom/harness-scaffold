from __future__ import annotations

import json
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat
from hscaffold.module.rule.enforcer.command.reader import CommandOutputReader
from hscaffold.module.rule.exception import SERuleEnforcerRunError


def a_sarif(uris: List[str]) -> str:
    results = [{"locations": [{"physicalLocation": {"artifactLocation": {"uri": uri}}}]} for uri in uris]
    return json.dumps({"runs": [{"results": results}]})


def a_command(
    output: OutputFormat,
    file_pattern: Optional[str] = None,
    file_key: Optional[str] = None,
) -> EnforcerCommand:
    return EnforcerCommand(line="tool", output=output, file_pattern=file_pattern, file_key=file_key)


class TestCommandOutputReader:
    def test_the_exit_code_format_names_no_file(self) -> None:
        files = CommandOutputReader().files("a.py:1: oops", a_command(OutputFormat.EXIT_CODE))

        assert files == []

    @pytest.mark.parametrize(
        ("uris", "expected"),
        [
            (["src/a.py"], ["src/a.py"]),
            (["file:///home/me/a.py"], ["/home/me/a.py"]),
            (["file:///C:/work/a.py"], ["C:/work/a.py"]),
            (["file:///home/my%20dir/a.py"], ["/home/my dir/a.py"]),
            (["src/a.py", "file:///x/b.py"], ["src/a.py", "/x/b.py"]),
        ],
    )
    def test_a_sarif_report_names_its_files(self, uris: List[str], expected: List[str]) -> None:
        files = CommandOutputReader().files(a_sarif(uris), a_command(OutputFormat.SARIF))

        assert files == expected

    @pytest.mark.parametrize(
        "document",
        [
            {},
            {"runs": []},
            {"runs": [{}]},
            {"runs": [{"results": [{}]}]},
            {"runs": [{"results": [{"locations": [{}]}]}]},
            {"runs": [{"results": [{"locations": [{"physicalLocation": {}}]}]}]},
            {"runs": [{"results": [{"locations": [{"physicalLocation": {"artifactLocation": {"uri": 3}}}]}]}]},
        ],
    )
    def test_a_sarif_report_with_missing_keys_is_skipped(self, document: Dict[str, JsonValue]) -> None:
        files = CommandOutputReader().files(json.dumps(document), a_command(OutputFormat.SARIF))

        assert files == []

    def test_a_json_report_names_its_files_at_any_depth(self) -> None:
        document = {"a": [{"filePath": "x.py", "n": {"filePath": "y.py"}}], "filePath": "z.py", "other": "no.py"}
        command = a_command(OutputFormat.JSON, file_key="filePath")

        files = CommandOutputReader().files(json.dumps(document), command)

        assert sorted(files) == ["x.py", "y.py", "z.py"]

    def test_a_json_value_that_is_not_a_string_is_skipped(self) -> None:
        command = a_command(OutputFormat.JSON, file_key="filePath")

        files = CommandOutputReader().files(json.dumps([{"filePath": 4}, {"filePath": "a.py"}]), command)

        assert files == ["a.py"]

    def test_a_line_report_keeps_the_file_group_of_each_match(self) -> None:
        command = a_command(OutputFormat.LINE, file_pattern=r"^(?P<file>[^:]+):\d+:")
        output = "a.py:3: bad\nnoise\nsub/b.py:10: worse\n"

        files = CommandOutputReader().files(output, command)

        assert files == ["a.py", "sub/b.py"]

    @pytest.mark.parametrize(
        ("output_format", "output"),
        [
            (OutputFormat.SARIF, a_sarif(["a.py", "b.py", "a.py", "b.py", "c.py"])),
            (OutputFormat.LINE, "a.py:1: x\nb.py:2: x\na.py:3: x\nb.py:4: x\nc.py:5: x\n"),
            (
                OutputFormat.JSON,
                json.dumps([{"f": "a.py"}, {"f": "b.py"}, {"f": "a.py"}, {"f": "c.py"}, {"f": "b.py"}]),
            ),
        ],
    )
    def test_duplicates_are_dropped_in_first_seen_order(self, output_format: OutputFormat, output: str) -> None:
        command = a_command(output_format, file_pattern=r"^(?P<file>[^:]+):\d+:", file_key="f")

        files = CommandOutputReader().files(output, command)

        assert files == ["a.py", "b.py", "c.py"]

    @pytest.mark.parametrize("output_format", [OutputFormat.SARIF, OutputFormat.JSON])
    def test_output_that_is_not_json_is_refused(self, output_format: OutputFormat) -> None:
        command = a_command(output_format, file_key="f")

        with pytest.raises(SERuleEnforcerRunError):
            CommandOutputReader().files("not json {", command)

    def test_a_sarif_document_that_is_a_list_is_refused(self) -> None:
        with pytest.raises(SERuleEnforcerRunError):
            CommandOutputReader().files("[]", a_command(OutputFormat.SARIF))
