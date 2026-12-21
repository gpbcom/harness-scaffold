from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering


class HookRuleReader:
    """The reader that turns pre-commit hooks and the files of the Git hook folders into extracted rules.

    Attributes:
        PRE_COMMIT (ClassVar[str]): The path of the pre-commit configuration.
        HOOK_FOLDERS (ClassVar[Tuple[str, ...]]): The folders of hooks kept in the repository.
        USER_HOOKS (ClassVar[str]): The folder of the hooks installed per user.
        READ_BY (ClassVar[str]): The id given as the reader of every source.
        USER_HOOKS_REASON (ClassVar[str]): Why the hooks installed per user are not read.
        root (Path): The project root.
        numbering (RuleNumbering): The counter of rule ids.
        logger (Logger): The logger of the reader.

    Notes:
        - **A hook is read as UTF-8 text and never run.**
        - An unreadable source is a gap and never an exception.
        - Only the names of the hooks are kept, never their content.
    """

    PRE_COMMIT: ClassVar[str] = ".pre-commit-config.yaml"
    HOOK_FOLDERS: ClassVar[Tuple[str, ...]] = (".githooks", ".husky")
    USER_HOOKS: ClassVar[str] = ".git/hooks"
    READ_BY: ClassVar[str] = "hscaffold"
    USER_HOOKS_REASON: ClassVar[str] = "Hooks installed per user are outside the repository and are not read."

    def __init__(self, root: Path, numbering: RuleNumbering, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): The project root.
            numbering (RuleNumbering): The counter of rule ids.
            logger (Optional[Logger]): The logger of the reader.
        """
        self.root = root
        self.numbering = numbering
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _gap(self, subject: str, reason: str) -> ScanGap:
        """Build the gap of one hook source.

        Args:
            subject (str): The path of the source.
            reason (str): Why it is not read.

        Returns:
            ScanGap: The gap.
        """
        return ScanGap(kind=GapKind.NOT_READ, part=ScanPart.HOOK, subject=subject, reason=reason)

    def _rule(
        self, statement: str, enforcer: str, path: str, line_start: int, line_end: Optional[int], tool: str
    ) -> ExtractedRule:
        """Build one hook rule.

        Args:
            statement (str): The statement of the rule.
            enforcer (str): The enforcer of the rule.
            path (str): The relative path of the source.
            line_start (int): The first line of the hook.
            line_end (Optional[int]): The last line of the hook.
            tool (str): The name of the hook.

        Returns:
            ExtractedRule: The rule.
        """
        self.logger.debug("Building the rule of the hook %s.", tool)
        source = RuleSource(
            kind=RuleSourceKind.HOOK,
            path=path,
            line_start=line_start,
            line_end=line_end,
            read_by=self.READ_BY,
            tool=tool,
        )
        return ExtractedRule(
            id=self.numbering.take(),
            statement=statement,
            origin=ExtractedRuleOrigin.HOOK,
            sources=[source],
            enforcers=[enforcer],
            enforced=True,
        )

    def _line_of(self, node: yaml.Node) -> int:
        """Give the 1-based line of a YAML node.

        Args:
            node (yaml.Node): The node.

        Returns:
            int: Its first line.
        """
        return int(node.start_mark.line) + 1

    def _hooks(self, root: yaml.Node) -> Tuple[List[Tuple[str, int]], Optional[str]]:
        """List the hooks of a composed pre-commit configuration.

        Args:
            root (yaml.Node): The root node of the document.

        Returns:
            Tuple[List[Tuple[str, int]], Optional[str]]: The id and the line of each hook, and the reason the shape
                is wrong, ``None`` when it is right.
        """
        self.logger.debug("Reading the hooks of the pre-commit configuration.")
        wrong = f"The file is not a pre-commit configuration at line {self._line_of(root)}."
        if not isinstance(root, yaml.MappingNode):
            return [], wrong
        repos = [value for key, value in root.value if getattr(key, "value", None) == "repos"]
        if not repos:
            return [], wrong
        if not isinstance(repos[0], yaml.SequenceNode):
            return [], f"The repos are not a list at line {self._line_of(repos[0])}."
        found: List[Tuple[str, int]] = []
        for repo in repos[0].value:
            lists = (
                [v for k, v in repo.value if getattr(k, "value", None) == "hooks"]
                if isinstance(repo, yaml.MappingNode)
                else []
            )
            if not lists or not isinstance(lists[0], yaml.SequenceNode):
                return [], f"The hooks are not a list at line {self._line_of(lists[0] if lists else repo)}."
            for hook in lists[0].value:
                ids = (
                    [v for k, v in hook.value if getattr(k, "value", None) == "id"]
                    if isinstance(hook, yaml.MappingNode)
                    else []
                )
                if not ids or not isinstance(ids[0], yaml.ScalarNode) or not str(ids[0].value).strip():
                    return [], f"A hook has no id at line {self._line_of(hook)}."
                found.append((str(ids[0].value).strip(), self._line_of(ids[0])))
        return found, None

    def _read_pre_commit(self) -> Tuple[List[ExtractedRule], List[ScanGap]]:
        """Read the pre-commit configuration.

        Returns:
            Tuple[List[ExtractedRule], List[ScanGap]]: One rule per hook, or one gap when it cannot be read.
        """
        try:
            text = (self.root / self.PRE_COMMIT).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.warning("Cannot read %s: %s.", self.PRE_COMMIT, type(error).__name__)
            return [], [self._gap(self.PRE_COMMIT, f"The file cannot be read: {type(error).__name__}.")]
        try:
            node = yaml.compose(text, Loader=yaml.SafeLoader)
        except yaml.YAMLError as error:
            mark = getattr(error, "problem_mark", None)
            line = int(mark.line) + 1 if mark is not None else 1
            self.logger.warning("%s is no valid YAML at line %d.", self.PRE_COMMIT, line)
            return [], [self._gap(self.PRE_COMMIT, f"The file is no valid YAML at line {line}.")]
        if node is None:
            self.logger.warning("%s is empty.", self.PRE_COMMIT)
            return [], [self._gap(self.PRE_COMMIT, "The file is empty at line 1.")]
        hooks, reason = self._hooks(node)
        if reason:
            self.logger.warning("%s: %s", self.PRE_COMMIT, reason)
            return [], [self._gap(self.PRE_COMMIT, reason)]
        rules = [
            self._rule(
                f"The pre-commit hook `{name}` passes before each commit.",
                f"pre-commit hook {name}",
                self.PRE_COMMIT,
                line,
                None,
                name,
            )
            for name, line in hooks
        ]
        return rules, []

    def _read_folder(self, folder: str) -> Tuple[List[ExtractedRule], List[ScanGap]]:
        """Read the hook files of one folder.

        Args:
            folder (str): The relative path of the folder, without a trailing ``/``.

        Returns:
            Tuple[List[ExtractedRule], List[ScanGap]]: One rule per hook file, and one gap per unreadable one.
        """
        rules: List[ExtractedRule] = []
        gaps: List[ScanGap] = []
        base = self.root / folder
        names = sorted(item.name for item in base.iterdir() if item.is_file()) if base.is_dir() else []
        for name in names:
            if name.startswith(("_", ".")):
                continue
            path = f"{folder}/{name}"
            try:
                text = (base / name).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as error:
                self.logger.warning("Cannot read the hook %s: %s.", path, type(error).__name__)
                gaps.append(self._gap(path, f"The file cannot be read: {type(error).__name__}."))
                continue
            count = len(text.splitlines())
            rules.append(
                self._rule(
                    f"The Git hook `{name}` of `{folder}` passes.",
                    f"Git hook {folder}/{name}",
                    path,
                    1,
                    count if count > 1 else None,
                    name,
                )
            )
        return rules, gaps

    def _user_hooks_gap(self) -> List[ScanGap]:
        """Find the gap of the hooks installed per user.

        Returns:
            List[ScanGap]: One gap when ``.git/hooks`` holds a file that is not a sample, else none.
        """
        base = self.root / self.USER_HOOKS
        if not base.is_dir():
            return []
        if any(item.is_file() and not item.name.endswith(".sample") for item in base.iterdir()):
            self.logger.warning("The hooks of %s are outside the repository and are not read.", self.USER_HOOKS)
            return [self._gap(self.USER_HOOKS, self.USER_HOOKS_REASON)]
        return []

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, files: Sequence[FileFinding]) -> Tuple[List[ExtractedRule], List[ScanGap]]:
        """Read the hooks found, and note the hooks installed per user.

        Args:
            files (Sequence[FileFinding]): The hook files and folders found.

        Returns:
            Tuple[List[ExtractedRule], List[ScanGap]]: One rule per hook, and one gap per source not read.
        """
        rules: List[ExtractedRule] = []
        gaps: List[ScanGap] = []
        for found in files:
            if found.path == self.PRE_COMMIT:
                more, missed = self._read_pre_commit()
            elif found.path.endswith("/") and found.path.rstrip("/") in self.HOOK_FOLDERS:
                more, missed = self._read_folder(found.path.rstrip("/"))
            else:
                self.logger.debug("The hook source %s is not one this reader knows.", found.path)
                continue
            rules.extend(more)
            gaps.extend(missed)
        gaps.extend(self._user_hooks_gap())
        self.logger.info("Read %d hook rules and %d gaps.", len(rules), len(gaps))
        return rules, gaps
