from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.render.render import AdapterFileRender
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.hook.wiring.wiring import HookWiring
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.module.rule.hook.enums import HookName
from tests.contract.ai.content.helpers import (
    ADAPTERS,
    HOOK_COMMAND,
    HOOK_NAME,
    HOOK_TIMEOUT_S,
    at,
    hook_files,
    listing,
    rendered_files,
    table,
)

EVENT_HOOKS = {
    "before-tool": HookName.GUARD_GIT,
    "after-edit": HookName.FORMAT_EDITED,
    "agent-end": HookName.CHECK_TOUCHED,
    "session-start": HookName.SYNC_BRANCHES,
}


class TestPackHookContract:
    def _pack_lacks(self, root: Path, adapter: AiToolAdapter) -> List[Lack]:
        return [lack for lack in AdapterFileRender(root).lacks(adapter) if HOOK_NAME in lack.message]

    def _written(self, files: Dict[str, str]) -> List[str]:
        return [path for path, text in files.items() if HOOK_COMMAND in text]

    def _command_of(self, entry: Dict[str, JsonValue]) -> JsonValue:
        return at(entry, "hooks", 0, "command") if "hooks" in entry else entry["command"]

    def _assert_reported(self, root: Path, adapter: AiToolAdapter) -> None:
        lacks = self._pack_lacks(root, adapter)
        assert [lack.capability for lack in lacks] == [AdapterCapability.HOOKS]
        assert "team-pack" in lacks[0].message
        assert adapter.DISPLAY_NAME in lacks[0].message or adapter.ID in lacks[0].message

    def _assert_after_the_guards(
        self, adapter: AiToolAdapter, event: str, files: Dict[str, str], bare: Dict[str, str]
    ) -> Dict[str, JsonValue]:
        written = self._written(files)
        assert len(written) == 1, f"the hook is written once, on the one surface: {written}"
        mapping = adapter.hook_mapping()
        assert mapping is not None
        wiring = mapping.hook_event(EVENT_HOOKS[event])
        assert isinstance(wiring, HookWiring)
        entries = listing(at(json.loads(files[written[0]]), "hooks", wiring.event))
        own = table(at(json.loads(bare[written[0]]), "hooks")).get(wiring.event, [])
        assert entries[:-1] == own
        last = table(entries[-1])
        assert self._command_of(last) == HOOK_COMMAND
        return last

    @pytest.mark.parametrize("adapter_name", ["claude", "codex", "gemini", "cursor"])
    def test_the_hook_is_written_after_the_guards_or_its_lack_reported(
        self,
        adapter_name: str,
        installed_root: Callable[[str, Dict[str, str]], Path],
        bare_root: Path,
        harness_config: HarnessConfig,
    ) -> None:
        root = installed_root("hook", hook_files())
        adapter = ADAPTERS[adapter_name]()
        files = rendered_files(root, adapter, harness_config)
        if not self._written(files):
            self._assert_reported(root, adapter)
            return
        self._assert_after_the_guards(adapter, "before-tool", files, rendered_files(bare_root, adapter, harness_config))
        assert self._pack_lacks(root, adapter) == []

    @pytest.mark.parametrize(
        ("event", "matcher", "expected_matcher"),
        [
            ("before-tool", None, "*"),
            ("after-edit", ["edit", "write"], "Edit|Write"),
            ("agent-end", None, "*"),
            ("session-start", None, "*"),
        ],
    )
    def test_claude_is_given_the_hook_of_every_event_after_its_own(
        self,
        event: str,
        matcher: Optional[List[str]],
        expected_matcher: str,
        installed_root: Callable[[str, Dict[str, str]], Path],
        bare_root: Path,
        harness_config: HarnessConfig,
    ) -> None:
        root = installed_root("hook", hook_files(event, matcher))
        adapter = ADAPTERS["claude"]()
        files = rendered_files(root, adapter, harness_config)
        bare = rendered_files(bare_root, adapter, harness_config)
        entry = self._assert_after_the_guards(adapter, event, files, bare)
        assert entry == {
            "matcher": expected_matcher,
            "hooks": [{"type": "command", "command": HOOK_COMMAND, "timeout": HOOK_TIMEOUT_S}],
        }
        assert self._pack_lacks(root, adapter) == []

    @pytest.mark.parametrize(
        ("adapter_name", "event", "matcher"),
        [
            ("opencode", "before-tool", None),
            ("opencode", "after-edit", None),
            ("opencode", "agent-end", None),
            ("opencode", "session-start", None),
            ("antigravity", "before-tool", None),
            ("antigravity", "after-edit", None),
            ("codex", "agent-end", None),
            ("codex", "session-start", None),
            ("gemini", "agent-end", None),
            ("gemini", "session-start", None),
            ("cursor", "session-start", None),
            ("codex", "after-edit", ["edit"]),
            ("cursor", "after-edit", ["edit"]),
        ],
    )
    def test_a_hook_the_tool_cannot_run_is_a_reported_lack_and_is_not_written(
        self,
        adapter_name: str,
        event: str,
        matcher: Optional[List[str]],
        installed_root: Callable[[str, Dict[str, str]], Path],
        harness_config: HarnessConfig,
    ) -> None:
        root = installed_root("hook", hook_files(event, matcher))
        adapter = ADAPTERS[adapter_name]()
        assert self._written(rendered_files(root, adapter, harness_config)) == []
        self._assert_reported(root, adapter)
