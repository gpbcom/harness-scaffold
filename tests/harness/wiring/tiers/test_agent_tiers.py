from __future__ import annotations

# Standard library imports
import copy
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.wiring.helpers import agent_files, agent_frontmatter, agent_path, read_json


class TestAgentTiers:
    HARNESS: ClassVar[str] = ".claude/harness.json"
    TIERS: ClassVar[Tuple[str, ...]] = ("strong", "mid", "light")
    REASONINGS: ClassVar[Tuple[str, ...]] = ("low", "medium", "high")
    FORBIDDEN: ClassVar[Tuple[str, ...]] = (
        "opus",
        "sonnet",
        "haiku",
        "claude",
        "anthropic",
        "openai",
        "gpt",
        "gemini",
        "google",
        "mistral",
        "codex",
        "copilot",
        "cursor",
    )
    KINDS: ClassVar[Tuple[Tuple[str, str, str], ...]] = (
        ("planner", "strong", "high"),
        ("reviewer", "strong", "high"),
        ("efficiency-analyst", "strong", "high"),
        ("implementer", "mid", "medium"),
        ("test-writer", "mid", "medium"),
        ("frontend-implementer", "mid", "medium"),
        ("integrator", "mid", "medium"),
        ("ticket-writer", "mid", "medium"),
        ("explainer", "mid", "medium"),
        ("doc-writer", "light", "low"),
        ("scribe", "light", "low"),
        ("verifier", "light", "low"),
        ("runner", "light", "low"),
    )
    OLD_KEYS: ClassVar[Tuple[str, ...]] = (
        "repo",
        "owner",
        "owner_type",
        "project_title",
        "product",
        "image_prefix",
        "throttle",
    )

    def neutral_problems(self, data: Dict[str, JsonValue]) -> List[str]:
        problems: List[str] = []
        stack: List[Tuple[str, JsonValue]] = [(key, data[key]) for key in ("workflows", "agents") if key in data]
        while stack:
            path, node = stack.pop()
            if isinstance(node, dict):
                for key, child in node.items():
                    problems.extend(f"{path}.{key}: key names {word}" for word in self.FORBIDDEN if word in key.lower())
                    stack.append((f"{path}.{key}", child))
            elif isinstance(node, list):
                stack.extend((f"{path}[{index}]", child) for index, child in enumerate(node))
            elif isinstance(node, str):
                problems.extend(f"{path}: value names {word}" for word in self.FORBIDDEN if word in node.lower())
        return problems

    def agents(self) -> Dict[str, Dict[str, JsonValue]]:
        data = read_json(self.HARNESS)
        assert "agents" in data, "harness.json has no agents key"
        agents = data["agents"]
        assert isinstance(agents, dict)
        return agents  # type: ignore[return-value]

    def catalogue(self) -> Dict[str, Dict[str, str]]:
        data = read_json(self.HARNESS)
        assert "catalogue" in data, "harness.json has no catalogue key"
        catalogue = data["catalogue"]
        assert isinstance(catalogue, dict)
        return catalogue  # type: ignore[return-value]

    def test_the_agents_keys_are_exactly_the_stems_of_the_agent_files(self) -> None:
        assert sorted(self.agents()) == [path.stem for path in agent_files()]

    @pytest.mark.parametrize(("kind", "tier", "reasoning"), KINDS)
    def test_each_agent_kind_is_on_its_tier_and_reasoning_level(self, kind: str, tier: str, reasoning: str) -> None:
        entry = self.agents()[kind]
        assert entry["tier"] == tier
        assert entry["reasoning"] == reasoning

    def test_every_tier_and_reasoning_level_is_one_of_the_known_ones(self) -> None:
        for kind, entry in self.agents().items():
            assert entry["tier"] in self.TIERS, kind
            assert entry["reasoning"] in self.REASONINGS, kind

    def test_the_catalogue_maps_each_agent_to_the_model_and_effort_it_ran_on(self) -> None:
        catalogue = self.catalogue()
        for kind, entry in self.agents().items():
            fields = agent_frontmatter(agent_path(kind))
            assert catalogue["tiers"][str(entry["tier"])] == fields["model"], kind
            assert catalogue["reasoning"][str(entry["reasoning"])] == fields["effort"], kind

    def test_the_ticket_run_workflow_holds_its_constants(self) -> None:
        workflows = read_json(self.HARNESS).get("workflows")
        assert isinstance(workflows, dict)
        assert workflows["ticket-run"] == {"max_parallel": 8, "max_fix_rounds": 2, "outline_parts": 3}

    def test_workflows_and_agents_name_no_model_provider_or_tool(self) -> None:
        data = read_json(self.HARNESS)
        assert "workflows" in data
        assert "agents" in data
        assert self.neutral_problems(data) == []

    def test_a_model_name_injected_under_agents_is_found(self) -> None:
        data = copy.deepcopy(read_json(self.HARNESS))
        data["agents"] = {"planner": {"tier": "opus", "reasoning": "high", "max_turns": 40}}
        assert self.neutral_problems(data)

    def test_the_keys_harness_json_had_before_are_still_there(self) -> None:
        data = read_json(self.HARNESS)
        assert [key for key in self.OLD_KEYS if key not in data] == []
