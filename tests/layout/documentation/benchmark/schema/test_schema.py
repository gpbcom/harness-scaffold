from __future__ import annotations

import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Union

import pytest
import yaml

from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile


class TestBenchmarkFile:
    # What yaml.safe_dump writes here: JSON values and the dates that JsonValue leaves out.
    Node = Union[None, bool, int, float, str, datetime.date, List["Node"], Dict[str, "Node"]]

    def _a_document(self) -> Dict[str, Node]:
        return {
            "date": datetime.date(2026, 12, 29),
            "engine-version": "1.0.0",
            "key-figures": ["contenders", "criteria", "engine-top"],
            "groups": [{"id": "planning", "title": "Planning"}, {"id": "delivery", "title": "Delivery"}],
            "criteria": [
                {"id": "plans", "title": "Plans the work", "group": "planning"},
                {"id": "tokens", "title": "Spends few tokens", "group": "delivery", "head-to-head": "tokens-used"},
            ],
            "contenders": [
                {
                    "id": "harness-scaffold",
                    "name": "Harness-Scaffold",
                    "maker": "The project",
                    "version": "1.0.0",
                    "summary": "An engine for ticket harnesses.",
                },
                {
                    "id": "bmad",
                    "name": "BMAD",
                    "maker": "BMAD Code",
                    "version": "6.0.0",
                    "summary": "A method of agents.",
                    "scored": True,
                    "sources": [
                        {"url": "https://example.org/bmad", "read": datetime.date(2026, 12, 1), "vendor": True},
                        {"url": "http://example.org/notes"},
                    ],
                },
                {
                    "id": "other",
                    "name": "Other",
                    "maker": "Someone",
                    "version": "2.1",
                    "summary": "Only in tool by tool.",
                    "scored": False,
                },
            ],
            "cells": [
                {"contender": "harness-scaffold", "criterion": "plans", "score": "✅", "words": "A task graph."},
                {
                    "contender": "bmad",
                    "criterion": "plans",
                    "score": "🟡",
                    "words": "Stories.",
                    "sources": [{"url": "https://example.org/stories", "read": datetime.date(2026, 12, 2)}],
                    "evidence": "../manual/plan.md",
                    "judgement": True,
                    "value": "12 minutes",
                },
            ],
            "coming-next": [{"title": "A dashboard", "ticket": "T10.01"}],
        }

    def _write(self, folder: Path, content: str) -> Path:
        path = folder / "benchmark.yaml"
        path.write_text(content, encoding="utf-8")
        return path

    def _read(self, folder: Path, document: Dict[str, Node]) -> Benchmark:
        content = yaml.safe_dump(document, allow_unicode=True, sort_keys=False)
        return BenchmarkFile(self._write(folder, content)).read()

    def _refusal(self, folder: Path, document: Dict[str, Node]) -> str:
        with pytest.raises(ValueError, match=r"\S") as error:
            self._read(folder, document)
        return str(error.value)

    def _parent(
        self, document: Dict[str, Node], keys: Tuple[Union[str, int], ...]
    ) -> Union[Dict[str, Node], List[Node]]:
        node: Union[Dict[str, TestBenchmarkFile.Node], List[TestBenchmarkFile.Node]] = document
        for key in keys[:-1]:
            child = node[str(key)] if isinstance(node, dict) else node[int(key)]
            assert isinstance(child, (dict, list))
            node = child
        return node

    def _get(self, document: Dict[str, Node], keys: Tuple[Union[str, int], ...]) -> Node:
        parent = self._parent(document, keys)
        return parent[str(keys[-1])] if isinstance(parent, dict) else parent[int(keys[-1])]

    def _set(self, document: Dict[str, Node], keys: Tuple[Union[str, int], ...], value: Node) -> None:
        parent = self._parent(document, keys)
        if isinstance(parent, dict):
            parent[str(keys[-1])] = value
        else:
            parent[int(keys[-1])] = value

    def _delete(self, document: Dict[str, Node], keys: Tuple[Union[str, int], ...]) -> None:
        parent = self._parent(document, keys)
        if isinstance(parent, dict):
            del parent[str(keys[-1])]
        else:
            del parent[int(keys[-1])]

    def _list(self, document: Dict[str, Node], key: str) -> List[Node]:
        node = document[key]
        assert isinstance(node, list)
        return node

    def test_a_full_file_is_read_into_a_benchmark(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert benchmark == Benchmark(
            date=datetime.date(2026, 12, 29),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "engine-top"],
            groups={"planning": "Planning", "delivery": "Delivery"},
            criteria=[
                Criterion(id="plans", title="Plans the work", group="planning", head_to_head=None),
                Criterion(id="tokens", title="Spends few tokens", group="delivery", head_to_head="tokens-used"),
            ],
            contenders=[
                Contender(
                    id="harness-scaffold",
                    name="Harness-Scaffold",
                    maker="The project",
                    version="1.0.0",
                    summary="An engine for ticket harnesses.",
                    scored=True,
                    sources=[],
                ),
                Contender(
                    id="bmad",
                    name="BMAD",
                    maker="BMAD Code",
                    version="6.0.0",
                    summary="A method of agents.",
                    scored=True,
                    sources=[
                        Source(url="https://example.org/bmad", read=datetime.date(2026, 12, 1), vendor=True),
                        Source(url="http://example.org/notes", read=None, vendor=False),
                    ],
                ),
                Contender(
                    id="other",
                    name="Other",
                    maker="Someone",
                    version="2.1",
                    summary="Only in tool by tool.",
                    scored=False,
                    sources=[],
                ),
            ],
            cells=[
                Cell(
                    contender="harness-scaffold",
                    criterion="plans",
                    score="✅",
                    words="A task graph.",
                    sources=[],
                    evidence=None,
                    judgement=False,
                    value=None,
                ),
                Cell(
                    contender="bmad",
                    criterion="plans",
                    score="🟡",
                    words="Stories.",
                    sources=[Source(url="https://example.org/stories", read=datetime.date(2026, 12, 2), vendor=False)],
                    evidence="../manual/plan.md",
                    judgement=True,
                    value="12 minutes",
                ),
            ],
            coming_next=[("A dashboard", "T10.01")],
        )

    def test_the_groups_keep_the_order_of_the_file(self, tmp_path: Path) -> None:
        document = self._a_document()
        document["groups"] = [{"id": "planning", "title": "Planning"}, {"id": "delivery", "title": "Delivery"}]
        self._list(document, "groups").reverse()

        assert list(self._read(tmp_path, document).groups) == ["delivery", "planning"]

    def test_a_file_without_coming_next_has_none(self, tmp_path: Path) -> None:
        document = self._a_document()
        del document["coming-next"]

        assert self._read(tmp_path, document).coming_next == []

    def test_the_cell_of_a_pair_is_returned(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert benchmark.cell("bmad", "plans") == benchmark.cells[1]

    @pytest.mark.parametrize(("contender", "criterion"), [("bmad", "tokens"), ("other", "plans"), ("unknown", "plans")])
    def test_an_absent_cell_is_none(self, tmp_path: Path, contender: str, criterion: str) -> None:
        assert self._read(tmp_path, self._a_document()).cell(contender, criterion) is None

    def test_the_scored_contenders_are_returned_in_file_order_with_the_engine(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert [contender.id for contender in benchmark.scored()] == ["harness-scaffold", "bmad"]

    @pytest.mark.parametrize("content", ["", "- date\n- cells\n", "just words\n", "12\n"])
    def test_a_file_that_is_no_mapping_is_refused(self, tmp_path: Path, content: str) -> None:
        path = self._write(tmp_path, content)

        with pytest.raises(ValueError, match=r"\S"):
            BenchmarkFile(path).read()

    @pytest.mark.parametrize(
        ("keys", "path"),
        [
            (("colour",), ""),
            (("groups", 0, "colour"), "groups[0]"),
            (("criteria", 0, "colour"), "criteria[0]"),
            (("contenders", 1, "colour"), "contenders[1]"),
            (("contenders", 1, "sources", 0, "colour"), "contenders[1].sources[0]"),
            (("cells", 1, "colour"), "cells[1]"),
            (("cells", 1, "sources", 0, "colour"), "cells[1].sources[0]"),
            (("coming-next", 0, "colour"), "coming-next[0]"),
        ],
    )
    def test_an_unknown_key_is_refused(self, tmp_path: Path, keys: Tuple[Union[str, int], ...], path: str) -> None:
        document = self._a_document()
        self._set(document, keys, "blue")

        message = self._refusal(tmp_path, document)

        assert path in message
        assert "colour" in message

    @pytest.mark.parametrize(
        ("keys", "path"),
        [
            (("date",), ""),
            (("engine-version",), ""),
            (("key-figures",), ""),
            (("groups",), ""),
            (("criteria",), ""),
            (("contenders",), ""),
            (("cells",), ""),
            (("groups", 0, "id"), "groups[0]"),
            (("groups", 0, "title"), "groups[0]"),
            (("criteria", 0, "id"), "criteria[0]"),
            (("criteria", 0, "title"), "criteria[0]"),
            (("criteria", 0, "group"), "criteria[0]"),
            (("contenders", 1, "id"), "contenders[1]"),
            (("contenders", 1, "name"), "contenders[1]"),
            (("contenders", 1, "maker"), "contenders[1]"),
            (("contenders", 1, "version"), "contenders[1]"),
            (("contenders", 1, "summary"), "contenders[1]"),
            (("contenders", 1, "sources", 0, "url"), "contenders[1].sources[0]"),
            (("cells", 0, "contender"), "cells[0]"),
            (("cells", 0, "criterion"), "cells[0]"),
            (("cells", 0, "score"), "cells[0]"),
            (("cells", 0, "words"), "cells[0]"),
            (("coming-next", 0, "title"), "coming-next[0]"),
            (("coming-next", 0, "ticket"), "coming-next[0]"),
        ],
    )
    def test_a_missing_required_key_is_refused(
        self, tmp_path: Path, keys: Tuple[Union[str, int], ...], path: str
    ) -> None:
        document = self._a_document()
        self._delete(document, keys)

        message = self._refusal(tmp_path, document)

        assert path in message
        assert str(keys[-1]) in message

    @pytest.mark.parametrize(
        ("keys", "value", "path"),
        [
            (("date",), "2026-12-29", "date"),
            (("date",), 20261229, "date"),
            (("engine-version",), 1, "engine-version"),
            (("key-figures",), "contenders", "key-figures"),
            (("groups",), {"id": "planning"}, "groups"),
            (("criteria",), "plans", "criteria"),
            (("contenders",), "bmad", "contenders"),
            (("cells",), {}, "cells"),
            (("coming-next",), "soon", "coming-next"),
            (("groups", 0), "planning", "groups[0]"),
            (("groups", 0, "title"), 3, "groups[0].title"),
            (("criteria", 1, "head-to-head"), 3, "criteria[1].head-to-head"),
            (("contenders", 1, "version"), 6.0, "contenders[1].version"),
            (("contenders", 1, "scored"), "yes", "contenders[1].scored"),
            (("contenders", 1, "sources"), "https://example.org", "contenders[1].sources"),
            (("contenders", 1, "sources", 0, "read"), "2026-12-01", "contenders[1].sources[0].read"),
            (("contenders", 1, "sources", 0, "vendor"), 1, "contenders[1].sources[0].vendor"),
            (("cells", 0, "words"), ["A"], "cells[0].words"),
            (("cells", 0, "sources"), {}, "cells[0].sources"),
            (("cells", 1, "evidence"), 2, "cells[1].evidence"),
            (("cells", 1, "judgement"), "no", "cells[1].judgement"),
            (("cells", 1, "value"), 12, "cells[1].value"),
            (("coming-next", 0, "ticket"), 10, "coming-next[0].ticket"),
        ],
    )
    def test_a_value_of_the_wrong_type_is_refused(
        self,
        tmp_path: Path,
        keys: Tuple[Union[str, int], ...],
        value: Node,
        path: str,
    ) -> None:
        document = self._a_document()
        self._set(document, keys, value)

        assert path in self._refusal(tmp_path, document)

    @pytest.mark.parametrize(
        ("keys", "value", "path"),
        [
            (("engine-version",), "", "engine-version"),
            (("groups", 0, "id"), "  ", "groups[0].id"),
            (("criteria", 0, "title"), "", "criteria[0].title"),
            (("contenders", 1, "name"), "   ", "contenders[1].name"),
            (("cells", 0, "words"), "", "cells[0].words"),
            (("coming-next", 0, "title"), "", "coming-next[0].title"),
        ],
    )
    def test_an_empty_string_is_refused(
        self, tmp_path: Path, keys: Tuple[Union[str, int], ...], value: str, path: str
    ) -> None:
        document = self._a_document()
        self._set(document, keys, value)

        assert path in self._refusal(tmp_path, document)

    @pytest.mark.parametrize("url", ["ftp://example.org", "example.org", "../manual/plan.md", "file:///etc/hosts"])
    def test_a_url_that_is_not_http_or_https_is_refused(self, tmp_path: Path, url: str) -> None:
        document = self._a_document()
        self._set(document, ("cells", 1, "sources", 0, "url"), url)

        assert "cells[1].sources[0].url" in self._refusal(tmp_path, document)

    @pytest.mark.parametrize("score", ["yes", "✔", "✅✅"])
    def test_a_score_that_is_not_a_symbol_of_the_order_is_refused(self, tmp_path: Path, score: str) -> None:
        document = self._a_document()
        self._set(document, ("cells", 0, "score"), score)

        assert "cells[0].score" in self._refusal(tmp_path, document)

    @pytest.mark.parametrize("score", ["✅", "🔌", "🟡", "❌", "❔", "➖"])
    def test_every_symbol_of_the_order_is_a_score(self, tmp_path: Path, score: str) -> None:
        document = self._a_document()
        self._set(document, ("cells", 0, "score"), score)

        assert self._read(tmp_path, document).cells[0].score == score

    @pytest.mark.parametrize(
        ("section", "path"), [("groups", "groups[2]"), ("criteria", "criteria[2]"), ("contenders", "contenders[3]")]
    )
    def test_a_duplicate_id_is_refused(self, tmp_path: Path, section: str, path: str) -> None:
        document = self._a_document()
        first = self._get(document, (section, 0))
        assert isinstance(first, dict)
        self._list(document, section).append(dict(first))

        assert path in self._refusal(tmp_path, document)

    def test_a_duplicate_cell_is_refused(self, tmp_path: Path) -> None:
        document = self._a_document()
        self._list(document, "cells").append(
            {"contender": "bmad", "criterion": "plans", "score": "❌", "words": "Again."}
        )

        assert "cells[2]" in self._refusal(tmp_path, document)

    @pytest.mark.parametrize(
        ("keys", "value", "path"),
        [
            (("criteria", 1, "group"), "unknown", "criteria[1].group"),
            (("cells", 1, "contender"), "unknown", "cells[1].contender"),
            (("cells", 1, "criterion"), "unknown", "cells[1].criterion"),
        ],
    )
    def test_a_reference_to_an_unknown_id_is_refused(
        self, tmp_path: Path, keys: Tuple[Union[str, int], ...], value: str, path: str
    ) -> None:
        document = self._a_document()
        self._set(document, keys, value)

        assert path in self._refusal(tmp_path, document)

    def test_a_cell_of_an_unscored_contender_is_refused(self, tmp_path: Path) -> None:
        document = self._a_document()
        self._set(document, ("cells", 1, "contender"), "other")

        assert "cells[1].contender" in self._refusal(tmp_path, document)

    @pytest.mark.parametrize(
        "figures",
        [
            [],
            ["contenders", "criteria"],
            ["contenders", "criteria", "groups", "sources", "engine-top", "engine-sole-top"],
        ],
    )
    def test_too_few_or_too_many_key_figures_are_refused(self, tmp_path: Path, figures: List[str]) -> None:
        document = self._a_document()
        document["key-figures"] = list(figures)

        assert "key-figures" in self._refusal(tmp_path, document)

    @pytest.mark.parametrize(
        "figures",
        [
            ["groups", "sources", "engine-sole-top"],
            ["contenders", "criteria", "groups", "sources", "engine-top"],
        ],
    )
    def test_three_to_five_key_figures_are_accepted(self, tmp_path: Path, figures: List[str]) -> None:
        document = self._a_document()
        document["key-figures"] = list(figures)

        assert self._read(tmp_path, document).key_figures == figures

    def test_an_unknown_key_figure_is_refused(self, tmp_path: Path) -> None:
        document = self._a_document()
        document["key-figures"] = ["contenders", "criteria", "stars"]

        assert "key-figures" in self._refusal(tmp_path, document)

    def test_a_file_without_the_engine_among_the_contenders_is_refused(self, tmp_path: Path) -> None:
        document = self._a_document()
        self._delete(document, ("contenders", 0))
        self._delete(document, ("cells", 0))

        assert "contenders" in self._refusal(tmp_path, document)
