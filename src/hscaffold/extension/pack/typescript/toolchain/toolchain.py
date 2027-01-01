from __future__ import annotations

# Standard library imports
from fnmatch import fnmatchcase
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.exception import SELanguagePackToolchainUnknownError
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand


class TypeScriptToolchain:
    """The toolchains of the TypeScript pack: pnpm by default, npm and Jest as variants.

    Attributes:
        PACK_ID (ClassVar[str]): ``typescript``.
        NAMES (ClassVar[Tuple[str, ...]]): The toolchains, the default first.
        EXTENSIONS (ClassVar[Tuple[str, ...]]): The extensions of the source files.
        COMMENT_STYLES (ClassVar[Dict[str, CommentStyle]]): The comment style of the files of the language.
        CONFIG_PATTERNS (ClassVar[Tuple[str, ...]]): The patterns of the configuration files.
        NODE_VERSION (ClassVar[str]): The Node.js version of the CI steps.
        PNPM_VERSION (ClassVar[str]): The pnpm version of the CI steps.
        PNPM_COMMANDS (ClassVar[Tuple[Tuple[str, Tuple[str, ...], CostClass], ...]]): The pnpm command table.
        NPM_COMMANDS (ClassVar[Tuple[Tuple[str, Tuple[str, ...], CostClass], ...]]): The npm command table.
        TABLES (ClassVar[Dict[str, Tuple[Tuple[str, Tuple[str, ...], CostClass], ...]]]): The table of each toolchain.
        CHECK_NAMES (ClassVar[Tuple[str, ...]]): The commands that make up the checks.
        STEPS (ClassVar[Tuple[Tuple[str, Tuple[str, ...]], ...]]): The CI steps, in order.
        logger (Logger): Logger instance.

    Notes:
        - Every method is a pure function of its inputs: the pack holds no state, prints nothing and runs nothing.
    """

    PACK_ID: ClassVar[str] = "typescript"
    NAMES: ClassVar[Tuple[str, ...]] = ("default", "npm", "jest")
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".ts", ".tsx", ".mts", ".cts", ".vue")
    COMMENT_STYLES: ClassVar[Dict[str, CommentStyle]] = {
        ".cjs": CommentStyle.SLASH,
        ".cts": CommentStyle.SLASH,
        ".js": CommentStyle.SLASH,
        ".jsx": CommentStyle.SLASH,
        ".mjs": CommentStyle.SLASH,
        ".mts": CommentStyle.SLASH,
        ".ts": CommentStyle.SLASH,
        ".tsx": CommentStyle.SLASH,
        ".vue": CommentStyle.MARKUP,
    }
    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (
        "package.json",
        "tsconfig.json",
        "tsconfig.*.json",
        "eslint.config.*",
        ".prettierrc",
        ".prettierrc.*",
        "prettier.config.*",
        "vite.config.*",
        "vitest.config.*",
        "jest.config.*",
        "playwright.config.*",
    )
    NODE_VERSION: ClassVar[str] = "22"
    PNPM_VERSION: ClassVar[str] = "10"
    PNPM_COMMANDS: ClassVar[Tuple[Tuple[str, Tuple[str, ...], CostClass], ...]] = (
        ("install", ("pnpm", "install"), CostClass.HEAVY),
        ("format", ("pnpm", "exec", "prettier", "--write", "."), CostClass.LIGHT),
        ("lint", ("pnpm", "run", "lint"), CostClass.LIGHT),
        ("typecheck", ("pnpm", "run", "typecheck"), CostClass.LIGHT),
        ("test", ("pnpm", "run", "test"), CostClass.HEAVY),
        ("e2e", ("pnpm", "exec", "playwright", "test"), CostClass.HEAVY),
    )
    NPM_COMMANDS: ClassVar[Tuple[Tuple[str, Tuple[str, ...], CostClass], ...]] = (
        ("install", ("npm", "install"), CostClass.HEAVY),
        ("format", ("npx", "prettier", "--write", "."), CostClass.LIGHT),
        ("lint", ("npm", "run", "lint"), CostClass.LIGHT),
        ("typecheck", ("npm", "run", "typecheck"), CostClass.LIGHT),
        ("test", ("npm", "run", "test"), CostClass.HEAVY),
        ("e2e", ("npx", "playwright", "test"), CostClass.HEAVY),
    )
    TABLES: ClassVar[Dict[str, Tuple[Tuple[str, Tuple[str, ...], CostClass], ...]]] = {
        "default": PNPM_COMMANDS,
        "npm": NPM_COMMANDS,
        "jest": PNPM_COMMANDS,
    }
    CHECK_NAMES: ClassVar[Tuple[str, ...]] = ("lint", "typecheck", "test")
    STEPS: ClassVar[Tuple[Tuple[str, Tuple[str, ...]], ...]] = (
        ("install", ("pnpm", "install")),
        ("lint", ("pnpm", "run", "lint")),
        ("typecheck", ("pnpm", "run", "typecheck")),
        ("test", ("pnpm", "run", "test")),
        ("build", ("pnpm", "run", "build")),
        ("playwright-browsers", ("pnpm", "exec", "playwright", "install", "--with-deps", "chromium")),
        ("e2e", ("pnpm", "exec", "playwright", "test")),
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the toolchains.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _counts(self, path: str) -> bool:
        """Tell whether a changed path is one the checks care about.

        Args:
            path (str): The path, with forward slashes.

        Returns:
            bool: ``True`` for a source or configuration file outside ``node_modules``.
        """
        segments = path.split("/")
        if "node_modules" in segments:
            self.logger.debug("Skipping %s, inside node_modules.", path)
            return False
        name = segments[-1]
        if name.lower().endswith(self.EXTENSIONS):
            return True
        return any(fnmatchcase(name, pattern) for pattern in self.CONFIG_PATTERNS)

    ############################
    # Publicly Exposed Methods #
    ############################

    def names(self) -> List[str]:
        """List the toolchains.

        Returns:
            List[str]: ``default``, ``npm`` and ``jest``.
        """
        return list(self.NAMES)

    def commands_of(self, toolchain: str) -> List[ToolchainCommand]:
        """Give the commands of one toolchain.

        Args:
            toolchain (str): The toolchain, matched exactly.

        Returns:
            List[ToolchainCommand]: A new list of new commands, in order.

        Raises:
            SELanguagePackToolchainUnknownError: When the toolchain is not declared.
        """
        table = self.TABLES.get(toolchain)
        if table is None:
            self.logger.error("Unknown toolchain %r for the %s pack.", toolchain, self.PACK_ID)
            raise SELanguagePackToolchainUnknownError(
                self.PACK_ID,
                f"Unknown toolchain {toolchain!r}.",
                "Use one of the toolchains default, npm and jest.",
            )
        self.logger.debug("Building the %d commands of the %s toolchain.", len(table), toolchain)
        return [
            ToolchainCommand(name=name, arguments=list(arguments), working_folder=".", cost_class=cost_class)
            for name, arguments, cost_class in table
        ]

    def checks_of(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]:
        """Give the checks that the changed paths call for.

        Args:
            changed_paths (Sequence[str]): The changed paths.

        Returns:
            List[ToolchainCommand]: Lint, type check and test, or nothing when no path counts.
        """
        if not any(self._counts(path.replace("\\", "/")) for path in changed_paths):
            self.logger.debug("No changed path calls for a TypeScript check.")
            return []
        checks = [command for command in self.commands_of("default") if command.name in self.CHECK_NAMES]
        self.logger.info("Selected %d TypeScript checks.", len(checks))
        return checks

    def hooks_of(self, path: str) -> List[ToolchainCommand]:
        """Give the commands to run on one edited file.

        Args:
            path (str): The edited file.

        Returns:
            List[ToolchainCommand]: Prettier then ESLint for a source file, otherwise nothing.
        """
        normalised = path.replace("\\", "/")
        if not normalised.lower().endswith(self.EXTENSIONS):
            self.logger.debug("No hook for %s.", normalised)
            return []
        self.logger.info("Selected the hooks of %s.", normalised)
        return [
            ToolchainCommand(name="format", arguments=["pnpm", "exec", "prettier", "--write", normalised]),
            ToolchainCommand(name="lint", arguments=["pnpm", "exec", "eslint", normalised]),
        ]

    def steps_of(self, config: HarnessConfig) -> List[CiStep]:
        """Give the CI steps, which do not depend on the configuration.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            List[CiStep]: The steps, in order.
        """
        self.logger.debug("Building the %d CI steps for %s.", len(self.STEPS), config.project.name)
        return [
            CiStep(
                name=name,
                arguments=list(arguments),
                tool_versions=[
                    TextEntry(key="node", value=self.NODE_VERSION),
                    TextEntry(key="pnpm", value=self.PNPM_VERSION),
                ],
                working_folder=".",
            )
            for name, arguments in self.STEPS
        ]
