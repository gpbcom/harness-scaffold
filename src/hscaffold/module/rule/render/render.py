from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Mapping, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.rendering.rendering import RuleRendering
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.setup.generation.pack.set import PackSet


class RuleRender:
    """Place the rules of a project and of its packs in the file of each chosen AI tool, shortened to its limit.

    Attributes:
        TEMPLATE_ID (ClassVar[str]): The template the manifest names for a file the rules render alone.
        HEADING (ClassVar[str]): The heading of the block.
        EMPTY_LINE (ClassVar[str]): The line of a block with no rule.
        packs (PackSet): The language packs of a configuration.
        layouts (Optional[List[RuleLayout]]): The layouts given at construction, ``None`` to take those of the adapters.
        logger (Logger): The logger of the class.

    Notes:
        - **No file is written**: the class only builds texts.
        - **A rule is never cut silently**: each one is named in the block and in a ``WARNING``.
        - **No content of a rule is logged at INFO**, only counts and keys.
    """

    TEMPLATE_ID: ClassVar[str] = "rules"
    HEADING: ClassVar[str] = "## Rules"
    EMPTY_LINE: ClassVar[str] = "No rule yet."

    def __init__(
        self,
        packs: Optional[PackSet] = None,
        layouts: Optional[Sequence[RuleLayout]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the render.

        Args:
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            layouts (Optional[Sequence[RuleLayout]]): The layouts replacing the adapters', ``None`` to use theirs.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.packs = packs if packs else PackSet()
        self.layouts: Optional[List[RuleLayout]] = list(layouts) if layouts is not None else None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _block(self, lines: Sequence[str], cut: Sequence[str], layout: RuleLayout) -> str:
        """Build the block of rules.

        Args:
            lines (Sequence[str]): The rule lines.
            cut (Sequence[str]): The keys of the rules left out.
            layout (RuleLayout): The layout of the tool.

        Returns:
            str: The block, from the start marker line to the end marker line, each line ending with a newline.
        """
        self.logger.debug("Building the block of %s with %d lines and %d cut.", layout.TOOL_ID, len(lines), len(cut))
        parts: List[str] = [layout.START_MARKER, self.HEADING, ""]
        parts.extend(lines if lines else [self.EMPTY_LINE])
        if cut:
            parts.append("")
            parts.append(
                f"> Shortened to fit the limit of {layout.BYTES_MAX} bytes of {layout.TOOL_ID}: "
                f"{len(cut)} rules left out: {', '.join(cut)}."
            )
        parts.append(layout.END_MARKER)
        return "\n".join(parts) + "\n"

    def _own_lines(self, config: HarnessConfig, project_root: Path) -> List[Tuple[str, str]]:
        """List the lines of the project's own rules.

        Args:
            config (HarnessConfig): The configuration of the project.
            project_root (Path): The root of the project.

        Returns:
            List[Tuple[str, str]]: The key and line of each own rule that is not retired.

        Raises:
            SETextFileUnreadable: If the index cannot be read.
            SERuleIndexMalformedError: If an entry of the index is malformed.
        """
        if not config.modules.rules:
            self.logger.debug("The rules module is off, so the project has no own rule.")
            return []
        settings = config.rules if config.rules else RulesConfig()
        path = project_root / settings.index_path
        if not path.exists():
            self.logger.debug("The index %s does not exist.", path)
            return []
        result: List[Tuple[str, str]] = []
        for entry in RuleIndexFile(project_root).entries(path):
            if entry.retired:
                continue
            statement = " ".join(entry.statement.splitlines())
            line = f"- **{entry.id}** **{entry.title}.** {statement} See `{settings.pages_dir}/{entry.id}.md`."
            result.append((entry.id, line))
        return result

    def _pack_lines(self, config: HarnessConfig) -> List[Tuple[str, str]]:
        """List the lines of the rules of the chosen language packs.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            List[Tuple[str, str]]: The key and line of each pack rule.
        """
        result: List[Tuple[str, str]] = []
        for pack in self.packs.packs(config):
            pack_id = pack.describe().id
            off = config.rules.off_rules(pack_id) if config.rules else []
            for rule in pack.rules():
                if rule.name in off:
                    self.logger.debug("The rule %s of %s is turned off.", rule.name, pack_id)
                    continue
                key = f"{pack_id}:{rule.name}"
                result.append((key, f"- **{key}** {rule.statement}"))
            self.logger.debug("Read the rules of the pack %s.", pack_id)
        return result

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, config: HarnessConfig, project_root: Path) -> List[Tuple[str, str]]:
        """List the rule lines of a project.

        Args:
            config (HarnessConfig): The configuration of the project.
            project_root (Path): The root of the project.

        Returns:
            List[Tuple[str, str]]: The key and Markdown line of each rule, the own ones first.

        Raises:
            SETextFileUnreadable: If the index cannot be read.
            SERuleIndexMalformedError: If an entry of the index is malformed.
        """
        own = self._own_lines(config, project_root)
        packed = self._pack_lines(config)
        self.logger.info("Listed %d own rules and %d pack rules.", len(own), len(packed))
        return own + packed

    def layout(self, tool_id: str, offered: Sequence[RuleLayout] = ()) -> Optional[RuleLayout]:
        """Find the layout of a tool.

        Args:
            tool_id (str): The adapter ID of the tool.
            offered (Sequence[RuleLayout]): The layouts of the loaded adapters, used when none was injected.

        Returns:
            Optional[RuleLayout]: The layout, ``None`` when the tool has none.
        """
        for candidate in self.layouts if self.layouts is not None else offered:
            if tool_id == candidate.TOOL_ID:
                return candidate
        self.logger.warning("The tool %s has no rule layout, so its rules are not rendered.", tool_id)
        return None

    def rendering(self, layout: RuleLayout, lines: Sequence[Tuple[str, str]], existing: Optional[str]) -> RuleRendering:
        """Render the rules for one tool.

        Args:
            layout (RuleLayout): The layout of the tool.
            lines (Sequence[Tuple[str, str]]): The key and line of each rule.
            existing (Optional[str]): The text of the tool's file, ``None`` when it does not exist.

        Returns:
            RuleRendering: The file, its text and the keys of the rules left out.
        """
        kept = list(lines)
        dropped: List[str] = []
        text = layout.place(existing, self._block([line for _, line in kept], dropped, layout))
        while not layout.fits(text) and kept:
            dropped.insert(0, kept.pop()[0])
            text = layout.place(existing, self._block([line for _, line in kept], dropped, layout))
        if dropped:
            self.logger.warning(
                "Shortened the rules of %s to %s bytes: %d rules left out: %s.",
                layout.TOOL_ID,
                layout.BYTES_MAX,
                len(dropped),
                ", ".join(dropped),
            )
        self.logger.debug("Rendered %d rules for %s.", len(kept), layout.TOOL_ID)
        return RuleRendering(tool=layout.TOOL_ID, path=layout.PATH, text=text, cut=dropped, bytes_max=layout.BYTES_MAX)

    def renderings(
        self,
        config: HarnessConfig,
        tool_id: str,
        scope: AiToolScope,
        project_root: Path,
        texts: Mapping[str, str],
        offered: Sequence[RuleLayout] = (),
    ) -> List[RuleRendering]:
        """Render the rules for a tool and for the other chosen tools whose file is present.

        Args:
            config (HarnessConfig): The configuration of the project.
            tool_id (str): The adapter ID of the tool.
            scope (AiToolScope): The scope of the tool.
            project_root (Path): The root of the project.
            texts (Mapping[str, str]): The text of each existing file, by path.
            offered (Sequence[RuleLayout]): The layouts of the loaded adapters, used when none was injected.

        Returns:
            List[RuleRendering]: The renderings, sorted by path.

        Raises:
            SETextFileUnreadable: If the index cannot be read.
            SERuleIndexMalformedError: If an entry of the index is malformed.
        """
        chosen = [tool.id.value for tool in config.ai_tools]
        if scope == AiToolScope.GLOBAL or tool_id not in chosen:
            self.logger.debug("No rules to render for %s.", tool_id)
            return []
        wanted: List[RuleLayout] = []
        own = self.layout(tool_id, offered)
        if own is not None:
            wanted.append(own)
        for other in self.layouts if self.layouts is not None else offered:
            if tool_id != other.TOOL_ID and other.TOOL_ID in chosen and other.PATH in texts:
                wanted.append(other)
        if not wanted:
            return []
        lines = self.lines(config, project_root)
        result = [self.rendering(item, lines, texts.get(item.PATH)) for item in wanted]
        self.logger.info("Rendered the rules for %d files.", len(result))
        return sorted(result, key=lambda item: item.path)
