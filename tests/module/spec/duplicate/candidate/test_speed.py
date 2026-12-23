from __future__ import annotations

from pathlib import Path
from time import perf_counter

from tests.module.spec.duplicate.candidate.candidate.helpers import PairProject


class TestSpeed:
    PERSONA_COUNT = 200
    ENTITY_COUNT = 500
    FIELD_COUNT = 10
    LIMIT_S = 10.0

    def test_200_personas_and_500_entities_are_compared_in_under_10_seconds(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        for number in range(1, self.PERSONA_COUNT + 1):
            project.persona(number, f"Persona {number}")
        for number in range(1, self.ENTITY_COUNT + 1):
            fields = [f"field-{number}-{index}" for index in range(self.FIELD_COUNT)]
            project.entity(number, f"Entity {number}", fields)
        finder = project.finder()
        documents = finder.tree.pages()

        started = perf_counter()
        pairs = finder.candidates(documents)
        elapsed_s = perf_counter() - started

        assert len(documents) == self.PERSONA_COUNT + self.ENTITY_COUNT
        assert pairs == []
        assert elapsed_s < self.LIMIT_S
