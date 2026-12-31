from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack


class TestAgentsMdLack:
    def test_the_lacks_are_every_capability_but_instructions_and_skills_once_each(self) -> None:
        found = [lack.capability for lack in AgentsMdAdapter().lacks()]
        expected = {
            capability
            for capability in AdapterCapability
            if capability not in (AdapterCapability.INSTRUCTIONS, AdapterCapability.SKILLS)
        }

        assert len(found) == len(expected)
        assert set(found) == expected
        assert found.count(AdapterCapability.RATE_LIMIT_ANSWER) == 1

    def test_the_five_default_desktop_lacks_end_the_list_and_the_profile_has_none(self) -> None:
        adapter = AgentsMdAdapter()

        assert adapter.lacks()[-5:] == [
            Lack(capability=capability, replacement=replacement, message=message.format(name=adapter.DISPLAY_NAME))
            for capability, replacement, message in AiToolAdapter.DESKTOP_LACKS
        ]
        assert [lack.capability.value for lack in adapter.lacks()[-5:]] == [
            "plugin-bundle",
            "mcp-client",
            "notify",
            "scheduled-run",
            "conversation",
        ]
        assert all("not documented" in lack.message for lack in adapter.lacks()[-5:])
        assert adapter.desktop_profile().has() == []

    def test_no_capability_is_left_without_an_implementation_or_a_replacement(self) -> None:
        assert AgentsMdAdapter().capability_gaps() == []

    def test_every_replacement_is_written_and_found_inside_its_message(self) -> None:
        for lack in AgentsMdAdapter().lacks():
            assert lack.replacement.strip()
            assert lack.replacement in lack.message
