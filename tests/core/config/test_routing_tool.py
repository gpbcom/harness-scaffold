from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.orchestrator.exception import SEOrchestratorConfigInvalidRouting


class TestHarnessConfigFileRoutingTool:
    BASE: ClassVar[str] = (
        "project:\n"
        "  name: acme-api\n"
        "  description: Billing API for Acme\n"
        "languages:\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "  main-branch: main\n"
        "  development-branch: develop\n"
        "project-management:\n"
        "  tool: jira\n"
        "  site: https://acme.atlassian.net\n"
        "  project: PRJ\n"
    )

    @staticmethod
    def a_text(tools: List[str], orchestrator: str = "") -> str:
        entries = "".join(f"- id: {tool}\n  scope: project\n" for tool in tools)
        ai_tools = f"ai-tools:\n{entries}" if tools else "ai-tools: []\n"
        return TestHarnessConfigFileRoutingTool.BASE + ai_tools + orchestrator

    @staticmethod
    def a_routing(routes: Dict[str, str]) -> str:
        lines = "".join(f"    {kind}: {tool}\n" for kind, tool in routes.items())
        return f"orchestrator:\n  routing:\n{lines}"

    @staticmethod
    def a_file(path: Path, text: str) -> Path:
        path.write_text(text, encoding="utf-8")
        return path

    @pytest.mark.parametrize(
        ("tools", "routes", "refused", "names"),
        [
            (["claude-code", "codex"], {"reviewer": "cursor"}, "cursor", "claude-code, codex"),
            (["codex", "claude-code"], {"reviewer": "some-tool"}, "some-tool", "codex, claude-code"),
            (["claude-code", "codex"], {"planner": "codex", "reviewer": "gemini"}, "gemini", "claude-code, codex"),
            ([], {"reviewer": "codex"}, "codex", "none"),
        ],
    )
    def test_loading_a_route_to_a_tool_not_in_ai_tools_is_refused_with_the_path_and_the_tools(
        self, tmp_path: Path, tools: List[str], routes: Dict[str, str], refused: str, names: str
    ) -> None:
        path = self.a_file(tmp_path / "harness.yaml", self.a_text(tools, self.a_routing(routes)))
        with pytest.raises(SEOrchestratorConfigInvalidRouting) as raised:
            HarnessConfigFile().load(path)
        assert raised.value.cause.startswith(str(path))
        assert raised.value.cause.endswith(f": Invalid orchestrator.routing tool: {refused!r}.")
        assert raised.value.action == f"Must be one of the tools of ai-tools: {names}."

    @pytest.mark.parametrize(
        ("tools", "names"),
        [(["claude-code", "codex"], "claude-code, codex"), ([], "none")],
    )
    def test_validating_a_route_to_a_tool_not_in_ai_tools_is_refused_with_the_tools(
        self, tools: List[str], names: str
    ) -> None:
        data = yaml.safe_load(self.a_text(tools, self.a_routing({"reviewer": "cursor"})))
        with pytest.raises(SEOrchestratorConfigInvalidRouting) as raised:
            HarnessConfigFile().validate(data)
        assert raised.value.cause == "Invalid orchestrator.routing tool: 'cursor'."
        assert raised.value.action == f"Must be one of the tools of ai-tools: {names}."

    @pytest.mark.parametrize(
        "routes",
        [{"reviewer": "codex"}, {"planner": "claude-code", "reviewer": "codex"}],
    )
    def test_a_routing_that_names_only_tools_of_ai_tools_loads_and_is_kept(
        self, tmp_path: Path, routes: Dict[str, str]
    ) -> None:
        text = self.a_text(["claude-code", "codex"], self.a_routing(routes))
        config = HarnessConfigFile().load(self.a_file(tmp_path / "harness.yaml", text))
        assert config.orchestrator is not None
        assert {entry.key: entry.value for entry in config.orchestrator.routing or []} == routes

    @pytest.mark.parametrize("tools", [["claude-code", "codex"], []])
    @pytest.mark.parametrize("orchestrator", ["", "orchestrator:\n  max-agents: 4\n"])
    def test_a_file_without_a_routing_loads_as_before(
        self, tmp_path: Path, tools: List[str], orchestrator: str
    ) -> None:
        text = self.a_text(tools, orchestrator)
        config = HarnessConfigFile().load(self.a_file(tmp_path / "harness.yaml", text))
        assert config == HarnessConfig.model_validate(yaml.safe_load(text))
        assert config.orchestrator is None or config.orchestrator.routing is None
