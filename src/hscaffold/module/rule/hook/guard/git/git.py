from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Mapping, Optional, Set, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.board.schedule.mark.mark import ScheduledMark
from hscaffold.module.rule.hook.guard.guard import GuardHook
from hscaffold.module.rule.hook.guard.reserved.reserved import ReservedOperationReader
from hscaffold.module.rule.hook.guard.shell.shell import ShellCommandReader


class GuardGitHook(GuardHook):
    """Refuse the git commands that change a long-lived branch, skip its checks or are a person's to run.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        MODULE (ClassVar[str]): The module that switches the hook.
        BYPASS_SETTING (ClassVar[str]): The setting that turns the git hooks off, which no agent sets.
        PERSON_RULE (ClassVar[str]): The rule of the actions reserved to a person.
        FLOW_RULE (ClassVar[str]): The rule of the long-lived branches.
        SCHEDULED_RULE (ClassVar[str]): The rule of the scheduled runs.
        DEFAULT_BRANCHES (ClassVar[Tuple[str, ...]]): The long-lived branches when ``harness.yaml`` gives none.
        VALUED_OPTIONS (ClassVar[FrozenSet[str]]): The options git takes before its verb that hold a value.
        PERSON_VERBS (ClassVar[FrozenSet[str]]): The git verbs reserved to a person.
        STASH_READS (ClassVar[FrozenSet[str]]): The stash actions that only read.
        FORCE_CREATE (ClassVar[FrozenSet[str]]): The options of checkout and switch that reset a branch.
        BRANCH_LETTERS (ClassVar[FrozenSet[str]]): The short options of ``git branch`` that change a branch.
        BRANCH_OPTIONS (ClassVar[FrozenSet[str]]): The long options of ``git branch`` that change a branch.
        FORGE_VERBS (ClassVar[FrozenSet[Tuple[str, str, str]]]): The forge commands reserved to a person.
        DRIVE (ClassVar[re.Pattern[str]]): The start of a Windows path, such as ``C:/``.
        environment (Mapping[str, str]): The environment the scheduled mark is read from.
        reader (ShellCommandReader): Reads the command as simple commands.
        logger (Logger): The logger of the guard.

    Notes:
        - **The text of a command is never logged or repeated**, only the verb refused.
        - **A command that cannot be read is refused**, and so is an event the guard cannot judge.
        - The guard starts no process: it reads the words of the command and ``harness.yaml`` only.
        - When both rules apply, BR-F6-01 is the one named.
        - **Under the scheduled mark, REQ-T08-08 is judged first**, for the operations of ``ReservedOperationReader``.
    """

    NAME: ClassVar[HookName] = HookName.GUARD_GIT
    MODULE: ClassVar[str] = "board"
    BYPASS_SETTING: ClassVar[str] = "HSCAFFOLD_GITFLOW_BYPASS"
    PERSON_RULE: ClassVar[str] = "REQ-T08-04, an agent never takes the actions reserved to a person."
    FLOW_RULE: ClassVar[str] = "BR-F6-01, long-lived branches change only through pull requests."
    SCHEDULED_RULE: ClassVar[str] = "REQ-T08-08, a scheduled run takes no action reserved to a person."
    DEFAULT_BRANCHES: ClassVar[Tuple[str, ...]] = ("main", "develop")
    VALUED_OPTIONS: ClassVar[FrozenSet[str]] = frozenset(
        {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--super-prefix", "--config-env", "--exec-path"}
    )
    PERSON_VERBS: ClassVar[FrozenSet[str]] = frozenset({"commit", "merge", "rebase", "reset", "push"})
    STASH_READS: ClassVar[FrozenSet[str]] = frozenset({"list", "show"})
    FORCE_CREATE: ClassVar[FrozenSet[str]] = frozenset({"-B", "-C", "--force-create"})
    BRANCH_LETTERS: ClassVar[FrozenSet[str]] = frozenset("dDfmM")
    BRANCH_OPTIONS: ClassVar[FrozenSet[str]] = frozenset({"--delete", "--force", "--move"})
    FORGE_VERBS: ClassVar[FrozenSet[Tuple[str, str, str]]] = frozenset(
        {("gh", "pr", "merge"), ("glab", "mr", "merge"), ("gh", "release", "create")}
    )
    DRIVE: ClassVar[re.Pattern[str]] = re.compile(r"^[A-Za-z]:[/\\]")

    def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            environment (Optional[Mapping[str, str]]): The environment to read the scheduled mark from, ``os.environ``
                by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.environment = environment if environment is not None else os.environ
        self.reader = ShellCommandReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _long_lived(self, cwd: str) -> Set[str]:
        """Read the long-lived branches of the project.

        Args:
            cwd (str): The folder the command runs in.

        Returns:
            Set[str]: The main and development branches of ``harness.yaml``, each ``main`` or ``develop`` when the
            file or its key is absent or unusable.

        Notes:
            - The file is read, not validated as a whole, so that a partial ``git`` section still gives its branches.
        """
        path = self._project_root(cwd) / self.CONFIG_FILE
        try:
            data = HarnessConfigFile().read_data(path)
        except SEHarnessFileError as error:
            self.logger.warning("Using the default long-lived branches: %s.", type(error).__name__)
            return set(self.DEFAULT_BRANCHES)
        section = data.get("git") if isinstance(data, dict) else None
        branches: Set[str] = set()
        for key, default in (
            ("main-branch", self.DEFAULT_BRANCHES[0]),
            ("development-branch", self.DEFAULT_BRANCHES[1]),
        ):
            value = section.get(key) if isinstance(section, dict) else None
            if isinstance(value, str) and value.strip():
                branches.add(value.strip())
            else:
                self.logger.warning("Using the default for the long-lived branch key %s.", key)
                branches.add(default)
        return branches

    def _split(self, words: List[str]) -> Tuple[List[str], List[str]]:
        """Split a simple command into its leading settings and its program words.

        Args:
            words (List[str]): The words of the command.

        Returns:
            Tuple[List[str], List[str]]: The leading ``NAME=value`` words, and the rest, whose first word is the
            program, a Windows path with spaces being joined up to its ``.exe`` word.
        """
        index = 0
        while index < len(words) and ShellCommandReader.SETTING.match(words[index]):
            index += 1
        rest = words[index:]
        if rest and self.DRIVE.match(rest[0]):
            for position, word in enumerate(rest):
                if word.lower().endswith(".exe"):
                    rest = rest[position:]
                    break
        self.logger.debug("Split %d settings from %d program words.", index, len(rest))
        return words[:index], rest

    def _program(self, word: str) -> str:
        """Find the base name of a program.

        Args:
            word (str): The program word.

        Returns:
            str: The base name, lower case, without ``.exe``.
        """
        name = Path(word.replace("\\", "/")).name.lower()
        self.logger.debug("Read the base name of a program of %d characters.", len(name))
        return name[:-4] if name.endswith(".exe") else name

    def _git_parts(self, words: List[str]) -> Tuple[List[str], str, List[str]]:
        """Split a git command into the values of its ``-c`` options, its verb and its arguments.

        Args:
            words (List[str]): The words of the command, ``git`` first.

        Returns:
            Tuple[List[str], str, List[str]]: The configuration values, the verb, an empty one when there is none,
            and the arguments after the verb.
        """
        configs: List[str] = []
        index = 1
        while index < len(words) and words[index].startswith("-"):
            word = words[index]
            if word in self.VALUED_OPTIONS:
                if word in ("-c", "--config-env") and index + 1 < len(words):
                    configs.append(words[index + 1])
                index += 2
            else:
                if word.startswith("--config-env="):
                    configs.append(word.split("=", 1)[1])
                index += 1
        verb = words[index] if index < len(words) else ""
        self.logger.debug("Read %d configuration options before the verb.", len(configs))
        return configs, verb, words[index + 1 :]

    def _positional(self, args: List[str]) -> List[str]:
        """Keep the arguments that are not options.

        Args:
            args (List[str]): The arguments.

        Returns:
            List[str]: The arguments that do not start with a dash.
        """
        return [arg for arg in args if not arg.startswith("-")]

    def _short_letters(self, args: List[str]) -> Set[str]:
        """Collect the letters of the short options.

        Args:
            args (List[str]): The arguments.

        Returns:
            Set[str]: Every letter of an argument that starts with one dash.
        """
        letters: Set[str] = set()
        for arg in args:
            if arg.startswith("-") and not arg.startswith("--"):
                letters.update(arg[1:])
        self.logger.debug("Found %d short options.", len(letters))
        return letters

    def _forced_names(self, args: List[str]) -> List[str]:
        """Find the branches that ``checkout -B`` or ``switch -C`` reset.

        Args:
            args (List[str]): The arguments of the verb.

        Returns:
            List[str]: The branch name after each force-create option.
        """
        names: List[str] = []
        for index, arg in enumerate(args):
            if arg in self.FORCE_CREATE and index + 1 < len(args):
                names.append(args[index + 1])
            elif arg.startswith("--force-create="):
                names.append(arg.split("=", 1)[1])
            elif arg.startswith(("-B", "-C")) and not arg.startswith("--") and len(arg) > 2:
                names.append(arg[2:])
        self.logger.debug("Found %d force-created branches.", len(names))
        return names

    def _pushed(self, args: List[str]) -> Set[str]:
        """Find the branches a push names.

        Args:
            args (List[str]): The arguments of ``git push``.

        Returns:
            Set[str]: The branch of each reference, whatever side of a colon, with no ``+`` and no ``refs/heads/``.
        """
        names: Set[str] = set()
        for arg in self._positional(args):
            for part in arg.lstrip("+").split(":"):
                names.add(part.removeprefix("refs/heads/"))
        self.logger.debug("A push names %d references.", len(names))
        return names

    def _flow_verb(self, verb: str, args: List[str], branches: Set[str]) -> bool:
        """Tell whether a git verb changes a long-lived branch or skips a check.

        Args:
            verb (str): The git verb.
            args (List[str]): Its arguments.
            branches (Set[str]): The long-lived branches.

        Returns:
            bool: True when the verb names a long-lived branch it changes, or skips the hooks.
        """
        letters = self._short_letters(args)
        self.logger.debug("Judging the git verb %s.", verb)
        match verb:
            case "commit":
                return "n" in letters
            case "config":
                return any(arg.lower().startswith("core.hookspath") for arg in args)
            case "branch":
                changes = bool(letters & self.BRANCH_LETTERS) or any(arg in self.BRANCH_OPTIONS for arg in args)
                return changes and bool(set(self._positional(args)) & branches)
            case "checkout" | "switch":
                return bool(set(self._forced_names(args)) & branches)
            case "update-ref":
                return any(
                    arg.removeprefix("refs/heads/") in branches and arg.startswith("refs/heads/") for arg in args
                )
            case "push":
                return bool(self._pushed(args) & branches)
            case _:
                return False

    def _flow_refusal(self, words: List[str], branches: Set[str]) -> Optional[str]:
        """Judge one simple command against the long-lived branch rule.

        Args:
            words (List[str]): The words of the command.
            branches (Set[str]): The long-lived branches.

        Returns:
            Optional[str]: What is refused, or ``None`` when the rule allows the command.
        """
        settings, rest = self._split(words)
        self.logger.debug("Judging a command of %d words against the branch rule.", len(words))
        names = [*settings, *rest[1:]] if rest and rest[0] == "export" else settings
        if any(name.split("=", 1)[0] == self.BYPASS_SETTING for name in names):
            return f"Refused: {self.BYPASS_SETTING} is a person's to set."
        if not rest or self._program(rest[0]) != "git":
            return None
        configs, verb, args = self._git_parts(rest)
        if any(config.lower().startswith("core.hookspath") for config in configs):
            return "Refused: git -c core.hooksPath turns the git hooks off."
        if "--no-verify" in rest:
            return f"Refused: git {verb} --no-verify skips the git hooks."
        if self._flow_verb(verb, args, branches):
            return f"Refused: git {verb} skips a check or changes a long-lived branch."
        return None

    def _person_refusal(self, words: List[str]) -> Optional[str]:
        """Judge one simple command against the rule of the actions reserved to a person.

        Args:
            words (List[str]): The words of the command.

        Returns:
            Optional[str]: What is refused, or ``None`` when the rule allows the command.
        """
        _, rest = self._split(words)
        self.logger.debug("Judging a command of %d words against the person rule.", len(words))
        if not rest:
            return None
        program = self._program(rest[0])
        if program == "git":
            _, verb, args = self._git_parts(rest)
            stash = verb == "stash" and not (args and args[0] in self.STASH_READS)
            if verb in self.PERSON_VERBS or stash:
                return f"Refused: git {verb} is a person's to run."
            return None
        if program in ("gh", "glab"):
            kept: List[str] = []
            skip = False
            for arg in rest[1:]:
                if skip:
                    skip = False
                elif arg in ("-R", "--repo"):
                    skip = True
                elif not arg.startswith("-"):
                    kept.append(arg)
            if (program, *kept[:2]) in self.FORGE_VERBS:
                return f"Refused: {program} {kept[0]} {kept[1]} is a person's to run."
        return None

    def _scheduled_operation(self, commands: List[List[str]]) -> Optional[str]:
        """Find the operation reserved to a person that a scheduled run asks for.

        Args:
            commands (List[List[str]]): The words of each simple command.

        Returns:
            Optional[str]: The reserved operation, or ``None`` when the run carries no scheduled mark or asks for none.
        """
        marked = ScheduledMark(self.environment).is_set() or any(
            ScheduledMark().in_command(words) for words in commands
        )
        if not marked:
            self.logger.debug("The run carries no scheduled mark.")
            return None
        self.logger.debug("Judging a scheduled run of %d commands.", len(commands))
        return ReservedOperationReader().find(commands)

    def _unreadable(self) -> HookDecision:
        """Build the refusal of a command that cannot be read.

        Returns:
            HookDecision: The refusal.
        """
        self.logger.warning("A command could not be read.")
        return self._refusal(
            "Refused: the command cannot be read.",
            self.PERSON_RULE,
            "Write the command with balanced quotes, one plain command at a time.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Decide whether a shell command may run.

        Args:
            event (HookEvent): The event of the tool, read for its command and folder only.
            settings (RuleHooksConfig): The hook settings of ``harness.yaml``, not used.

        Returns:
            HookDecision: The refusal, naming its rule, or the allowance with no message.
        """
        if event.command is None:
            self.logger.debug("The event holds no command.")
            return self._allowed()
        commands = self.reader.commands(event.command)
        if commands is None:
            return self._unreadable()
        operation = self._scheduled_operation(commands)
        if operation:
            return self._refusal(
                f"Refused: a scheduled run cannot run {operation}.",
                self.SCHEDULED_RULE,
                "A person runs it in their own session.",
            )
        branches = self._long_lived(event.cwd)
        for words in commands:
            what = self._flow_refusal(words, branches)
            if what:
                return self._refusal(what, self.FLOW_RULE, "Work on a feature branch and open a pull request.")
        for words in commands:
            what = self._person_refusal(words)
            if what:
                return self._refusal(what, self.PERSON_RULE, "Ask the person to run it, or read with git status.")
        self.logger.debug("The command is allowed.")
        return self._allowed()
