from __future__ import annotations

# Standard library imports
import shutil
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.exception import (
    SESpecFolderInvalid,
    SESpecFolderMissing,
    SESpecModuleOff,
    SESpecPageUnreadable,
)
from hscaffold.module.spec.folder.folder import SpecFolder
from tests.module.spec.check.helpers import CheckProject


class TestSpecCheck:
    FLOWCHART_MESSAGE = "No mermaid flowchart under"
    SEQUENCE_MESSAGE = "No mermaid sequenceDiagram under"

    def test_a_tree_whose_pages_keep_their_template_prints_nothing_and_exits_0(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        code, output = project.run()

        assert code == ExitCode.SUCCESS
        assert output == ""

    def test_a_blank_section_exits_1_and_names_the_page_and_the_line_of_its_heading(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.RULE_TWO, "## Why\n\nFilled in.\n", "## Why\n\n")
        heading = project.line_of(project.RULE_TWO, "## Why")

        code, output = project.run()

        assert code == ExitCode.FAILURE
        assert project.findings(output) == [
            (project.RULE_TWO, heading, "sections", '"## Why" is blank. Write it, or "None" with a reason.')
        ]
        assert output == (
            f'FAIL  {project.RULE_TWO}  line {heading}  sections  "## Why" is blank. Write it, or "None" with a '
            "reason.\n"
        )

    def test_two_pages_with_the_same_id_are_both_reported(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        twin = f"{project.RULES}/br-f4-01-other-rule.md"
        project.write(twin, project.read(project.RULE_ONE))

        code, output = project.run()

        found = [finding for finding in project.findings(output) if finding[2] == "ids"]
        assert code == ExitCode.FAILURE
        assert {finding[0] for finding in found} == {project.RULE_ONE, twin}
        for page, _, _, message in found:
            other = project.RULE_ONE if page == twin else twin
            assert message.startswith("BR-F4-01 is also the ID of ")
            assert other in message
            assert message.endswith(" Give one of them a new ID.")

    def test_a_cited_id_that_no_page_holds_is_reported_with_its_line(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.USE_CASE, "## Personas\n\nFilled in.", "## Personas\n\nSee BR-F9-99 for the rest.")
        cited = project.line_of(project.USE_CASE, "See BR-F9-99")

        code, output = project.run()

        assert code == ExitCode.FAILURE
        assert project.findings(output) == [(project.USE_CASE, cited, "ids", "BR-F9-99 resolves to no page.")]

    def test_a_link_to_a_missing_file_and_a_link_to_a_missing_anchor_are_both_reported(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(
            project.RULE_ONE,
            "## Why\n\nFilled in.",
            "## Why\n\nSee [a](missing.md) and [b](br-f4-02-second-rule.md#nowhere).",
        )
        file_line = project.line_of(project.RULE_ONE, "See [a]")

        code, output = project.run()

        found = project.findings(output)
        assert code == ExitCode.FAILURE
        assert len(found) == 2
        assert all(
            page == project.RULE_ONE and line == file_line and check == "links" for page, line, check, _ in found
        )
        messages = sorted(message for _, _, _, message in found)
        assert messages[0].startswith("The anchor #nowhere of ")
        assert messages[0].endswith(" does not exist.")
        assert messages[1] == "missing.md does not exist."

    def test_a_remote_link_is_not_fetched_and_is_not_reported(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(
            project.RULE_ONE, "## Why\n\nFilled in.", "## Why\n\nSee [remote](http://127.0.0.1:9/never.md#top)."
        )

        code, output = project.run()

        assert code == ExitCode.SUCCESS
        assert output == ""

    def test_a_page_with_no_breadcrumb_is_reported(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        text = project.read(project.RULE_ONE)
        project.write(project.RULE_ONE, text.split("\n", 2)[2])

        code, output = project.run()

        found = project.findings(output)
        assert code == ExitCode.FAILURE
        assert len(found) == 1
        assert found[0][0] == project.RULE_ONE
        assert found[0][2:] == (
            "navigation",
            "No breadcrumb. Start the page with the links from the home page down to its folder.",
        )

    def test_a_page_with_no_footer_is_reported(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.RULE_ONE, "\n---\n\n⬆️ [Up](README.md)\n", "")

        code, output = project.run()

        found = project.findings(output)
        assert code == ExitCode.FAILURE
        assert len(found) == 1
        assert found[0][0] == project.RULE_ONE
        assert found[0][2:] == (
            "navigation",
            "No footer. End the page with a rule and a line that holds the up link.",
        )

    def test_an_empty_page_exits_1_and_is_reported_by_its_path(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.write(project.RULE_ONE, "")

        code, output = project.run()

        found = project.findings(output)
        assert code == ExitCode.FAILURE
        assert any(item[0] == project.RULE_ONE and item[1] >= 1 for item in found)

    def test_a_page_absent_from_the_contents_of_its_folder_is_reported_on_the_readme(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        readme = f"{project.RULES}/README.md"
        rows = [line for line in project.read(readme).splitlines(keepends=True) if "BR-F4-02" not in line]
        project.write(readme, "".join(rows))

        code, output = project.run()

        found = project.findings(output)
        assert code == ExitCode.FAILURE
        assert len(found) == 1
        assert found[0][0] == readme
        assert found[0][2:] == ("navigation", "BR-F4-02 is not in the Contents.")

    @pytest.mark.parametrize(
        ("old", "new", "message"),
        [
            (CheckProject.FLOWCHART + "\n", "", FLOWCHART_MESSAGE),
            (CheckProject.SEQUENCE + "\n", "", SEQUENCE_MESSAGE),
            ('```mermaid\nflowchart TD\n    A["Start"] --> B["End"]\n```', "```mermaid\n```", FLOWCHART_MESSAGE),
            (
                "```mermaid\nsequenceDiagram\n    actor Persona\n    Persona->>Persona: act\n```",
                "```mermaid\n```",
                SEQUENCE_MESSAGE,
            ),
        ],
        ids=["no-flowchart", "no-sequence", "empty-flowchart", "empty-sequence"],
    )
    def test_a_use_case_with_a_missing_or_empty_diagram_is_reported_under_flowcharts(
        self, tmp_path: Path, old: str, new: str, message: str
    ) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.USE_CASE, old, new)

        code, output = project.run()

        found = [finding for finding in project.findings(output) if finding[2] == "flowcharts"]
        assert code == ExitCode.FAILURE
        assert len(found) == 1
        assert found[0][0] == project.USE_CASE
        assert found[0][3].startswith(message)

    def test_a_folder_that_does_not_exist_is_refused_with_exit_code_2_and_names_specs_folder(
        self, tmp_path: Path
    ) -> None:
        project = CheckProject(tmp_path)
        shutil.rmtree(project.docs)

        with pytest.raises(SESpecFolderMissing) as raised:
            project.run()

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert raised.value.cause == "Cannot check: docs/specs does not exist, the folder of specs.folder."
        assert raised.value.action == "Run hscaffold spec init, or name another folder with --folder."
        assert project.probe.output.getvalue() == ""

    def test_a_tree_just_made_by_spec_init_passes(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path, populate=False)
        init = SpecFolder(project.roots(), "1.0.0", assume_yes=True, console=TerminalConsole(probe=project.probe))
        assert init.init() == ExitCode.SUCCESS

        code, output = project.run()

        assert code == ExitCode.SUCCESS
        assert output == ""

    def test_a_template_override_changes_the_sections_asked_for(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        template = (project.TEMPLATES / "business-rule.md").read_text(encoding="utf-8")
        override = project.root / project.OVERRIDE
        override.parent.mkdir(parents=True)
        override.write_text(template + "\n## Reviewer\n\n_Who reviewed it._\n", encoding="utf-8")

        code, output = project.run()

        found = project.findings(output)
        assert code == ExitCode.FAILURE
        assert {finding[0] for finding in found} == {project.RULE_ONE, project.RULE_TWO}
        assert {finding[2] for finding in found} == {"sections"}
        assert all("## Reviewer" in finding[3] for finding in found)

    def test_findings_are_sorted_by_page_then_line_and_two_runs_print_the_same_text(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.RULE_TWO, "## Why\n\nFilled in.\n", "## Why\n\n")
        project.replace(project.RULE_TWO, "## Examples\n\nFilled in.", "## Examples\n\nSee [a](missing.md) BR-F9-99.")
        project.replace(project.USE_CASE, CheckProject.SEQUENCE + "\n", "")
        project.replace(project.RULE_ONE, "## Why\n\nFilled in.", "## Why\n\nSee BR-F9-98 and [b](gone.md).")

        first_code, first = project.run()
        second_code, second = project.run()

        found = project.findings(first)
        assert first_code == second_code == ExitCode.FAILURE
        assert len(found) >= 5
        assert [(page, line) for page, line, _, _ in found] == sorted((page, line) for page, line, _, _ in found)
        assert first == second

    def test_the_run_changes_no_file(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.RULE_TWO, "## Why\n\nFilled in.\n", "## Why\n\n")
        before = project.snapshot()

        code, _ = project.run()

        assert code == ExitCode.FAILURE
        assert project.snapshot() == before

    def test_a_project_with_the_specs_module_off_is_refused(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path, specs=False)

        with pytest.raises(SESpecModuleOff) as raised:
            project.run()

        assert "modules.specs" in raised.value.cause

    @pytest.mark.parametrize("folder", ["../outside", "/etc", "docs/../../x", ""])
    def test_a_folder_outside_the_project_is_refused(self, tmp_path: Path, folder: str) -> None:
        project = CheckProject(tmp_path)

        with pytest.raises(SESpecFolderInvalid) as raised:
            project.run(folder)

        assert raised.value.EXIT_CODE == ExitCode.USAGE

    def test_a_page_that_is_not_utf_8_ends_with_exit_code_2(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.path(project.RULE_ONE).write_bytes(b"# \xff\xfe not text\n")

        with pytest.raises(SESpecPageUnreadable) as raised:
            project.run()

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert str(Path(project.RULE_ONE)) in raised.value.cause

    def test_the_command_and_the_folder_key_are_the_ones_of_the_command_line(self) -> None:
        assert SpecCheck.COMMAND == "spec check"
        assert SpecCheck.FOLDER_KEY == "specs.folder"
