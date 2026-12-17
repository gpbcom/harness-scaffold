from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.pack.typescript.skeleton.skeleton import TypeScriptSkeleton
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.pack.exception import (
    SELanguagePackTargetOutsideError,
    SELanguagePackToolchainUnknownError,
)
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile


class TestTypeScriptSkeleton:
    COMMON: Tuple[str, ...] = (
        "index.html",
        ".gitignore",
        ".prettierrc.json",
        ".prettierignore",
        "eslint.config.js",
        "tsconfig.json",
        "vite.config.ts",
        "playwright.config.ts",
        "src/main.ts",
        "src/greeting.ts",
        "e2e/app.spec.ts",
    )
    VITEST: Tuple[str, ...] = ("package.json", "vitest.config.ts", "src/greeting.test.ts")
    PNPM: Tuple[str, ...] = ("pnpm-workspace.yaml",)

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["typescript"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _targets(self, files: List[SkeletonFile]) -> List[str]:
        return [item.target_path for item in files]

    def _render(self, toolchain: str, name: str) -> str:
        skeleton = TypeScriptSkeleton()
        names = [item.template for item in skeleton.files_of(["."], toolchain)]
        templates = [Template(id=item, version="1", path=skeleton.template_root() / item) for item in names]
        return TemplateRenderer(templates).render(name, self._config()).text

    def _template_of(self, toolchain: str, target: str) -> str:
        files = TypeScriptSkeleton().files_of(["."], toolchain)
        return next(item.template for item in files if item.target_path == target)

    def test_the_default_skeleton_holds_the_common_files_then_the_vitest_ones_in_order(self) -> None:
        files = TypeScriptSkeleton().files_of(["."], "default")

        assert self._targets(files) == list(self.COMMON + self.VITEST + self.PNPM)

    def test_every_skeleton_file_is_of_the_skeleton_kind(self) -> None:
        files = TypeScriptSkeleton().files_of(["."], "default")

        assert {item.kind for item in files} == {ManagedFileKind.SKELETON}

    def test_the_npm_toolchain_gives_the_default_files_but_no_pnpm_workspace(self) -> None:
        skeleton = TypeScriptSkeleton()
        default = [item for item in skeleton.files_of(["."], "default") if item.target_path != "pnpm-workspace.yaml"]

        assert skeleton.files_of(["."], "npm") == default

    def test_npm_gets_no_pnpm_workspace_file(self) -> None:
        targets = self._targets(TypeScriptSkeleton().files_of([".", "web"], "npm"))

        assert not [path for path in targets if path.endswith("pnpm-workspace.yaml")]

    @pytest.mark.parametrize("toolchain", ["default", "jest"])
    def test_the_pnpm_toolchains_get_a_pnpm_workspace_beside_package_json(self, toolchain: str) -> None:
        files = TypeScriptSkeleton().files_of(["web"], toolchain)

        assert SkeletonFile(target_path="web/pnpm-workspace.yaml", template="common/pnpm-workspace.yaml.tpl") in files

    def test_the_jest_toolchain_swaps_vitest_for_jest(self) -> None:
        targets = self._targets(TypeScriptSkeleton().files_of(["."], "jest"))

        assert targets == [*self.COMMON, "package.json", "jest.config.cjs", "src/greeting.test.ts", *self.PNPM]
        assert "vitest.config.ts" not in targets

    def test_the_jest_templates_are_in_the_jest_folder(self) -> None:
        files = TypeScriptSkeleton().files_of(["."], "jest")

        assert [item.template for item in files[len(self.COMMON) :]] == [
            "jest/package.json.tpl",
            "jest/jest.config.cjs.tpl",
            "jest/src/greeting.test.ts.tpl",
            "common/pnpm-workspace.yaml.tpl",
        ]

    def test_several_folders_are_prefixed_in_order_and_a_repeated_one_is_taken_once(self) -> None:
        files = TypeScriptSkeleton().files_of(["frontend", "web/", "frontend"], "default")
        expected = [f"frontend/{path}" for path in self.COMMON + self.VITEST + self.PNPM]
        expected += [f"web/{path}" for path in self.COMMON + self.VITEST + self.PNPM]

        assert self._targets(files) == expected

    @pytest.mark.parametrize("toolchain", ["default", "npm", "jest"])
    def test_a_folder_is_prefixed_for_every_toolchain(self, toolchain: str) -> None:
        files = TypeScriptSkeleton().files_of(["frontend"], toolchain)

        assert all(item.target_path.startswith("frontend/") for item in files)

    def test_no_folder_gives_no_file(self) -> None:
        assert TypeScriptSkeleton().files_of([], "default") == []

    @pytest.mark.parametrize("folder", ["..", "../x", "/abs", "C:/x", "a\\b", ""])
    def test_a_folder_outside_the_project_is_refused(self, folder: str) -> None:
        with pytest.raises(SELanguagePackTargetOutsideError) as raised:
            TypeScriptSkeleton().files_of([folder], "default")

        assert raised.value.pack_id == "typescript"

    def test_an_unknown_toolchain_is_refused(self) -> None:
        with pytest.raises(SELanguagePackToolchainUnknownError) as raised:
            TypeScriptSkeleton().files_of(["."], "yarn")

        assert raised.value.pack_id == "typescript"

    def test_the_template_root_is_the_templates_folder_of_the_pack(self) -> None:
        root = TypeScriptSkeleton().template_root()

        assert root.parts[-6:] == ("src", "hscaffold", "extension", "pack", "typescript", "templates")

    @pytest.mark.parametrize("toolchain", ["default", "npm", "jest"])
    def test_every_template_of_a_toolchain_is_a_file_under_the_template_root(self, toolchain: str) -> None:
        skeleton = TypeScriptSkeleton()

        for item in skeleton.files_of(["."], toolchain):
            assert (skeleton.template_root() / item.template).is_file(), item.template

    @pytest.mark.parametrize("toolchain", ["default", "npm", "jest"])
    def test_every_template_of_a_toolchain_renders_without_a_placeholder_left(self, toolchain: str) -> None:
        for item in TypeScriptSkeleton().files_of(["."], toolchain):
            assert "{{" not in self._render(toolchain, item.template), item.template

    @pytest.mark.parametrize("toolchain", ["default", "npm", "jest"])
    def test_the_rendered_index_holds_the_project_name(self, toolchain: str) -> None:
        text = self._render(toolchain, self._template_of(toolchain, "index.html"))

        assert "demo" in text

    @pytest.mark.parametrize(
        ("toolchain", "runner"),
        [("default", "vitest"), ("npm", "vitest"), ("jest", "jest")],
    )
    def test_the_rendered_package_json_has_the_scripts_and_the_runner_of_its_toolchain(
        self, toolchain: str, runner: str
    ) -> None:
        text = self._render(toolchain, self._template_of(toolchain, "package.json"))
        package = json.loads(text)

        assert package["private"] is True
        assert {"lint", "typecheck", "test", "build"} <= set(package["scripts"])
        assert runner in package["scripts"]["test"]

    def test_the_skeleton_writes_nothing_into_the_working_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)

        TypeScriptSkeleton().files_of([".", "web"], "default")

        assert list(tmp_path.iterdir()) == []

    def test_two_calls_give_equal_lists(self) -> None:
        skeleton = TypeScriptSkeleton()

        assert skeleton.files_of(["."], "jest") == skeleton.files_of(["."], "jest")
