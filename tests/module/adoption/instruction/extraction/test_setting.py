from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.instruction.extraction.extraction import InstructionExtraction
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.module.adoption.instruction.extraction.extraction import InstructionExtractor
from hscaffold.module.adoption.scan.scan import ProjectScan

SECRET = "sk-ant-api03-Zq8vT1mN4xR7bW2kL9pD5sH3"
INSTRUCTION = "Keep functions short."


def nested_hooks(event: str, command: str) -> str:
    return (
        "{\n"
        '  "hooks": {\n'
        f'    "{event}": [\n'
        "      {\n"
        '        "matcher": "*",\n'
        '        "hooks": [\n'
        "          {\n"
        '            "type": "command",\n'
        f'            "command": "{command}"\n'
        "          }\n"
        "        ]\n"
        "      }\n"
        "    ]\n"
        "  }\n"
        "}\n"
    )


def flat_hooks(event: str, command: str) -> str:
    return f'{{\n  "hooks": {{\n    "{event}": [\n      {{\n        "command": "{command}"\n      }}\n    ]\n  }}\n}}\n'


def with_deny(settings: str, key: str, name: str, action: str) -> str:
    block = f'{{\n  "{key}": {{\n    "{name}": [\n      "{action}"\n    ]\n  }},\n'
    return block + settings.removeprefix("{\n")


def sample(
    tool: str, command: str = "hscaffold hook guard-git", action: Optional[str] = None
) -> Tuple[str, Dict[str, str], Optional[Tuple[str, str]], Optional[Tuple[str, str]]]:
    """Give a tool's instruction file, its other files, and the (file, value) of its denied action and of its hook."""
    match tool:
        case "claude-code":
            denied = action or "Bash(git push:*)"
            settings = with_deny(nested_hooks("PreToolUse", command), "permissions", "deny", denied)
            path = ".claude/settings.json"
            return ("CLAUDE.md", {path: settings}, (path, denied), (path, command))
        case "codex":
            files = {
                ".codex/config.toml": 'approval_policy = "on-request"\nsandbox_mode = "workspace-write"\n',
                ".codex/hooks.json": flat_hooks("PreToolUse", command),
            }
            return ("AGENTS.md", files, None, (".codex/hooks.json", command))
        case "gemini":
            denied = action or "run_shell_command(git push)"
            settings = with_deny(nested_hooks("BeforeTool", command), "tools", "exclude", denied)
            path = ".gemini/settings.json"
            return ("GEMINI.md", {path: settings}, (path, denied), (path, command))
        case "antigravity":
            path = ".agents/hooks.json"
            return ("AGENTS.md", {path: nested_hooks("BeforeTool", command)}, None, (path, command))
        case "cursor":
            denied = action or "git push"
            files = {
                ".grok/config.toml": f'[permission]\ndeny = [\n  "{denied}",\n]\n',
                ".cursor/hooks.json": flat_hooks("beforeShellExecution", command),
            }
            return ("AGENTS.md", files, (".grok/config.toml", denied), (".cursor/hooks.json", command))
        case _:
            denied = action or "git push*"
            settings = f'{{\n  "permission": {{\n    "bash": {{\n      "{denied}": "deny"\n    }}\n  }}\n}}\n'
            return ("AGENTS.md", {"opencode.json": settings}, ("opencode.json", denied), None)


TOOLS = ["claude-code", "codex", "gemini", "antigravity", "cursor", "opencode"]
BROKEN_FILES = {
    "claude-code": ".claude/settings.json",
    "codex": ".codex/config.toml",
    "gemini": ".gemini/settings.json",
    "antigravity": ".agents/hooks.json",
    "cursor": ".grok/config.toml",
    "opencode": "opencode.json",
}


def a_project(root: Path, tool_files: Dict[str, str], instruction: str, line_end: str = "\n") -> Path:
    files = {instruction: f"- {INSTRUCTION}\n", **tool_files}
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.replace("\n", line_end).encode("utf-8"))
    return root


def extracted(root: Path) -> InstructionExtraction:
    scan = asyncio.run(ProjectScan(root, Registry()).scan())
    return InstructionExtractor(root, Registry()).extract(scan, [])


def line_of(text: str, value: str) -> int:
    return next(number for number, line in enumerate(text.split("\n"), 1) if value in line)


def cited_at(rules: List[ExtractedRule], path: str, line: int) -> ExtractedRule:
    matching = [
        rule
        for rule in rules
        if any((source.path, source.line_start, source.line_end) == (path, line, None) for source in rule.sources)
    ]
    assert len(matching) == 1, f"expected one rule at {path}:{line} in {[rule.statement for rule in rules]}"
    return matching[0]


class TestSettingExtraction:
    @pytest.mark.parametrize("line_end", ["\n", "\r\n"], ids=["lf", "crlf"])
    @pytest.mark.parametrize("tool", TOOLS)
    def test_the_instruction_each_denied_action_and_each_hook_are_rules_citing_their_lines(
        self, tmp_path: Path, tool: str, line_end: str
    ) -> None:
        instruction, files, deny, hook = sample(tool)
        extraction = extracted(a_project(tmp_path, files, instruction, line_end))

        written = cited_at(extraction.rules, instruction, 1)
        assert written.statement == INSTRUCTION
        expected = 1
        if deny is not None:
            path, action = deny
            denied = cited_at(extraction.rules, path, line_of(files[path], action))
            assert action in denied.statement
            assert denied.enforcers == []
            assert denied.enforced is False
            expected += 1
        if hook is not None:
            path, command = hook
            hooked = cited_at(extraction.rules, path, line_of(files[path], command))
            assert command in hooked.enforcers
            assert hooked.enforced is True
            expected += 1
        assert len(extraction.rules) == expected
        cited = {source.path for rule in extraction.rules for source in rule.sources}
        assert cited - {instruction} <= set(extraction.files_read)
        assert extraction.gaps == []

    @pytest.mark.parametrize("tool", TOOLS)
    def test_a_secret_in_a_settings_or_hook_file_is_in_no_rule_source_gap_or_log(
        self, tmp_path: Path, tool: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        if sample(tool)[3] is None:
            instruction, files, deny, hook = sample(tool, action=f"curl {SECRET}*")
        else:
            instruction, files, deny, hook = sample(tool, command=f"notify --token={SECRET}")
        root = a_project(tmp_path, files, instruction)
        caplog.set_level(logging.DEBUG)

        extraction = extracted(root)

        holder, value = hook or deny or ("", "")
        cited_at(extraction.rules, holder, line_of(files[holder], value))
        assert SECRET not in extraction.model_dump_json()
        assert SECRET not in caplog.text

    @pytest.mark.parametrize(
        ("content", "reason"),
        [(b"{not valid\n", "unparsable"), (b"\x00\x01\x02\n", "binary")],
        ids=["unparsable", "binary"],
    )
    @pytest.mark.parametrize("tool", TOOLS)
    def test_a_settings_file_that_cannot_be_read_is_a_gap_and_the_run_goes_on(
        self, tmp_path: Path, tool: str, content: bytes, reason: str
    ) -> None:
        instruction, files, _, _ = sample(tool)
        root = a_project(tmp_path, files, instruction)
        broken = BROKEN_FILES[tool]
        (root / broken).write_bytes(content)

        extraction = extracted(root)

        assert (broken, InstructionGapReason(reason)) in [(gap.path, gap.reason) for gap in extraction.gaps]
        assert INSTRUCTION in [rule.statement for rule in extraction.rules]
