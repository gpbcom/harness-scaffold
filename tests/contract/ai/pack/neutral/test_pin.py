from __future__ import annotations

# Standard library imports
import tomllib
from pathlib import Path
from typing import Dict

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender

PACK_NAME = "team-agents"
PLANNER_DESCRIPTION = "Plans with the accounting rules of the team. Use when a ticket touches the ledger."
PLANNER_LINE = "Plan every ledger change as two entries."
RUNNER_LINE = "Run the nightly export of the team."
CLAUDE_PLANNER = ".claude/agents/planner.md"
CODEX_PLANNER = ".codex/agents/planner.toml"


class TestPinnedAgentPack:
    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}, {"id": "codex", "scope": "project"}],
            }
        )

    def _definition(self, folder: Path, kind: str, description: str, tier: str, line: str) -> None:
        path = folder / "agent" / f"{kind}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        front = f"description: {description}\ntier: {tier}\ntools: [read, search]\nhandoff: The plan of the team.\n"
        path.write_text(f"---\n{front}---\n{line}\n", encoding="utf-8")

    def _pin(self, root: Path) -> None:
        store = PackStore(root)
        folder = store.folder(PackKind.AGENT, PACK_NAME)
        self._definition(folder, "planner", PLANNER_DESCRIPTION, "strong", PLANNER_LINE)
        self._definition(folder, "runner", "Runs the export. Use when the night comes.", "light", RUNNER_LINE)
        pin = PackPin(
            kind=PackKind.AGENT,
            name=PACK_NAME,
            source="https://example.test/team-agents.git",
            version="1.0.0",
            engine=">=0.1",
            signature=PackPin.UNSIGNED,
            hash=store.hash_of(folder),
        )
        PackLockFile().write(root, PackLock(packs=[pin]))

    def _render(self, root: Path) -> Dict[str, str]:
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(self._config())
        return {managed.path: data.decode("utf-8") for managed, data in files}

    def test_a_pinned_pack_replaces_the_default_definition_in_the_files_of_every_tool(self, tmp_path: Path) -> None:
        self._pin(tmp_path)
        texts = self._render(tmp_path)
        assert PLANNER_LINE in texts[CLAUDE_PLANNER]
        assert PLANNER_DESCRIPTION in texts[CLAUDE_PLANNER]
        codex = tomllib.loads(texts[CODEX_PLANNER])
        assert codex["description"] == PLANNER_DESCRIPTION
        assert PLANNER_LINE in codex["developer_instructions"]

    def test_the_kinds_the_pinned_pack_does_not_hold_stay_those_of_default(self, tmp_path: Path) -> None:
        plain_root = tmp_path / "plain"
        pinned_root = tmp_path / "pinned"
        plain_root.mkdir()
        pinned_root.mkdir()
        self._pin(pinned_root)
        plain = self._render(plain_root)
        pinned = self._render(pinned_root)
        assert sorted(path for path in pinned if pinned[path] != plain.get(path)) == [CLAUDE_PLANNER, CODEX_PLANNER]

    def test_a_kind_that_default_does_not_hold_is_not_rendered(self, tmp_path: Path) -> None:
        self._pin(tmp_path)
        texts = self._render(tmp_path)
        assert PLANNER_LINE in texts[CLAUDE_PLANNER]
        assert ".claude/agents/runner.md" not in texts
        assert ".codex/agents/runner.toml" not in texts
        assert not [path for path, text in texts.items() if RUNNER_LINE in text]
