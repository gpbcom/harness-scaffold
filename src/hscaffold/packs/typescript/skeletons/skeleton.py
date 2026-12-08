from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.models.language_packs.exceptions import (
    SELanguagePackTargetOutsideError,
    SELanguagePackToolchainUnknownError,
)
from hscaffold.models.language_packs.relative_paths.relative_path import RelativePath
from hscaffold.models.language_packs.skeleton_files.skeleton_file import SkeletonFile


class TypeScriptSkeleton:
    """The files of the TypeScript project skeleton: a vanilla Vite application with its checks.

    Attributes:
        PACK_ID (ClassVar[str]): ``typescript``.
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the templates, beside ``skeletons/``.
        COMMON_FILES (ClassVar[Tuple[Tuple[str, str], ...]]): The template and target of each file every toolchain has.
        PNPM_FILES (ClassVar[Tuple[Tuple[str, str], ...]]): The template and target of each file of the toolchains that
            run pnpm.
        PNPM_TOOLCHAINS (ClassVar[Tuple[str, ...]]): The toolchains that run pnpm.
        RUNNER_FILES (ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]]): The template and target of each file of a
            test runner.
        TEST_RUNNERS (ClassVar[Dict[str, str]]): The test runner of each toolchain.
        logger (Logger): Logger instance.
    """

    PACK_ID: ClassVar[str] = "typescript"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"
    COMMON_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("common/index.html.tpl", "index.html"),
        ("common/gitignore.tpl", ".gitignore"),
        ("common/prettierrc.json.tpl", ".prettierrc.json"),
        ("common/prettierignore.tpl", ".prettierignore"),
        ("common/eslint.config.js.tpl", "eslint.config.js"),
        ("common/tsconfig.json.tpl", "tsconfig.json"),
        ("common/vite.config.ts.tpl", "vite.config.ts"),
        ("common/playwright.config.ts.tpl", "playwright.config.ts"),
        ("common/src/main.ts.tpl", "src/main.ts"),
        ("common/src/greeting.ts.tpl", "src/greeting.ts"),
        ("common/e2e/app.spec.ts.tpl", "e2e/app.spec.ts"),
    )
    PNPM_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (("common/pnpm-workspace.yaml.tpl", "pnpm-workspace.yaml"),)
    PNPM_TOOLCHAINS: ClassVar[Tuple[str, ...]] = ("default", "jest")
    RUNNER_FILES: ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]] = {
        "vitest": (
            ("vitest/package.json.tpl", "package.json"),
            ("vitest/vitest.config.ts.tpl", "vitest.config.ts"),
            ("vitest/src/greeting.test.ts.tpl", "src/greeting.test.ts"),
        ),
        "jest": (
            ("jest/package.json.tpl", "package.json"),
            ("jest/jest.config.cjs.tpl", "jest.config.cjs"),
            ("jest/src/greeting.test.ts.tpl", "src/greeting.test.ts"),
        ),
    }
    TEST_RUNNERS: ClassVar[Dict[str, str]] = {"default": "vitest", "npm": "vitest", "jest": "jest"}

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the skeleton.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _clean_folder(self, folder: str) -> str:
        """Strip a folder, drop its trailing slash and check that it stays inside the project.

        Args:
            folder (str): The folder as given.

        Returns:
            str: The folder, ``.`` for the project root.

        Raises:
            SELanguagePackTargetOutsideError: When the folder is empty, absolute or climbs out of the project.
        """
        cleaned = folder.strip().rstrip("/")
        if not RelativePath().is_relative(cleaned, allow_root=True):
            self.logger.error("The folder %r is not a relative path.", folder)
            raise SELanguagePackTargetOutsideError(
                self.PACK_ID,
                f"The folder {folder!r} is not a relative path.",
                "Give a folder inside the project.",
            )
        return cleaned

    ############################
    # Publicly Exposed Methods #
    ############################

    def template_root(self) -> Path:
        """Give the folder of the templates, without reading it.

        Returns:
            Path: The ``templates`` folder of the pack.
        """
        return Path(__file__).resolve().parent.parent / self.TEMPLATES_FOLDER

    def files_of(self, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]:
        """List the skeleton files of one toolchain in each folder, without writing any.

        Args:
            folders (Sequence[str]): The folders to write in, ``.`` being the project root.
            toolchain (str): One of ``default``, ``npm`` and ``jest``.

        Returns:
            List[SkeletonFile]: For each folder, once, the common files, those of the test runner, then
                ``pnpm-workspace.yaml`` for the pnpm toolchains.

        Raises:
            SELanguagePackToolchainUnknownError: When the toolchain is not declared.
            SELanguagePackTargetOutsideError: When a folder is not a relative path.
        """
        if toolchain not in self.TEST_RUNNERS:
            self.logger.error("Unknown toolchain %r for the %s pack.", toolchain, self.PACK_ID)
            raise SELanguagePackToolchainUnknownError(
                self.PACK_ID,
                f"Unknown toolchain {toolchain!r}.",
                "Use one of the toolchains default, npm and jest.",
            )
        pairs = self.COMMON_FILES + self.RUNNER_FILES[self.TEST_RUNNERS[toolchain]]
        if toolchain in self.PNPM_TOOLCHAINS:
            pairs = pairs + self.PNPM_FILES
        cleaned = [self._clean_folder(folder) for folder in folders]
        files: List[SkeletonFile] = []
        seen: List[str] = []
        for folder in cleaned:
            if folder in seen:
                continue
            seen.append(folder)
            for template, target in pairs:
                path = target if folder == RelativePath.ROOT else f"{folder}/{target}"
                files.append(SkeletonFile(target_path=path, template=template))
        self.logger.debug("Listed %d skeleton files for the %s toolchain.", len(files), toolchain)
        return files
