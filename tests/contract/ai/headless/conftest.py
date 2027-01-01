from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.claude.sandbox.sandbox import ClaudeCodeSandbox
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from tests.contract.ai.headless.stand_in_tool import StandInTool


@pytest.fixture(
    params=[
        {
            "id": "claude-code",
            "display": "Claude Code",
            "executable": "claude",
            "first": "-p",
            "model": "yes",
            "limit-option": "--allowedTools",
            "read-only": "Read,Grep,Glob",
            "editing": "Read,Grep,Glob,Edit,Write,Bash",
            "lacks": "",
        },
        {
            "id": "codex",
            "display": "Codex",
            "executable": "codex",
            "first": "exec",
            "model": "yes",
            "limit-option": "--sandbox",
            "read-only": "read-only",
            "editing": "workspace-write",
            "lacks": "structured-output,tool-limits",
        },
        {
            "id": "gemini",
            "display": "Gemini CLI",
            "executable": "gemini",
            "first": "-p",
            "model": "yes",
            "limit-option": "--allowed-tools",
            "read-only": "read_file,read_many_files,list_directory,glob,search_file_content",
            "editing": "read_file,read_many_files,list_directory,glob,search_file_content,replace,write_file,"
            "run_shell_command",
            "lacks": "structured-output",
        },
        {
            "id": "cursor",
            "display": "Cursor",
            "executable": "grok",
            "first": "-p",
            "model": "no",
            "limit-option": "",
            "read-only": "",
            "editing": "",
            "lacks": "structured-output,tiers,tool-limits",
        },
    ],
    ids=["claude-code", "codex", "gemini", "cursor"],
)
def tool_case(request: pytest.FixtureRequest) -> Dict[str, str]:
    case: Dict[str, str] = request.param
    return case


@pytest.fixture
def adapter_type(tool_case: Dict[str, str]) -> Type[AiToolAdapter]:
    adapters: Dict[str, Type[AiToolAdapter]] = {
        "claude-code": ClaudeCodeAdapter,
        "codex": CodexAdapter,
        "gemini": GeminiAdapter,
        "cursor": CursorAdapter,
    }
    return adapters[tool_case["id"]]


@pytest.fixture
def record_path(tmp_path: Path) -> Path:
    return tmp_path / "record.jsonl"


@pytest.fixture
def worktree_folder(tmp_path: Path) -> Path:
    folder = tmp_path / "worktree"
    folder.mkdir()
    return folder


@pytest.fixture
def stand_in_environment(tool_case: Dict[str, str], record_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = Path(__file__).resolve().parents[4]
    monkeypatch.setenv("PYTHONPATH", str(root))
    monkeypatch.setenv(StandInTool.RECORD_VARIABLE, str(record_path))
    monkeypatch.setenv(StandInTool.MODE_VARIABLE, "answer")
    monkeypatch.setenv(StandInTool.TOOL_VARIABLE, tool_case["id"])


@pytest.fixture
def stand_in_executable(tool_case: Dict[str, str], tmp_path: Path, stand_in_environment: None) -> str:
    code = (
        "import sys; from tests.contract.ai.headless.stand_in_tool import StandInTool; StandInTool().main(sys.argv[1:])"
    )
    folder = tmp_path / "bin"
    folder.mkdir()
    name = tool_case["executable"]
    if sys.platform == "win32":
        launcher = folder / f"{name}.cmd"
        launcher.write_text(f'@echo off\r\n"{sys.executable}" -c "{code}" %*\r\n', encoding="utf-8")
    else:
        launcher = folder / name
        launcher.write_text(f'#!/bin/sh\nexec "{sys.executable}" -c "{code}" "$@"\n', encoding="utf-8")
        launcher.chmod(0o755)
    return str(launcher)


@pytest.fixture
def claude_sandbox(tmp_path: Path) -> ClaudeCodeSandbox:
    """An available sandbox, so that the expected arguments do not depend on what the machine has installed."""
    folder = tmp_path / "programs"
    folder.mkdir()
    for name in ("bwrap", "socat"):
        for program in (folder / name, folder / f"{name}.cmd"):
            program.write_text("#!/bin/sh\n", encoding="utf-8")
            program.chmod(0o755)
    return ClaudeCodeSandbox(platform="linux", search_path=str(folder))


@pytest.fixture
def headless_adapter(
    adapter_type: Type[AiToolAdapter], stand_in_executable: str, claude_sandbox: ClaudeCodeSandbox
) -> AiToolAdapter:
    if adapter_type is ClaudeCodeAdapter:
        return ClaudeCodeAdapter(executable=stand_in_executable, sandbox=claude_sandbox)
    return adapter_type(executable=stand_in_executable)


@pytest.fixture
def missing_adapter(adapter_type: Type[AiToolAdapter], tool_case: Dict[str, str], tmp_path: Path) -> AiToolAdapter:
    return adapter_type(executable=str(tmp_path / "nowhere" / tool_case["executable"]))
