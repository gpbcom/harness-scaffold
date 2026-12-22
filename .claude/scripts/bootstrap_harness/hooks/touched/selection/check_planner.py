from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_tools import CheckTools
from bootstrap_harness.hooks.touched.models.planned_check import PlannedCheck
from bootstrap_harness.hooks.touched.selection.check_selectors import CheckSelectors
from bootstrap_harness.hooks.touched.selection.done_history import DoneHistory
from bootstrap_harness.hooks.touched.worker_changes import WorkerChanges
from bootstrap_harness.models.json_types import JsonTypes


class CheckPlanner:
    """The plan of the checks a worker's own changes call for, from the catalogue ``layer-checks.json`` (TKT-13).

    Attributes:
        CATALOGUE (str): The catalogue, relative to the worktree.
        DOCUMENTATION (re.Pattern[str]): A file of documentation: Markdown, ``docs/``, a ``README``, a ``.graphify/``
            graph.
        EMPTY_CATALOGUE (JsonTypes.Object): The catalogue when none can be found.
        fallback_catalogue (Path): The catalogue beside the hook, read when the worktree has none.
        selectors (CheckSelectors): The selectors of the rules.
        done (DoneHistory): Tells which tickets are done (TKT-23).
        logger (Logger): Logger instance.

    Notes:
        - A rule picks the files it checks with a ``match`` regex, a ``select`` selector, or both; its ``run`` holds
          ``{1}``, ``{2}``... for the captured groups, ``{files}`` for its files and ``{basetemp}`` for pytest's
          folder beside a clean tree (none in a worktree).
        - **A change made only of tests (Markdown aside) runs no test**: it loads them, since the tests are written
          first (TKT-4) and an import of code not written yet is expected.
        - A rule with ``builtin`` is checked by ``BuiltinChecks``, never planned here.
        - A rule with ``unless`` is left out when that path exists in the worktree: ``pnpm install`` runs only where
          ``node_modules`` does not exist yet, never again at every stop.
        - **A rule with ``unless_done`` is left out for a ticket that is done** (``DoneHistory``, TKT-23): its value,
          such as ``{1}``, names the ticket. A done ticket's ``PLAN.md`` is history, never run again: T5.31's K19
          restyled the icons of every ``docs/tickets/*/`` page and was sent back twice, as the plans of T0.05 to T5.05
          list paths from before the ``folder-names`` rule (L-156).
        - **A change made only of documentation runs nothing** (``only_documentation``): Markdown, ``docs/``, a
          ``README`` and the ``.graphify/`` graphs. On 2026-12-01 a doc-writer's ``.md`` under ``.claude/`` ran the
          whole repository suite, as CI's ``repository`` flag selects it.
    """

    CATALOGUE: ClassVar[str] = ".claude/hooks/layer-checks.json"
    DOCUMENTATION: ClassVar[re.Pattern[str]] = re.compile(r"\.md$|^docs/|(^|/)README[^/]*$|(^|/)\.graphify/")
    EMPTY_CATALOGUE: ClassVar[JsonTypes.Object] = {"max_blocks": 2, "rules": []}

    def __init__(
        self,
        fallback_catalogue: Path,
        selectors: CheckSelectors,
        done: Optional[DoneHistory] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the planner.

        Args:
            fallback_catalogue (Path): The catalogue beside the hook.
            selectors (CheckSelectors): The selectors of the rules.
            done (Optional[DoneHistory]): Tells which tickets are done. Defaults to one on the selectors' notes.
            logger (Optional[Logger]): Logger instance.
        """
        self.fallback_catalogue = fallback_catalogue
        self.selectors = selectors
        self.done = done if done else DoneHistory(selectors.notes)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _substitute(self, text: str, groups: Tuple[str, ...]) -> str:
        """Replace ``{1}``, ``{2}``... with the captured groups.

        Args:
            text (str): The text of a rule.
            groups (Tuple[str, ...]): The captured groups.

        Returns:
            str: The text with the groups put in.
        """
        for number, value in enumerate(groups, start=1):
            text = text.replace(f"{{{number}}}", value)
        self.logger.debug("Put %d captured groups in the text of a rule.", len(groups))
        return text

    def _expand_item(
        self, item: str, captured: Tuple[str, ...], members: List[str], root: Path, checks: Optional[CheckTools]
    ) -> List[str]:
        """Expand one item of a rule's ``run``: ``{files}``, ``{basetemp}``, or text.

        Args:
            item (str): The item.
            captured (Tuple[str, ...]): The captured groups.
            members (List[str]): The files of the group.
            root (Path): The tree checked.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            List[str]: The words the item becomes; ``{basetemp}`` gives none outside a clean tree.
        """
        if item == "{files}":
            return list(members)
        if item == "{basetemp}":
            if checks is None or not root.name.startswith(checks.trees.TREE_PREFIX):
                self.logger.debug("The tree %s is no clean tree: {basetemp} gives no words.", root.name)
                return []
            folder = checks.trees.pytest_temp(root)
            folder.mkdir(parents=True, exist_ok=True)
            return ["--basetemp", str(folder / re.sub(r"[^\w.-]+", "-", "-".join(captured) or "hook"))]
        return [self._substitute(item, captured)]

    ############################
    # Publicly Exposed Methods #
    ############################

    def catalogue(self, top: Path) -> JsonTypes.Object:
        """Load the catalogue of the worktree, else the one beside the hook.

        Args:
            top (Path): The worktree.

        Returns:
            JsonTypes.Object: The catalogue: ``max_blocks`` and ``rules``.
        """
        for path in (top / self.CATALOGUE, self.fallback_catalogue):
            if path.is_file():
                self.logger.debug("Read the catalogue %s.", path)
                loaded: JsonTypes.Object = json.loads(path.read_text(encoding="utf-8"))
                return loaded
        return dict(self.EMPTY_CATALOGUE)

    def only_documentation(self, files: List[str]) -> bool:
        """Tell whether a change is made only of documentation, for which the hook runs nothing.

        Args:
            files (List[str]): The worker's files.

        Returns:
            bool: ``True`` when every file is Markdown, under ``docs/``, a ``README`` or a ``.graphify/`` graph.
        """
        return bool(files) and all(self.DOCUMENTATION.search(name) for name in files)

    def only_tests(self, files: List[str]) -> bool:
        """Tell whether a change is made only of tests, Markdown aside: the tests are written first (TKT-4).

        Args:
            files (List[str]): The worker's files.

        Returns:
            bool: ``True`` when it holds tests and nothing but tests and Markdown.
        """
        pattern = WorkerChanges.TESTS_PATTERN
        tests = [name for name in files if pattern.search(name)]
        only = bool(tests) and all(pattern.search(name) or name.endswith(".md") for name in files)
        self.logger.debug("%d of %d files are tests: only tests is %s.", len(tests), len(files), only)
        return only

    def plan_commands(
        self, root: Path, rules: List[JsonTypes.Object], files: List[str], checks: Optional[CheckTools] = None
    ) -> List[PlannedCheck]:
        """Return the commands to run, in rule order, without duplicates.

        Args:
            root (Path): The tree checked.
            rules (List[JsonTypes.Object]): The rules of the catalogue.
            files (List[str]): The worker's files.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            List[PlannedCheck]: The commands.
        """
        tests_only = self.only_tests(files)
        commands: List[PlannedCheck] = []
        for rule in rules:
            if rule.get("builtin") or (rule.get("skip_when_only_tests") and tests_only):
                continue
            if rule.get("only_when_only_tests") and not tests_only:
                continue
            groups: Dict[Tuple[str, ...], List[str]] = {}
            if rule.get("match"):
                for file in files:
                    found = re.search(str(rule["match"]), file)
                    if found:
                        groups.setdefault(found.groups(), []).append(file)
            if rule.get("select"):
                for captured, members in self.selectors.select(str(rule["select"]), root, files, checks).items():
                    groups.setdefault(captured, []).extend(m for m in members if m not in groups.get(captured, []))
            for captured, members in groups.items():
                needs = rule.get("needs")
                if needs and not (root / self._substitute(str(needs), captured)).exists():
                    continue
                unless = rule.get("unless")
                if unless and (root / self._substitute(str(unless), captured)).exists():
                    continue
                unless_done = rule.get("unless_done")
                if unless_done and self.done.is_done(root, self._substitute(str(unless_done), captured)):
                    continue
                argv: List[str] = []
                for item in list(rule["run"]):  # type: ignore[call-overload]
                    argv.extend(self._expand_item(str(item), captured, members, root, checks))
                raw_env = rule.get("env")
                env = (
                    {str(k): self._substitute(str(v), captured) for k, v in raw_env.items()}
                    if isinstance(raw_env, dict)
                    else {}
                )
                command = PlannedCheck(
                    self._substitute(str(rule["name"]), captured), argv, env, str(rule.get("classify", ""))
                )
                if all(command[:2] != (name, args) for name, args, _, _ in commands):
                    commands.append(command)
        self.logger.debug("Planned %d checks for %d files.", len(commands), len(files))
        return commands
