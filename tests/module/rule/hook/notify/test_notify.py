from __future__ import annotations

# Standard library imports
import asyncio
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.hook import Hook
from hscaffold.module.rule.hook.notify.notify import NotifyHook


class TestNotifyHook:
    PROGRAM: ClassVar[Path] = Path(__file__).with_name("stand_in_program.py")
    MOMENT: ClassVar[datetime] = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    ALLOWED: ClassVar[HookDecision] = HookDecision(verdict=HookVerdict.ALLOW, messages=[])

    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        root = tmp_path / "demo"
        (root / ".git").mkdir(parents=True)
        return root

    @pytest.fixture
    def record(self, tmp_path: Path) -> Path:
        return tmp_path / "record.txt"

    def write_config(self, root: Path, command: Optional[List[str]] = None) -> None:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"rules": True},
        }
        if command is not None:
            words: List[JsonValue] = [*command]
            sink: Dict[str, JsonValue] = {"kind": "command", "command": words, "events": ["tool-needs-input"]}
            data["orchestrator"] = {"notify": {"sinks": [sink]}}
        (root / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def command(self, record: Path, *extra: str) -> List[str]:
        return [sys.executable, str(self.PROGRAM), str(record), *extra]

    def decide(self, root: Path) -> HookDecision:
        event = HookEvent(
            name=HookName.NOTIFY,
            tool="claude-code",
            cwd=str(root),
            paths=["private/plan.md"],
            agent_id="agent-4f9a",
            command="deploy --token planted-text",
            tool_name="PlantedTool",
        )
        return asyncio.run(NotifyHook(clock=lambda: self.MOMENT).decide(event, RuleHooksConfig()))

    def test_the_hook_is_notify_of_the_rules_module_and_fails_open(self) -> None:
        assert issubclass(NotifyHook, Hook)
        assert NotifyHook.NAME is HookName.NOTIFY
        assert NotifyHook.MODULE == "rules"
        assert NotifyHook.FAILS_CLOSED is False
        assert NotifyHook.TIME_LIMIT_S == 15.0
        assert NotifyHook.CONFIG_FILE == "harness.yaml"

    def test_without_the_notify_key_the_tool_is_allowed_and_nothing_is_sent(self, project: Path, record: Path) -> None:
        self.write_config(project)

        assert self.decide(project) == self.ALLOWED
        assert not record.exists()
        assert not (project / ".git" / "hscaffold").exists()

    def test_without_a_configuration_file_nothing_is_sent(self, project: Path) -> None:
        assert self.decide(project) == self.ALLOWED
        assert not (project / ".git" / "hscaffold").exists()

    @pytest.mark.parametrize("text", ["project: [unclosed", "project: {name: demo}\n"])
    def test_an_unusable_configuration_sends_nothing_and_is_warned_about(
        self, project: Path, text: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        (project / "harness.yaml").write_text(text, encoding="utf-8")

        with caplog.at_level(logging.WARNING):
            decision = self.decide(project)

        assert decision == self.ALLOWED
        assert not (project / ".git" / "hscaffold").exists()
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_command_sink_receives_one_notification_that_the_tool_needs_input(
        self, project: Path, record: Path
    ) -> None:
        self.write_config(project, self.command(record))

        assert self.decide(project) == self.ALLOWED

        lines = record.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 1
        sent = json.loads(lines[0])
        assert sent["event"] == "tool-needs-input"
        assert sent["project"] == "demo"
        assert sent["time"].startswith("2026-01-02T03:04:05")

    def test_the_notification_holds_no_text_of_the_event(self, project: Path, record: Path) -> None:
        self.write_config(project, self.command(record))

        self.decide(project)

        text = record.read_text(encoding="utf-8")
        for planted in ("private/plan.md", "agent-4f9a", "deploy", "planted-text", "PlantedTool"):
            assert planted not in text

    def test_a_failing_sink_still_allows_the_tool(self, project: Path, record: Path) -> None:
        self.write_config(project, self.command(record, "fail"))

        assert self.decide(project) == self.ALLOWED
        assert record.exists()
