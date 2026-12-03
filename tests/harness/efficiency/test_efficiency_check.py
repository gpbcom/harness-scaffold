from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.efficiency.helpers import FIRST, REPORT, SECTIONS, efficiency, make_repo, repo_root, report_text


class TestEfficiencyCheck:
    def test_a_done_phase_without_its_report_is_named(self, tmp_path: Path) -> None:
        result = efficiency(make_repo(tmp_path), "check")
        assert result.returncode == 1
        assert f"{REPORT} is missing" in result.stdout
        assert "efficiency.py collect --phase P8" in result.stdout

    def test_a_phase_with_a_ticket_left_needs_no_report_yet(self, tmp_path: Path) -> None:
        result = efficiency(make_repo(tmp_path, merged=[FIRST]), "check")
        assert result.returncode == 0, result.stdout
        assert result.stdout == ""

    def test_a_valid_report_passes(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        (main / REPORT).write_text(report_text(), encoding="utf-8")
        result = efficiency(main, "check", "--phase", "P8")
        assert (result.returncode, result.stdout) == (0, "")

    @pytest.mark.parametrize("section", SECTIONS)
    def test_a_report_without_a_section_is_refused(self, tmp_path: Path, section: str) -> None:
        main = make_repo(tmp_path)
        (main / REPORT).write_text(report_text().replace(f"{section}\n", "Gone.\n"), encoding="utf-8")
        result = efficiency(main, "check")
        assert result.returncode == 1
        assert f"the section '{section}' is missing" in result.stdout

    @pytest.mark.parametrize(
        ("lever", "problem"),
        [
            ("| LV-P8-01 | Shrink | 404 steps | 50M | S | runner.md | soon |", "has no priority"),
            ("| LV-P7-01 | Shrink | 404 steps | 50M | S | runner.md | 🔴 |", "names another phase"),
            ("| LV-P8-01 | Shrink | {{numbers}} | 50M | S | runner.md | 🔴 |", "a placeholder is left"),
            ("| Shrink | 404 steps | 50M | S | runner.md | 🔴 |", "has no lever"),
        ],
    )
    def test_a_report_with_a_bad_lever_or_a_placeholder_is_refused(
        self, tmp_path: Path, lever: str, problem: str
    ) -> None:
        main = make_repo(tmp_path)
        (main / REPORT).write_text(report_text(lever=lever), encoding="utf-8")
        result = efficiency(main, "check")
        assert result.returncode == 1
        assert problem in result.stdout

    def test_the_template_holds_every_section_and_only_placeholders_to_fill(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        template = repo_root() / ".claude" / "skills" / "harness-efficiency" / "templates" / "HARNESS-EFFICIENCY.md"
        (main / REPORT).write_text(template.read_text(encoding="utf-8").replace("{{P<n>}}", "P8"), encoding="utf-8")
        problems = efficiency(main, "check").stdout.splitlines()
        assert problems
        assert all("placeholder" in line or "has no lever" in line for line in problems), problems
