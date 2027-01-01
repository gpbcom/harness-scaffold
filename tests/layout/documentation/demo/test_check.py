from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Optional, Tuple

import pytest

from tests.layout.documentation.demo.caption.caption import CaptionTrack
from tests.layout.documentation.demo.check import DemoCheck
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard
from tests.layout.documentation.demo.tape.tape import RecordingTape


class TestDemoCheck:
    FIXTURE: ClassVar[Path] = Path(__file__).resolve().parent / "fixture"
    APPLIED_LAST: ClassVar[Tuple[str, ...]] = ("hidden", "stale")

    def _put(self, source: Path, target: Path) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

    def _overlay(self, case: str, root: Path) -> None:
        source = self.FIXTURE / case
        for fixture in sorted(source.rglob("*.txt")):
            self._put(fixture, root / fixture.relative_to(source).with_suffix(""))

    def _generate(self, root: Path, case: Optional[str]) -> None:
        storyboard = Storyboard.read(root / DemoCheck.STORYBOARD)
        (root / DemoCheck.TAPE).write_text(RecordingTape(storyboard).render(), encoding="utf-8")
        captions = root / DemoCheck.CAPTIONS
        captions.write_text(CaptionTrack(storyboard).render(), encoding="utf-8")
        if case == "stale":
            self._put(self.FIXTURE / case / f"{DemoCheck.CAPTIONS}.txt", captions)
        self._put(captions, root / DemoCheck.SITE_CAPTIONS)
        card = storyboard.card_scenes()[0].card
        assert card is not None
        self._put(root / DemoCheck.CARDS / card, root / DemoCheck.SITE_POSTER)

    def _hide_a_line(self, root: Path) -> None:
        tape = root / DemoCheck.TAPE
        lines = tape.read_text(encoding="utf-8").splitlines()
        after = lines.index("Hide") + 1
        added = (self.FIXTURE / "hidden" / "tape-line.txt").read_text(encoding="utf-8").splitlines()
        tape.write_text("\n".join([*lines[:after], *added, *lines[after:]]) + "\n", encoding="utf-8")

    def _apply(self, root: Path, case: Optional[str]) -> None:
        self._overlay("clean", root)
        if case is not None and case not in self.APPLIED_LAST:
            self._overlay(case, root)
        if case != "schema":
            self._generate(root, case)
        if case == "hidden":
            self._hide_a_line(root)

    def test_the_clean_set_has_no_problem(self, tmp_path: Path) -> None:
        self._apply(tmp_path, None)

        assert DemoCheck(tmp_path).problems() == []

    @pytest.mark.parametrize(
        ("case", "prefix"),
        [
            ("schema", "schema: "),
            ("style", "style: "),
            ("pacing", "pacing: "),
            ("topic", "topic: adoption"),
            ("command", "command: "),
            ("hidden", "hidden: "),
            ("output", "output: "),
            ("live", "live: "),
            ("caption", "caption: "),
            ("contrast", "contrast: "),
            ("card", "card: "),
            ("scan", "scan: "),
            ("stale", "stale: "),
            ("page", "page: "),
            ("record", "record: "),
        ],
    )
    def test_a_broken_set_has_exactly_the_problem_of_its_rule(self, tmp_path: Path, case: str, prefix: str) -> None:
        self._apply(tmp_path, case)

        problems = DemoCheck(tmp_path).problems()

        assert len(problems) == 1, problems
        assert problems[0].startswith(prefix), problems
