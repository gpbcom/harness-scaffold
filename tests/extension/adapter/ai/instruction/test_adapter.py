from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter


class TestInstructionReaderDefault:
    def test_the_agents_md_adapter_reads_no_instruction_file(self) -> None:
        assert AgentsMdAdapter().instruction_reader() is None

    def test_the_antigravity_adapter_reads_no_instruction_file(self) -> None:
        assert AntigravityAdapter().instruction_reader() is None
