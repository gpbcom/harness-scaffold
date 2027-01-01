from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.settings.settings import SettingsFile
from hscaffold.engine.managed.pack.pack import PinnedPacks
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.registry.source.hook.entry.entry import PackHookEntry
from hscaffold.model.extension.registry.source.hook.enums import PackHookEvent, PackHookShape
from hscaffold.model.module.rule.hook.enums import HookName


class PackHookRender:
    """The hooks of the pinned hook packs, written after the harness's own into a tool's hook file (REQ-T01-12).

    Attributes:
        EVENT_HOOKS (ClassVar[Dict[PackHookEvent, HookName]]): The harness hook that runs at each generic event.
        SURFACES (ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]): By adapter ID, the hook file
            relative to the scope root, its shape, its time-out key or ``None``, and the time-out units per second.
        MATCHER_SEPARATOR (ClassVar[str]): The separator of the tool names of a matcher.
        EVERY_TOOL (ClassVar[str]): The matcher of every tool.
        packs (PinnedPacks): The pinned packs.
        settings (SettingsFile): The reader and writer of the JSON hook file.
        logger (Logger): The logger of the class.

    Notes:
        - A time-out key is set only where a file of the repository states it, so that no key is guessed. A tool
          without one gets no pack hook, and each is reported as a lack (REQ-T05-07).
        - **No content of a hook file is ever logged**, only paths, names and counts.
    """

    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {
        PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT,
        PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED,
        PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED,
        PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES,
    }
    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]] = {
        "antigravity": (".agents/hooks.json", PackHookShape.NESTED, None, 1),
        "claude-code": (".claude/settings.json", PackHookShape.NESTED, "timeout", 1),
        "codex": (".codex/hooks.json", PackHookShape.FLAT, None, 1),
        "cursor": (".cursor/hooks.json", PackHookShape.FLAT, None, 1),
        "gemini": (".gemini/settings.json", PackHookShape.NESTED, None, 1),
    }
    MATCHER_SEPARATOR: ClassVar[str] = "|"
    EVERY_TOOL: ClassVar[str] = "*"

    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None:
        """Create the render of the pack hooks.

        Args:
            packs (PinnedPacks): The pinned packs.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.packs = packs
        self.settings = SettingsFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refusal(self, adapter: AiToolAdapter, hook: PackHookEntry) -> Optional[str]:
        """Say why a tool cannot take a hook.

        Args:
            adapter (AiToolAdapter): The adapter of the tool.
            hook (PackHookEntry): The hook.

        Returns:
            Optional[str]: The reason, or ``None`` when the hook is written.

        Raises:
            SEAdapterError: If the hook mapping neither wires nor lacks the event.
        """
        mapping = adapter.hook_mapping()
        surface = self.SURFACES.get(adapter.ID)
        reason: Optional[str] = None
        if mapping is None or surface is None:
            reason = "it has no hook file for packs"
        elif isinstance(mapping.hook_event(self.EVENT_HOOKS[hook.event]), Lack):
            reason = f"it has no event for {hook.event.value}"
        elif surface[2] is None:
            reason = "no time-out setting is known for its hooks"
        elif surface[1] == PackHookShape.FLAT and hook.matcher:
            reason = "its hooks take no matcher"
        elif any(not adapter.TOOL_NAMES.get(tool) for tool in hook.matcher):
            reason = "it has no tool for part of the matcher"
        self.logger.debug("The hook %s of %s is %s.", hook.name, adapter.ID, "refused" if reason else "taken")
        return reason

    def _entry(self, adapter: AiToolAdapter, hook: PackHookEntry) -> Dict[str, JsonValue]:
        """Build the entry of one hook in the shape of the tool.

        Args:
            adapter (AiToolAdapter): The adapter of a tool that takes the hook.
            hook (PackHookEntry): The hook.

        Returns:
            Dict[str, JsonValue]: The entry.
        """
        _, shape, key, scale = self.SURFACES[adapter.ID]
        timeout: Dict[str, JsonValue] = {str(key): hook.timeout_s * scale}
        self.logger.debug("Built the entry of the hook %s for %s.", hook.name, adapter.ID)
        match shape:
            case PackHookShape.FLAT:
                return {"command": hook.command, **timeout}
            case PackHookShape.NESTED:
                names = [name for tool in hook.matcher for name in adapter.TOOL_NAMES[tool]]
                matcher = self.MATCHER_SEPARATOR.join(dict.fromkeys(names)) if names else self.EVERY_TOOL
                return {"matcher": matcher, "hooks": [{"type": "command", "command": hook.command, **timeout}]}

    ############################
    # Publicly Exposed Methods #
    ############################

    def surface(self, adapter: AiToolAdapter) -> Optional[str]:
        """Give the hook file of a tool.

        Args:
            adapter (AiToolAdapter): The adapter of the tool.

        Returns:
            Optional[str]: The path relative to the scope root, or ``None`` for a tool without one.
        """
        surface = self.SURFACES.get(adapter.ID)
        self.logger.debug("%s has %s hook file.", adapter.ID, "a" if surface else "no")
        return surface[0] if surface else None

    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str:
        """Append the pack hooks to the hook file of a tool, after the harness's own entries.

        Args:
            adapter (AiToolAdapter): The adapter of the tool.
            path (str): The path of the file, relative to the scope root.
            text (str): The rendered text.

        Returns:
            str: The text with the hooks, or ``text`` unchanged for another file or no hook to write.

        Raises:
            SESettingsFileUnparsable: If the hook file is not a JSON object.
            SEPackSourceError: When the pinned packs cannot be read.
            SEAdapterError: If the hook mapping neither wires nor lacks an event.
        """
        mapping = adapter.hook_mapping()
        if mapping is None or path != self.surface(adapter):
            self.logger.debug("%s takes no pack hook.", path)
            return text
        written = [hook for _, hook in self.packs.hooks() if self._refusal(adapter, hook) is None]
        if not written:
            self.logger.debug("No pack hook is written to %s.", path)
            return text
        data = self.settings.parse(path, text).model_dump()["data"]
        current = data.get("hooks")
        events: Dict[str, JsonValue] = dict(current) if isinstance(current, dict) else {}
        for hook in written:
            wiring = mapping.hook_event(self.EVENT_HOOKS[hook.event])
            if isinstance(wiring, Lack):
                continue
            held = events.get(wiring.event)
            entries: List[JsonValue] = list(held) if isinstance(held, list) else []
            events[wiring.event] = [*entries, self._entry(adapter, hook)]
        data["hooks"] = events
        self.logger.info("Added %d pack hooks to %s.", len(written), path)
        return self.settings.to_text(data)

    def lacks(self, adapter: AiToolAdapter) -> List[Lack]:
        """List the pack hooks a tool cannot take.

        Args:
            adapter (AiToolAdapter): The adapter of the tool.

        Returns:
            List[Lack]: One lack per hook not written, naming the pack, the hook and the tool.

        Raises:
            SEPackSourceError: When the pinned packs cannot be read.
            SEAdapterError: If the hook mapping neither wires nor lacks an event.
        """
        found: List[Lack] = []
        for pin, hook in self.packs.hooks():
            reason = self._refusal(adapter, hook)
            if reason is None:
                continue
            found.append(
                Lack(
                    capability=AdapterCapability.HOOKS,
                    replacement="Run the command of the hook by hand.",
                    message=(
                        f"The hook {hook.name} of the pack {pin.name} "
                        f"is not written for {adapter.DISPLAY_NAME}, as {reason}."
                    ),
                )
            )
        self.logger.debug("%d pack hooks are lacking for %s.", len(found), adapter.ID)
        return found
