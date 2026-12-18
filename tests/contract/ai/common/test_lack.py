from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability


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

    def test_no_capability_is_left_without_an_implementation_or_a_replacement(self) -> None:
        assert AgentsMdAdapter().capability_gaps() == []

    def test_every_replacement_is_written_and_found_inside_its_message(self) -> None:
        for lack in AgentsMdAdapter().lacks():
            assert lack.replacement.strip()
            assert lack.replacement in lack.message
