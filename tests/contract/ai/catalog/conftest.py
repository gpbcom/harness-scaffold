from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from tests.contract.ai.headless.stand_in_tool import StandInTool


@pytest.fixture(
    params=[
        {
            "id": "claude-code",
            "executable": "claude",
            "provider": "anthropic",
            "models": "opus,sonnet,haiku",
            "kind": "effort",
            "values": "low,medium,high",
            "reasoning-arguments": "--effort {value}",
            "turn-arguments": "--max-turns {value}",
            "insert-before": "--allowedTools",
            "lacks": "rate-limit-answer",
            "reasoning-lack": "no",
            "turn-lack": "no",
        },
        {
            "id": "codex",
            "executable": "codex",
            "provider": "openai",
            "models": "gpt-5-codex,gpt-5,gpt-5-codex-mini",
            "kind": "reasoning-effort",
            "values": "low,medium,high",
            "reasoning-arguments": "-c model_reasoning_effort={value}",
            "turn-arguments": "",
            "insert-before": "-",
            "lacks": "commands,structured-output,tool-limits,rate-limit-answer,turn-limit",
            "reasoning-lack": "no",
            "turn-lack": "yes",
        },
        {
            "id": "gemini",
            "executable": "gemini",
            "provider": "google",
            "models": "gemini-2.5-pro,gemini-2.5-flash,gemini-2.5-flash-lite",
            "kind": "thinking-budget",
            "values": "1024,8192,24576",
            "reasoning-arguments": "",
            "turn-arguments": "",
            "insert-before": "",
            "lacks": "structured-output,rate-limit-answer,reasoning-levels,turn-limit,skill-invocation",
            "reasoning-lack": "yes",
            "turn-lack": "yes",
        },
        {
            "id": "cursor",
            "executable": "grok",
            "provider": "cursor",
            "models": "default,default,default",
            "kind": "",
            "values": "",
            "reasoning-arguments": "",
            "turn-arguments": "",
            "insert-before": "",
            "lacks": "structured-output,tiers,tool-limits,rate-limit-answer,"
            "reasoning-levels,turn-limit,skill-invocation",
            "reasoning-lack": "yes",
            "turn-lack": "yes",
        },
    ],
    ids=["claude-code", "codex", "gemini", "cursor"],
)
def adapter_case(request: pytest.FixtureRequest) -> Dict[str, str]:
    case: Dict[str, str] = request.param
    return case


@pytest.fixture
def adapter_type(adapter_case: Dict[str, str]) -> Type[AiToolAdapter]:
    adapters: Dict[str, Type[AiToolAdapter]] = {
        "claude-code": ClaudeCodeAdapter,
        "codex": CodexAdapter,
        "gemini": GeminiAdapter,
        "cursor": CursorAdapter,
    }
    return adapters[adapter_case["id"]]


@pytest.fixture
def stand_in_executable(adapter_case: Dict[str, str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    root = Path(__file__).resolve().parents[4]
    monkeypatch.setenv("PYTHONPATH", str(root))
    monkeypatch.setenv(StandInTool.RECORD_VARIABLE, str(tmp_path / "record.jsonl"))
    monkeypatch.setenv(StandInTool.MODE_VARIABLE, "answer")
    monkeypatch.setenv(StandInTool.TOOL_VARIABLE, adapter_case["id"])
    code = (
        "import sys; from tests.contract.ai.headless.stand_in_tool import StandInTool; StandInTool().main(sys.argv[1:])"
    )
    folder = tmp_path / "bin"
    folder.mkdir()
    name = adapter_case["executable"]
    if sys.platform == "win32":
        launcher = folder / f"{name}.cmd"
        launcher.write_text(f'@echo off\r\n"{sys.executable}" -c "{code}" %*\r\n', encoding="utf-8")
    else:
        launcher = folder / name
        launcher.write_text(f'#!/bin/sh\nexec "{sys.executable}" -c "{code}" "$@"\n', encoding="utf-8")
        launcher.chmod(0o755)
    return str(launcher)


@pytest.fixture
def adapter(adapter_type: Type[AiToolAdapter], stand_in_executable: str) -> AiToolAdapter:
    return adapter_type(executable=stand_in_executable)


@pytest.fixture
def request_builder(
    tmp_path: Path,
) -> Callable[[AgentTier, Optional[ReasoningLevel], Optional[int], List[AgentTool]], AgentRequest]:
    worktree = tmp_path / "worktree"
    worktree.mkdir()

    def build(
        tier: AgentTier, reasoning: Optional[ReasoningLevel], max_turns: Optional[int], tools: List[AgentTool]
    ) -> AgentRequest:
        return AgentRequest(
            task_id="K01",
            tier=tier,
            prompt="Do the work.",
            tools=tools,
            worktree=str(worktree),
            timeout_s=60,
            reasoning=reasoning,
            max_turns=max_turns,
        )

    return build
