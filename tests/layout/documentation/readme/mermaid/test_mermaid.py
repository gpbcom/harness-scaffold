from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.readme.mermaid.mermaid import MermaidBlock


class TestMermaidBlock:
    README_BLOCK: ClassVar[List[str]] = [
        "flowchart TD",
        '    CLI["command/: the hscaffold command line"]'
        ' --> MOD["module/: setup, lifecycle, specifications, tickets, rules"]',
        '    MOD --> ENG["engine/: managed files, orchestrator"]',
        '    ENG --> EXT["extension/: registry, catalogue, packs and adapters"]',
        '    EXT --> PACKS["Language packs: python, typescript"]',
        '    EXT --> ADAPTERS["Adapters: AI tools, Git hosts, project managers"]',
        '    EXT --> CORE["core/: configuration, files, Git, credentials, terminal"]',
        '    CORE --> MODELS["model/: the Pydantic models"]',
    ]
    FULL_BODY: ClassVar[List[str]] = [
        "    %% every shape a node may take",
        "    A[Rectangle] --> B(Round)",
        "    C{Rhombus} --> D((Circle))",
        "    E([Stadium]) --> F[[Subroutine]]",
        "    G[(Database)] --> H{{Hexagon}}",
        "    I>Flag] --> J",
        "    lone_node_2",
        "",
        "    A -->|yes| C",
        "    A -- no --> C",
        "    A & B --> C & D",
        "    A --> B --> C",
        '    subgraph one ["The first group"]',
        "        direction LR",
        "        K:::big --> L[Label]:::big",
        "        subgraph two",
        "            M",
        "        end",
        "    end",
        "    classDef big fill:#f96,stroke:#333",
        "    class A,B big",
        "    style C fill:#f9f,stroke-width:4px",
        "    linkStyle 0 stroke:#333",
        '    click D "https://example.org" "Open the page"',
    ]
    LINKS: ClassVar[Tuple[str, ...]] = ("-->", "---", "-.->", "-.-", "==>", "===", "--o", "--x", "<-->")

    def _message(self, reason: str, line: int = 10) -> str:
        return f"Mermaid block at line {line}: {reason}."

    def _problems(self, lines: List[str], line: int = 10) -> List[str]:
        return MermaidBlock(lines, line).problems()

    @pytest.mark.parametrize("header", ["flowchart TD", "flowchart LR", "graph TB"])
    def test_a_well_formed_flowchart_has_no_problem(self, header: str) -> None:
        assert self._problems([header, *self.FULL_BODY]) == []

    @pytest.mark.parametrize("direction", ["TB", "TD", "BT", "LR", "RL"])
    def test_every_direction_is_accepted(self, direction: str) -> None:
        assert self._problems([f"flowchart {direction}", "    A --> B"]) == []

    @pytest.mark.parametrize("link", LINKS)
    def test_every_link_is_accepted_with_and_without_a_label(self, link: str) -> None:
        assert self._problems(["flowchart TD", f"    A {link} B", f"    A {link}|a label| B"]) == []

    @pytest.mark.parametrize("edge", ["A -- some text --> B", "A -. some text .-> B", "A == some text ==> B"])
    def test_a_label_written_inside_the_link_is_accepted(self, edge: str) -> None:
        assert self._problems(["flowchart TD", f"    {edge}"]) == []

    def test_brackets_and_arrows_inside_a_quoted_label_are_not_counted(self) -> None:
        assert self._problems(["flowchart TD", '    A["a ] (b { c"] --> B[")"]']) == []

    def test_the_architecture_block_of_the_root_readme_has_no_problem(self) -> None:
        assert self._problems(self.README_BLOCK, 74) == []

    @pytest.mark.parametrize("lines", [[], [""], ["   ", "%% a comment", "    %% another"]])
    def test_an_empty_block_is_reported(self, lines: List[str]) -> None:
        assert self._problems(lines) == [self._message("the block is empty")]

    @pytest.mark.parametrize(
        ("lines", "word"),
        [
            (["flowgraph TD", "    A --> B"], "flowgraph"),
            (["", "%% a comment", "Flowchart TD"], "Flowchart"),
            (["digraph G {", "    A -> B", "    end"], "digraph"),
        ],
    )
    def test_an_unknown_diagram_type_is_the_only_problem(self, lines: List[str], word: str) -> None:
        assert self._problems(lines) == [self._message(f"unknown diagram type {word!r}")]

    @pytest.mark.parametrize(
        "diagram",
        [
            "sequenceDiagram",
            "classDiagram",
            "stateDiagram",
            "stateDiagram-v2",
            "erDiagram",
            "gantt",
            "pie",
            "journey",
            "mindmap",
            "timeline",
            "gitGraph",
        ],
    )
    def test_every_other_diagram_type_is_accepted(self, diagram: str) -> None:
        assert self._problems([diagram]) == []

    @pytest.mark.parametrize(
        ("header", "word"),
        [("flowchart", "flowchart"), ("flowchart XY", "flowchart"), ("graph", "graph"), ("graph td", "graph")],
    )
    def test_a_flowchart_without_a_known_direction_is_reported(self, header: str, word: str) -> None:
        assert self._problems([header, "    A --> B"]) == [self._message(f"no direction after {word}")]

    @pytest.mark.parametrize("text", ["title a [b", "title a (b", "title a {b", "title a b]", 'title "a b'])
    def test_an_unbalanced_line_is_reported_with_its_line_number(self, text: str) -> None:
        assert self._problems(["pie", '    "Dogs" : 3', text], 7) == [self._message("line 10: unbalanced brackets", 7)]

    @pytest.mark.parametrize("text", ["A[Start --> B", "A(Start --> B", "A{Start --> B", 'A["Start] --> B'])
    def test_an_unbalanced_flowchart_line_is_reported(self, text: str) -> None:
        problems = self._problems(["flowchart TD", f"    {text}"])

        assert problems.count(self._message("line 12: unbalanced brackets")) == 1

    @pytest.mark.parametrize("text", ["A -> B", "A --> ", "--> B", "A B", "A & --> B", "direction XY"])
    def test_a_line_that_is_no_node_edge_or_statement_is_reported(self, text: str) -> None:
        assert self._problems(["flowchart TD", f"    {text}"]) == [
            self._message(f"line 12: {text.strip()!r} is no node, edge or statement")
        ]

    def test_an_end_without_a_subgraph_is_reported(self) -> None:
        lines = ["flowchart TD", "    subgraph one", "    end", "    end"]

        assert self._problems(lines) == [self._message("line 14: end without a block")]

    def test_every_subgraph_left_open_is_reported_in_opening_order(self) -> None:
        lines = ["graph TB", "    subgraph one", "        subgraph two", "            A --> B"]

        assert self._problems(lines) == [
            self._message("a block opened at line 12 is not closed with end"),
            self._message("a block opened at line 13 is not closed with end"),
        ]

    def test_a_sequence_diagram_with_closed_blocks_has_no_problem(self) -> None:
        lines = [
            "sequenceDiagram",
            "    box Team",
            "    participant A",
            "    end",
            "    loop Every minute",
            "        alt ok",
            "            A->>B: ping",
            "        else not ok",
            "            A->>B: retry",
            "        end",
            "    end",
            "    par first",
            "        A->>B: one",
            "    and second",
            "        A->>B: two",
            "    end",
            "    opt maybe",
            "    end",
            "    critical step",
            "    option failure",
            "    end",
            "    break stop",
            "    end",
            "    rect rgb(0, 255, 0)",
            "    end",
        ]

        assert self._problems(lines) == []

    @pytest.mark.parametrize("opener", ["loop", "alt", "opt", "par", "critical", "break", "rect", "box"])
    def test_a_sequence_block_left_open_is_reported(self, opener: str) -> None:
        lines = ["sequenceDiagram", f"    {opener} something", "        A->>B: hello"]

        assert self._problems(lines) == [self._message("a block opened at line 12 is not closed with end")]

    def test_an_end_without_a_sequence_block_is_reported(self) -> None:
        lines = ["sequenceDiagram", "    A->>B: hello", "    end"]

        assert self._problems(lines) == [self._message("line 13: end without a block")]

    @pytest.mark.parametrize(
        ("opener", "word"),
        [("loop", "else"), ("par", "else"), ("loop", "and"), ("alt", "and")],
    )
    def test_a_branch_inside_the_wrong_block_is_reported(self, opener: str, word: str) -> None:
        lines = ["sequenceDiagram", f"    {opener} something", f"    {word} other", "    end"]

        assert self._problems(lines) == [self._message(f"line 13: {word} outside alt or par")]

    @pytest.mark.parametrize("word", ["else", "and"])
    def test_a_branch_outside_any_block_is_reported(self, word: str) -> None:
        lines = ["sequenceDiagram", f"    {word} other"]

        assert self._problems(lines) == [self._message(f"line 12: {word} outside alt or par")]

    @pytest.mark.parametrize(
        "lines",
        [
            ["pie title Pets", '    "Dogs (big)" : 386', '    "Cats" : 85'],
            ["gantt", "    title A plan", "    section One", "    First task :a1, 2026-01-01, 30d"],
        ],
    )
    def test_only_the_type_and_brackets_of_a_pie_or_gantt_are_checked(self, lines: List[str]) -> None:
        assert self._problems(lines) == []

    def test_problems_come_back_in_line_order_with_open_blocks_last(self) -> None:
        lines = [
            "flowchart",
            "    subgraph one",
            "    A -> B",
            "    end",
            "    end",
            "    subgraph two",
            "    C --> ",
        ]

        assert self._problems(lines, 3) == [
            self._message("no direction after flowchart", 3),
            self._message("line 6: 'A -> B' is no node, edge or statement", 3),
            self._message("line 8: end without a block", 3),
            self._message("line 10: 'C -->' is no node, edge or statement", 3),
            self._message("a block opened at line 9 is not closed with end", 3),
        ]
