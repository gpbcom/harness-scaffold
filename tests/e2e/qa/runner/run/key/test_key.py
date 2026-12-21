from __future__ import annotations

import hashlib
import json

import pytest

from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.module.qa.runner.run.key.key import RunKey

CHANGED = {
    "release": "2.0.0",
    "build": "build-2",
    "spec-checksum": "b" * 64,
    "fleet-version": "9.9",
    "seed": "other-seed",
}


def a_run_input(**changes: str) -> RunInput:
    values = {
        "release": "1.0.0",
        "build": "build-1",
        "spec-checksum": "a" * 64,
        "fleet-version": "1.0",
        "seed": "seed-1",
    }
    values.update(changes)
    return RunInput.model_validate(values)


class TestRunKey:
    def test_the_key_is_the_first_twelve_hex_characters_of_the_sha256(self) -> None:
        run_input = a_run_input()
        payload = json.dumps(run_input.model_dump(mode="json", by_alias=True), sort_keys=True, separators=(",", ":"))
        expected = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]
        key = RunKey().compute(run_input)
        assert key == expected
        assert len(key) == RunKey.LENGTH == 12
        assert key == key.lower()
        assert all(character in "0123456789abcdef" for character in key)

    def test_the_same_input_always_gives_the_same_key(self) -> None:
        assert RunKey().compute(a_run_input()) == RunKey().compute(a_run_input())

    @pytest.mark.parametrize("field", sorted(CHANGED))
    def test_changing_one_field_changes_the_key(self, field: str) -> None:
        changed = a_run_input(**{field: CHANGED[field]})
        assert RunKey().compute(changed) != RunKey().compute(a_run_input())

    def test_the_run_id_reads_release_key_and_attempt(self) -> None:
        run_input = a_run_input()
        run_key = RunKey()
        assert run_key.run_id(run_input, 3) == f"1.0.0-{run_key.compute(run_input)}-a3"
