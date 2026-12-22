from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from hscaffold.model.module.qa.enums import PersonaVerdict, ReleaseStatus
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.verdict.exception import SEVerdictUnwritable
from hscaffold.module.qa.verdict.store.store import VerdictStore


def a_verdict(persona: str = "buyer", release: str = "1.4") -> RunVerdict:
    return RunVerdict.model_validate(
        {
            "run-id": f"{release}-7c21e0a94b1f-a1",
            "run-key": "7c21e0a94b1f",
            "script-results": [],
            "persona-verdicts": {persona: PersonaVerdict.USABLE.value},
            "release-status": ReleaseStatus.PASS.value,
            "degraded": False,
            "counts": {},
            "coverage": {"covered": 22, "delivered": 25},
        }
    )


class TestVerdictStore:
    def test_the_file_is_named_verdicts_json(self) -> None:
        assert VerdictStore.FILE_NAME == "verdicts.json"

    def test_dump_is_sorted_key_json_with_a_final_newline_and_lf_ends(self) -> None:
        data = VerdictStore().dump(a_verdict())
        text = data.decode("utf-8")
        assert text.endswith("}\n")
        assert "\r" not in text
        assert list(json.loads(text)) == sorted(json.loads(text))
        assert text == json.dumps(json.loads(text), sort_keys=True, indent=2, ensure_ascii=False) + "\n"

    def test_dump_uses_the_kebab_case_keys_and_leaves_out_none(self) -> None:
        document = json.loads(VerdictStore().dump(a_verdict()))
        assert document["run-id"] == "1.4-7c21e0a94b1f-a1"
        assert "cost" not in document

    def test_dump_keeps_non_ascii_characters_as_utf_8(self) -> None:
        data = VerdictStore().dump(a_verdict(release="1.4-é"))
        assert "1.4-é-7c21e0a94b1f-a1".encode() in data

    def test_write_writes_verdicts_json_in_the_folder_and_returns_its_path(self, tmp_path: Path) -> None:
        folder = tmp_path / "runs" / "1.4-7c21e0a94b1f-a1"
        path = VerdictStore().write(folder, a_verdict())
        assert path == folder / "verdicts.json"
        assert path.read_bytes() == VerdictStore().dump(a_verdict())

    def test_two_writes_of_the_same_verdict_give_identical_bytes(self, tmp_path: Path) -> None:
        store = VerdictStore()
        first = store.write(tmp_path, a_verdict()).read_bytes()
        assert store.write(tmp_path, a_verdict()).read_bytes() == first

    def test_a_second_write_of_the_same_verdict_leaves_the_file_untouched(self, tmp_path: Path) -> None:
        store = VerdictStore()
        path = store.write(tmp_path, a_verdict())
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        store.write(tmp_path, a_verdict())
        assert path.stat().st_mtime_ns == 1_000_000_000

    def test_a_folder_that_cannot_be_created_is_refused(self, tmp_path: Path) -> None:
        blocker = tmp_path / "runs"
        blocker.write_text("a file, not a folder", encoding="utf-8")
        with pytest.raises(SEVerdictUnwritable):
            VerdictStore().write(blocker / "run", a_verdict())
