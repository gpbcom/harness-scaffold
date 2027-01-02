from __future__ import annotations

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from tests.core.instruction.reader.stand_in_reader import StandInReader


class TestInstructionReaderSetting:
    def test_the_base_reader_has_no_setting_reader(self) -> None:
        assert StandInReader().setting_reader() is None

    def test_the_index_of_enforcers_is_enforcement_json(self) -> None:
        assert InstructionReader.ENFORCER_INDEX_NAMES == ("enforcement.json",)
