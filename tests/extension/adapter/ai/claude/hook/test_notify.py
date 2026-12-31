from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
import hscaffold
from hscaffold.extension.adapter.ai.claude.hook.mapping import ClaudeCodeHookMapping
from hscaffold.model.extension.adapter.ai.hook.wiring.wiring import HookWiring
from hscaffold.model.module.rule.hook.enums import HookName


class TestClaudeCodeNotifyWiring:
    def test_notify_is_wired_to_the_notification_event(self) -> None:
        assert ClaudeCodeHookMapping.WIRINGS[HookName.NOTIFY] == ("Notification", None)
        assert ClaudeCodeHookMapping().hook_event(HookName.NOTIFY) == HookWiring(event="Notification", matcher=None)

    def test_the_settings_template_runs_the_notify_hook_on_a_notification(self) -> None:
        template = Path(hscaffold.__file__).parent / "conf" / "templates" / "adapter" / "ai" / "claude"
        settings = json.loads((template / "settings.json").read_text(encoding="utf-8"))

        assert settings["hooks"]["Notification"] == [
            {"hooks": [{"type": "command", "command": "hscaffold hook notify", "timeout": 15}]}
        ]
