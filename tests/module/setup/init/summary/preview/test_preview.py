from __future__ import annotations

from pathlib import Path
from typing import List

import yaml

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.setup.summary.enums import SummaryGroupKind, SummaryStep
from hscaffold.module.setup.init.summary.preview.preview import SetupPreview


class TestSetupPreview:
    def _config(self, languages: List[str], tools: List[str]) -> HarnessConfig:
        language_lines = "".join(f"  - {name}\n" for name in languages)
        tool_lines = "".join(f"  - id: {name}\n    scope: project\n" for name in tools)
        text = "project:\n  name: demo\n"
        text += f"languages:\n{language_lines}" if languages else "languages: []\n"
        text += (
            "git:\n  host: github\n  main-branch: main\n  development-branch: develop\n"
            "project-management:\n  tool: jira\n  site: https://acme.atlassian.net\n  project: PRJ\n"
        )
        text += f"ai-tools:\n{tool_lines}" if tools else "ai-tools: []\n"
        return HarnessConfigFile().validate(yaml.safe_load(text))

    def test_the_groups_are_the_skeleton_then_the_ai_tool_then_harness_yaml(self, tmp_path: Path) -> None:
        summary = SetupPreview().summary(self._config(["python"], ["claude-code"]), tmp_path)
        assert [(group.kind, group.step) for group in summary.groups[:2]] == [
            (SummaryGroupKind.SKELETON, SummaryStep.LANGUAGES),
            (SummaryGroupKind.AI_TOOL, SummaryStep.AI_TOOLS),
        ]
        assert "harness.yaml" in summary.groups[-1].paths

    def test_the_file_count_is_the_sum_of_the_group_paths(self, tmp_path: Path) -> None:
        summary = SetupPreview().summary(self._config(["python", "typescript"], ["claude-code"]), tmp_path)
        assert summary.file_count == sum(len(group.paths) for group in summary.groups)

    def test_the_groups_method_leaves_out_the_harness_group(self) -> None:
        groups = SetupPreview().groups(self._config(["python"], ["claude-code"]))
        assert [group.kind for group in groups] == [SummaryGroupKind.SKELETON, SummaryGroupKind.AI_TOOL]

    def test_the_toolchains_map_each_chosen_pack_to_its_toolchains(self) -> None:
        toolchains = SetupPreview().toolchains(self._config(["python", "typescript"], []))
        assert list(toolchains) == ["python", "typescript"]
        assert all(len(values) >= 1 for values in toolchains.values())

    def test_no_language_and_no_ai_tool_give_only_the_harness_group(self, tmp_path: Path) -> None:
        summary = SetupPreview().summary(self._config([], []), tmp_path)
        assert len(summary.groups) == 1
        assert summary.groups[0].paths == ["harness.yaml"]

    def test_the_folder_is_unchanged_after_the_summary(self, tmp_path: Path) -> None:
        SetupPreview().summary(self._config(["python"], ["claude-code"]), tmp_path)
        assert list(tmp_path.iterdir()) == []
