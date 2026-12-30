from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List, Set, Tuple

from hscaffold.engine.managed.generation.scan.scan import SafetyScan


class TestSafetyScanShipped:
    """Scan the skills and hooks the engine ships (REQ-T08-06, BR-F3-08).

    ``ACCEPTED`` lists the findings the shipped files are allowed to raise, each as ``(path, line, check)`` with a
    reason. It is empty: the 17 pinned expressions, applied line by line to the shipped skill, hook and settings files,
    match nothing.
    """

    ACCEPTED: ClassVar[List[Tuple[str, int, str]]] = []

    SETTINGS: ClassVar[Set[str]] = {"settings.json", "ci/settings.json"}

    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]

    def _shipped(self) -> List[Path]:
        found: List[Path] = []
        folders = sorted(self.ROOT.glob("src/hscaffold/conf/templates/adapter/ai/*"))
        assert folders, "No templates folder of an AI adapter is shipped."
        for templates in folders:
            for path in sorted(templates.rglob("*")):
                relative = path.relative_to(templates)
                if not path.is_file():
                    continue
                if (
                    relative.as_posix() in self.SETTINGS
                    or "skills" in relative.parts
                    or "hooks" in relative.parts
                    or path.name.startswith("hooks")
                ):
                    found.append(path)
        skills = sorted(self.ROOT.glob("src/hscaffold/conf/templates/skill/*/SKILL.md"))
        assert skills, "No skill template is shipped."
        return found + skills

    def _found(self) -> Set[Tuple[str, int, str]]:
        scan = SafetyScan()
        found: Set[Tuple[str, int, str]] = set()
        for path in self._shipped():
            text = path.read_text(encoding="utf-8")
            for finding in scan.scan(path.relative_to(self.ROOT).as_posix(), text):
                found.add((finding.path, finding.line, finding.check))
        return found

    def test_the_shipped_files_include_skills_and_hooks(self) -> None:
        shipped = self._shipped()
        assert shipped, "No shipped skill, hook or settings file was found."
        assert any(path.name == "SKILL.md" for path in shipped)
        assert any(path.name.startswith("hooks") or "hooks" in path.parts for path in shipped)

    def test_the_shipped_files_raise_only_accepted_findings(self) -> None:
        assert self._found() <= set(self.ACCEPTED)

    def test_every_accepted_finding_is_still_found(self) -> None:
        assert set(self.ACCEPTED) <= self._found()
