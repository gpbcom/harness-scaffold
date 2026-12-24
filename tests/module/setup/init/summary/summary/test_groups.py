from __future__ import annotations

from pathlib import Path
from typing import List

import pytest
import yaml

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.setup.summary.enums import SummaryGroupKind, SummaryStep
from hscaffold.module.setup.init.summary.summary import SummaryFlow


class TestSummaryGroups:
    def _config(self, languages: List[str], tools: List[str], host: str = "github") -> HarnessConfig:
        language_lines = "".join(f"  - {name}\n" for name in languages)
        tool_lines = "".join(f"  - id: {name}\n    scope: project\n" for name in tools)
        text = "project:\n  name: demo\n"
        text += f"languages:\n{language_lines}" if languages else "languages: []\n"
        text += (
            f"git:\n  host: {host}\n  main-branch: main\n  development-branch: develop\n"
            "project-management:\n  tool: jira\n  site: https://acme.atlassian.net\n  project: PRJ\n"
        )
        text += f"ai-tools:\n{tool_lines}" if tools else "ai-tools: []\n"
        return HarnessConfigFile().validate(yaml.safe_load(text))

    def test_the_groups_are_the_skeleton_then_the_ai_tool_then_harness_yaml(self, tmp_path: Path) -> None:
        summary = SummaryFlow().summarise(self._config(["python"], ["claude-code"]), tmp_path)
        assert [(group.kind, group.step) for group in summary.groups[:2]] == [
            (SummaryGroupKind.SKELETON, SummaryStep.LANGUAGES),
            (SummaryGroupKind.AI_TOOL, SummaryStep.AI_TOOLS),
        ]
        assert "harness.yaml" in summary.groups[-1].paths

    def test_the_file_count_is_the_sum_of_the_group_paths(self, tmp_path: Path) -> None:
        summary = SummaryFlow().summarise(self._config(["python", "typescript"], ["claude-code"]), tmp_path)
        assert summary.file_count == sum(len(group.paths) for group in summary.groups)

    def test_the_groups_method_leaves_out_the_harness_group(self) -> None:
        groups = SummaryFlow().groups(self._config(["python"], ["claude-code"]))
        assert [group.kind for group in groups] == [
            SummaryGroupKind.SKELETON,
            SummaryGroupKind.AI_TOOL,
            SummaryGroupKind.CI,
        ]

    @pytest.mark.parametrize(
        ("host", "expected"),
        [("github", ".github/workflows/"), ("gitlab", ".gitlab-ci.yml"), ("bitbucket", "bitbucket-pipelines.yml")],
    )
    def test_the_ci_group_holds_the_path_of_its_host(self, host: str, expected: str) -> None:
        groups = SummaryFlow().pipeline_groups(self._config(["python"], ["claude-code"], host))
        assert len(groups) == 1
        assert groups[0].kind == SummaryGroupKind.CI
        assert groups[0].source == host
        assert groups[0].step == SummaryStep.GIT
        assert any(expected in path for path in groups[0].paths)

    def test_the_ci_group_comes_after_the_ai_tools(self) -> None:
        groups = SummaryFlow().groups(self._config(["python"], ["claude-code"]))
        assert groups[-1].kind == SummaryGroupKind.CI
        assert groups[-2].kind == SummaryGroupKind.AI_TOOL

    def test_the_plain_host_has_no_ci_group(self) -> None:
        flow = SummaryFlow()
        config = self._config(["python"], ["claude-code"], "plain")
        assert flow.pipeline_groups(config) == []
        assert SummaryGroupKind.CI not in [group.kind for group in flow.groups(config)]

    def test_the_summary_lists_the_pipeline_before_the_harness_group(self, tmp_path: Path) -> None:
        summary = SummaryFlow().summarise(self._config(["python"], ["claude-code"]), tmp_path)
        kinds = [group.kind for group in summary.groups]
        assert kinds[-2:] == [SummaryGroupKind.CI, SummaryGroupKind.HARNESS]

    def test_a_project_with_no_language_still_has_only_the_harness_group_on_plain(self, tmp_path: Path) -> None:
        summary = SummaryFlow().summarise(self._config([], [], "plain"), tmp_path)
        assert [group.kind for group in summary.groups] == [SummaryGroupKind.HARNESS]

    def test_the_folder_is_unchanged_after_a_summary_with_a_ci_group(self, tmp_path: Path) -> None:
        summary = SummaryFlow().summarise(self._config(["python"], ["claude-code"], "gitlab"), tmp_path)
        assert SummaryGroupKind.CI in [group.kind for group in summary.groups]
        assert list(tmp_path.iterdir()) == []

    def test_the_toolchains_list_each_chosen_pack_with_its_toolchains(self) -> None:
        toolchains = SummaryFlow().toolchains(self._config(["python", "typescript"], []))
        assert [item.pack_id for item in toolchains] == ["python", "typescript"]
        assert all(len(item.toolchains) >= 1 for item in toolchains)

    def test_no_language_and_no_ai_tool_give_only_the_harness_group(self, tmp_path: Path) -> None:
        summary = SummaryFlow().summarise(self._config([], []), tmp_path)
        assert len(summary.groups) == 1
        assert summary.groups[0].paths == ["harness.yaml"]

    def test_the_folder_is_unchanged_after_the_summary(self, tmp_path: Path) -> None:
        SummaryFlow().summarise(self._config(["python"], ["claude-code"]), tmp_path)
        assert list(tmp_path.iterdir()) == []
