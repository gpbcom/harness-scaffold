from __future__ import annotations

import datetime
import re
from pathlib import Path
from typing import Dict, List, Tuple, Union

import pytest
import yaml
from pydantic import JsonValue

from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.data.section.combination import Combination
from tests.layout.documentation.benchmark.data.section.context import Context
from tests.layout.documentation.benchmark.data.section.figure import Figure
from tests.layout.documentation.benchmark.data.section.need import Need
from tests.layout.documentation.benchmark.data.section.profile import Profile
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.schema.field.field import YamlFields
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile
from tests.layout.documentation.benchmark.schema.section.section import BenchmarkSections


class TestBenchmarkSections:
    # What yaml.safe_dump writes here: JSON values and the dates that JsonValue leaves out.
    Node = Union[None, bool, int, float, str, datetime.date, List["Node"], Dict[str, "Node"]]
    Keys = Tuple[Union[str, int], ...]

    DATE = datetime.date(2026, 12, 29)
    READ = datetime.date(2026, 12, 1)
    ENGINE = "harness-scaffold"
    SECTIONS = ("profiles", "contexts", "combinations", "better-fit", "evidence")

    def _a_source(self, name: str) -> Dict[str, Node]:
        return {"url": f"https://example.org/{name}", "read": self.READ}

    def _the_source(self, name: str, vendor: bool = False) -> Source:
        return Source(url=f"https://example.org/{name}", read=self.READ, vendor=vendor)

    def _a_contender(self, identifier: str) -> Dict[str, Node]:
        return {
            "id": identifier,
            "name": identifier.title(),
            "maker": "Someone",
            "version": "1.0.0",
            "summary": "A tool.",
        }

    def _a_profile(self, contender: str) -> Dict[str, Node]:
        return {
            "contender": contender,
            "what": f"What {contender} is.",
            "strengths": ["Fast to start.", "Well known."],
            "gaps": ["No gates."],
            "choose-when": "The work is small.",
            "sources": [self._a_source(contender)],
        }

    def _a_need(self, identifier: str) -> Dict[str, Node]:
        return {"id": identifier, "need": "A hosted service", "tools": ["bmad"], "why": "It is hosted"}

    def _a_figure(self, identifier: str) -> Dict[str, Node]:
        return {"id": identifier, "label": "Tokens read", "value": "1.24 billion", "basis": "Measured in December 2026"}

    def _an_old_document(self) -> Dict[str, Node]:
        return {
            "date": self.DATE,
            "engine-version": "1.0.0",
            "key-figures": ["contenders", "criteria", "engine-top"],
            "groups": [{"id": "planning", "title": "Planning"}, {"id": "delivery", "title": "Delivery"}],
            "criteria": [
                {"id": "plans", "title": "Plans the work", "group": "planning"},
                {"id": "tokens", "title": "Spends few tokens", "group": "delivery", "head-to-head": "tokens-used"},
            ],
            "contenders": [
                self._a_contender(self.ENGINE),
                {**self._a_contender("bmad"), "sources": [self._a_source("contender")]},
                {**self._a_contender("other"), "scored": False},
            ],
            "cells": [
                {
                    "contender": "bmad",
                    "criterion": "plans",
                    "score": "🟡",
                    "words": "Stories.",
                    "sources": [self._a_source("cell")],
                },
            ],
            "coming-next": [{"title": "A dashboard", "ticket": "T10.01"}],
        }

    def _a_document(self) -> Dict[str, Node]:
        document = self._an_old_document()
        document["groups"] = [
            {"id": "planning", "title": "Planning", "part": "matrix"},
            {"id": "wording", "title": "Wording", "part": "ambiguity"},
            {"id": "delivery", "title": "Delivery"},
            {"id": "scale", "title": "Scale", "part": "ambiguity"},
        ]
        document["profiles"] = [self._a_profile("other"), self._a_profile("bmad")]
        document["contexts"] = [
            {
                "context": "A prototype",
                "use": ["other", "bmad"],
                "why": "It is quick.",
                "engine": "Too much ceremony.",
                "sources": [self._a_source("context")],
            },
            {"context": "A team", "use": [self.ENGINE], "why": "It has gates.", "engine": "Its home."},
        ]
        document["combinations"] = [
            {
                "title": "Stories then gates",
                "tools": ["bmad", self.ENGINE],
                "how": "Write stories with one.",
                "why": "Each does its part.",
                "sources": [self._a_source("cell")],
            },
            {"title": "Two tools", "tools": ["other"], "how": "Side by side.", "why": "They do not overlap."},
        ]
        document["better-fit"] = [
            {
                **self._a_need("hosted"),
                "tools": ["other", "bmad"],
                "criteria": ["tokens", "plans"],
                "weak-point": True,
                "sources": [self._a_source("need")],
            },
            self._a_need("small"),
        ]
        document["evidence"] = [
            {**self._a_figure("tokens-read"), "sources": [{**self._a_source("figure"), "vendor": True}]},
            self._a_figure("runs"),
        ]
        return document

    def _read(self, folder: Path, document: Dict[str, Node]) -> Benchmark:
        path = folder / "benchmark.yaml"
        path.write_text(yaml.safe_dump(document, allow_unicode=True, sort_keys=False), encoding="utf-8")
        return BenchmarkFile(path).read()

    def _parent(self, document: Dict[str, Node], keys: Keys) -> Union[Dict[str, Node], List[Node]]:
        node: Union[Dict[str, TestBenchmarkSections.Node], List[TestBenchmarkSections.Node]] = document
        for key in keys[:-1]:
            child = node[str(key)] if isinstance(node, dict) else node[int(key)]
            assert isinstance(child, (dict, list))
            node = child
        return node

    def _set(self, document: Dict[str, Node], keys: Keys, value: Node) -> None:
        parent = self._parent(document, keys)
        if isinstance(parent, dict):
            parent[str(keys[-1])] = value
        else:
            parent[int(keys[-1])] = value

    def _delete(self, document: Dict[str, Node], keys: Keys) -> None:
        parent = self._parent(document, keys)
        if isinstance(parent, dict):
            del parent[str(keys[-1])]
        else:
            del parent[int(keys[-1])]

    def _refuses(self, folder: Path, document: Dict[str, Node], path: str) -> str:
        with pytest.raises(ValueError, match=re.escape(path)) as error:
            self._read(folder, document)
        return str(error.value)

    def _raw(self, rows: List[Dict[str, Node]]) -> JsonValue:
        """The rows as the reader gets them from YAML, their dates included."""
        value: JsonValue = yaml.safe_load(yaml.safe_dump(rows, sort_keys=False))
        return value

    def _contenders(self) -> List[Contender]:
        return [
            Contender(identifier, identifier.title(), "Someone", "1.0.0", "A tool.", True, [])
            for identifier in (self.ENGINE, "bmad", "other")
        ]

    def _criteria(self) -> List[Criterion]:
        return [Criterion("plans", "Plans the work", "planning", None)]

    def test_the_bounds_of_the_sections_are_stated(self) -> None:
        assert BenchmarkSections.NEEDS_MAX == 15
        assert BenchmarkSections.PARTS == ("matrix", "ambiguity")

    def test_the_profiles_are_read_in_file_order(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert benchmark.profiles == [
            Profile(
                contender=contender,
                what=f"What {contender} is.",
                strengths=["Fast to start.", "Well known."],
                gaps=["No gates."],
                choose_when="The work is small.",
                sources=[self._the_source(contender)],
            )
            for contender in ("other", "bmad")
        ]

    def test_the_contexts_are_read_in_file_order(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert benchmark.contexts == [
            Context(
                context="A prototype",
                use=["other", "bmad"],
                why="It is quick.",
                engine="Too much ceremony.",
                sources=[self._the_source("context")],
            ),
            Context(context="A team", use=[self.ENGINE], why="It has gates.", engine="Its home.", sources=[]),
        ]

    def test_the_combinations_are_read_in_file_order(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert benchmark.combinations == [
            Combination(
                title="Stories then gates",
                tools=["bmad", self.ENGINE],
                how="Write stories with one.",
                why="Each does its part.",
                sources=[self._the_source("cell")],
            ),
            Combination(
                title="Two tools", tools=["other"], how="Side by side.", why="They do not overlap.", sources=[]
            ),
        ]

    def test_the_needs_are_read_from_better_fit_in_file_order(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert benchmark.needs == [
            Need(
                id="hosted",
                need="A hosted service",
                tools=["other", "bmad"],
                why="It is hosted",
                criteria=["tokens", "plans"],
                weak_point=True,
                sources=[self._the_source("need")],
            ),
            Need(
                id="small",
                need="A hosted service",
                tools=["bmad"],
                why="It is hosted",
                criteria=[],
                weak_point=False,
                sources=[],
            ),
        ]

    def test_the_figures_of_the_evidence_are_read_in_file_order(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert benchmark.evidence == [
            Figure(
                id="tokens-read",
                label="Tokens read",
                value="1.24 billion",
                basis="Measured in December 2026",
                sources=[self._the_source("figure", vendor=True)],
            ),
            Figure(id="runs", label="Tokens read", value="1.24 billion", basis="Measured in December 2026", sources=[]),
        ]

    def test_the_groups_are_split_by_their_part_in_file_order(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert list(benchmark.groups) == ["planning", "wording", "delivery", "scale"]
        assert benchmark.ambiguity_groups == ["wording", "scale"]
        assert benchmark.matrix_groups() == ["planning", "delivery"]

    def test_the_profile_of_a_tool_is_returned(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert benchmark.profile("bmad") == benchmark.profiles[1]

    @pytest.mark.parametrize("contender", ["harness-scaffold", "unknown"])
    def test_a_tool_with_no_profile_has_none(self, tmp_path: Path, contender: str) -> None:
        assert self._read(tmp_path, self._a_document()).profile(contender) is None

    def test_every_source_is_listed_section_by_section_with_its_repeats(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._a_document())

        assert benchmark.every_source() == [
            self._the_source("contender"),
            self._the_source("cell"),
            self._the_source("other"),
            self._the_source("bmad"),
            self._the_source("context"),
            self._the_source("cell"),
            self._the_source("need"),
            self._the_source("figure", vendor=True),
        ]

    def test_a_file_without_the_new_keys_has_empty_sections(self, tmp_path: Path) -> None:
        benchmark = self._read(tmp_path, self._an_old_document())

        assert benchmark.ambiguity_groups == []
        assert benchmark.profiles == []
        assert benchmark.contexts == []
        assert benchmark.combinations == []
        assert benchmark.needs == []
        assert benchmark.evidence == []
        assert benchmark.matrix_groups() == ["planning", "delivery"]

    def test_as_many_needs_as_the_bound_are_accepted(self, tmp_path: Path) -> None:
        document = self._a_document()
        document["better-fit"] = [self._a_need(f"need-{index}") for index in range(BenchmarkSections.NEEDS_MAX)]

        assert len(self._read(tmp_path, document).needs) == BenchmarkSections.NEEDS_MAX

    def test_a_source_read_on_the_day_of_the_benchmark_is_accepted(self, tmp_path: Path) -> None:
        document = self._a_document()
        self._set(document, ("profiles", 0, "sources", 0, "read"), self.DATE)

        assert self._read(tmp_path, document).profiles[0].sources[0].read == self.DATE

    @pytest.mark.parametrize("section", SECTIONS)
    def test_a_section_that_is_no_list_is_refused(self, tmp_path: Path, section: str) -> None:
        document = self._a_document()
        document[section] = "soon"

        self._refuses(tmp_path, document, section)

    @pytest.mark.parametrize("section", SECTIONS)
    def test_an_item_that_is_no_mapping_is_refused(self, tmp_path: Path, section: str) -> None:
        document = self._a_document()
        self._set(document, (section, 0), "soon")

        self._refuses(tmp_path, document, f"{section}[0]")

    @pytest.mark.parametrize(
        ("keys", "path"),
        [
            (("profiles", 0, "colour"), "profiles[0]"),
            (("contexts", 0, "colour"), "contexts[0]"),
            (("combinations", 0, "colour"), "combinations[0]"),
            (("better-fit", 0, "colour"), "better-fit[0]"),
            (("evidence", 0, "colour"), "evidence[0]"),
            (("evidence", 0, "sources", 0, "colour"), "evidence[0].sources[0]"),
        ],
    )
    def test_an_unknown_key_of_a_section_is_refused(self, tmp_path: Path, keys: Keys, path: str) -> None:
        document = self._a_document()
        self._set(document, keys, "blue")

        assert "colour" in self._refuses(tmp_path, document, path)

    @pytest.mark.parametrize(
        ("keys", "path"),
        [
            (("profiles", 0, "contender"), "profiles[0]"),
            (("profiles", 0, "what"), "profiles[0]"),
            (("profiles", 0, "strengths"), "profiles[0]"),
            (("profiles", 0, "gaps"), "profiles[0]"),
            (("profiles", 0, "choose-when"), "profiles[0]"),
            (("profiles", 0, "sources"), "profiles[0]"),
            (("profiles", 0, "sources", 0, "url"), "profiles[0].sources[0]"),
            (("profiles", 0, "sources", 0, "read"), "profiles[0].sources[0]"),
            (("contexts", 0, "context"), "contexts[0]"),
            (("contexts", 0, "use"), "contexts[0]"),
            (("contexts", 0, "why"), "contexts[0]"),
            (("contexts", 0, "engine"), "contexts[0]"),
            (("contexts", 0, "sources", 0, "read"), "contexts[0].sources[0]"),
            (("combinations", 0, "title"), "combinations[0]"),
            (("combinations", 0, "tools"), "combinations[0]"),
            (("combinations", 0, "how"), "combinations[0]"),
            (("combinations", 0, "why"), "combinations[0]"),
            (("combinations", 0, "sources", 0, "read"), "combinations[0].sources[0]"),
            (("better-fit", 0, "id"), "better-fit[0]"),
            (("better-fit", 0, "need"), "better-fit[0]"),
            (("better-fit", 0, "tools"), "better-fit[0]"),
            (("better-fit", 0, "why"), "better-fit[0]"),
            (("better-fit", 0, "sources", 0, "read"), "better-fit[0].sources[0]"),
            (("evidence", 0, "id"), "evidence[0]"),
            (("evidence", 0, "label"), "evidence[0]"),
            (("evidence", 0, "value"), "evidence[0]"),
            (("evidence", 0, "basis"), "evidence[0]"),
            (("evidence", 0, "sources", 0, "read"), "evidence[0].sources[0]"),
        ],
    )
    def test_a_missing_key_of_a_section_is_refused(self, tmp_path: Path, keys: Keys, path: str) -> None:
        document = self._a_document()
        self._delete(document, keys)

        assert str(keys[-1]) in self._refuses(tmp_path, document, path)

    @pytest.mark.parametrize(
        ("keys", "value", "path"),
        [
            (("profiles", 0, "what"), "", "profiles[0].what"),
            (("profiles", 0, "choose-when"), "  ", "profiles[0].choose-when"),
            (("profiles", 0, "strengths"), [], "profiles[0].strengths"),
            (("profiles", 0, "strengths"), [""], "profiles[0].strengths"),
            (("profiles", 0, "gaps"), [], "profiles[0].gaps"),
            (("profiles", 0, "sources"), [], "profiles[0].sources"),
            (("contexts", 0, "context"), "", "contexts[0].context"),
            (("contexts", 0, "use"), [], "contexts[0].use"),
            (("contexts", 0, "why"), "", "contexts[0].why"),
            (("contexts", 0, "engine"), "", "contexts[0].engine"),
            (("combinations", 0, "title"), "", "combinations[0].title"),
            (("combinations", 0, "tools"), [], "combinations[0].tools"),
            (("combinations", 0, "how"), "", "combinations[0].how"),
            (("combinations", 0, "why"), "", "combinations[0].why"),
            (("better-fit", 0, "need"), "", "better-fit[0].need"),
            (("better-fit", 0, "tools"), [], "better-fit[0].tools"),
            (("better-fit", 0, "why"), "", "better-fit[0].why"),
            (("better-fit", 0, "weak-point"), "yes", "better-fit[0].weak-point"),
            (("better-fit", 0, "criteria"), "plans", "better-fit[0].criteria"),
            (("evidence", 0, "label"), "", "evidence[0].label"),
            (("evidence", 0, "value"), 12, "evidence[0].value"),
            (("evidence", 0, "basis"), "", "evidence[0].basis"),
        ],
    )
    def test_an_empty_or_wrong_value_of_a_section_is_refused(
        self, tmp_path: Path, keys: Keys, value: Node, path: str
    ) -> None:
        document = self._a_document()
        self._set(document, keys, value)

        self._refuses(tmp_path, document, path)

    @pytest.mark.parametrize(
        ("keys", "value", "path"),
        [
            (("profiles", 0, "contender"), "unknown", "profiles[0].contender"),
            (("contexts", 0, "use", 0), "unknown", "contexts[0].use"),
            (("combinations", 0, "tools", 0), "unknown", "combinations[0].tools"),
            (("better-fit", 0, "tools", 0), "unknown", "better-fit[0].tools"),
            (("better-fit", 0, "criteria", 0), "unknown", "better-fit[0].criteria[0]"),
        ],
    )
    def test_an_unknown_contender_or_criterion_is_refused(
        self, tmp_path: Path, keys: Keys, value: str, path: str
    ) -> None:
        document = self._a_document()
        self._set(document, keys, value)

        self._refuses(tmp_path, document, path)

    def test_a_profile_of_the_engine_is_refused(self, tmp_path: Path) -> None:
        document = self._a_document()
        document["profiles"] = [self._a_profile("other"), self._a_profile("bmad"), self._a_profile(self.ENGINE)]

        self._refuses(tmp_path, document, "profiles[2].contender")

    def test_two_profiles_of_one_contender_are_refused(self, tmp_path: Path) -> None:
        document = self._a_document()
        document["profiles"] = [self._a_profile("other"), self._a_profile("bmad"), self._a_profile("bmad")]

        self._refuses(tmp_path, document, "profiles[2].contender")

    def test_a_tool_with_no_profile_among_the_profiles_is_refused(self, tmp_path: Path) -> None:
        document = self._a_document()
        document["profiles"] = [self._a_profile("bmad")]

        assert "other" in self._refuses(tmp_path, document, "profiles")

    def test_a_need_that_names_the_engine_is_refused(self, tmp_path: Path) -> None:
        document = self._a_document()
        self._set(document, ("better-fit", 1, "tools"), ["bmad", self.ENGINE])

        self._refuses(tmp_path, document, "better-fit[1].tools")

    @pytest.mark.parametrize(
        ("section", "first", "path"),
        [("better-fit", "hosted", "better-fit[1].id"), ("evidence", "tokens-read", "evidence[1].id")],
    )
    def test_a_duplicate_need_or_figure_is_refused(self, tmp_path: Path, section: str, first: str, path: str) -> None:
        document = self._a_document()
        self._set(document, (section, 1, "id"), first)

        self._refuses(tmp_path, document, path)

    def test_more_needs_than_the_bound_are_refused(self, tmp_path: Path) -> None:
        document = self._a_document()
        document["better-fit"] = [self._a_need(f"need-{index}") for index in range(BenchmarkSections.NEEDS_MAX + 1)]

        self._refuses(tmp_path, document, "better-fit")

    @pytest.mark.parametrize("part", ["appendix", "", 1])
    def test_a_part_that_is_unknown_is_refused(self, tmp_path: Path, part: Node) -> None:
        document = self._a_document()
        self._set(document, ("groups", 3, "part"), part)

        self._refuses(tmp_path, document, "groups[3].part")

    @pytest.mark.parametrize("section", SECTIONS)
    def test_a_source_read_after_the_day_of_the_benchmark_is_refused(self, tmp_path: Path, section: str) -> None:
        document = self._a_document()
        self._set(document, (section, 0, "sources", 0, "read"), self.DATE + datetime.timedelta(days=1))

        self._refuses(tmp_path, document, f"{section}[0].sources[0].read")

    @pytest.mark.parametrize("section", SECTIONS)
    def test_a_url_of_a_section_that_is_not_http_or_https_is_refused(self, tmp_path: Path, section: str) -> None:
        document = self._a_document()
        self._set(document, (section, 0, "sources", 0, "url"), "ftp://example.org")

        self._refuses(tmp_path, document, f"{section}[0].sources[0].url")

    @pytest.mark.parametrize(("row", "part"), [({}, "matrix"), ({"part": "ambiguity"}, "ambiguity")])
    def test_the_part_of_a_group_row_is_matrix_when_absent(self, row: Dict[str, JsonValue], part: str) -> None:
        assert BenchmarkSections(YamlFields()).part(row, "groups[0]") == part

    def test_the_part_of_a_group_row_that_is_unknown_is_refused(self) -> None:
        with pytest.raises(ValueError, match=re.escape("groups[0].part")):
            BenchmarkSections().part({"part": "appendix"}, "groups[0]")

    def test_every_section_that_is_absent_is_read_as_empty(self) -> None:
        sections = BenchmarkSections()
        contenders = self._contenders()

        assert sections.profiles(None, contenders, self.ENGINE, self.DATE) == []
        assert sections.contexts(None, contenders, self.DATE) == []
        assert sections.combinations(None, contenders, self.DATE) == []
        assert sections.needs(None, contenders, self._criteria(), self.ENGINE, self.DATE) == []
        assert sections.figures(None, self.DATE) == []

    def test_the_profiles_of_a_raw_value_are_returned(self) -> None:
        rows = self._raw([self._a_profile("bmad"), self._a_profile("other")])

        profiles = BenchmarkSections().profiles(rows, self._contenders(), self.ENGINE, self.DATE)

        assert [profile.contender for profile in profiles] == ["bmad", "other"]

    def test_the_contexts_of_a_raw_value_are_returned(self) -> None:
        rows: JsonValue = [{"context": " A team ", "use": ["bmad"], "why": "Gates.", "engine": "Its home."}]

        assert BenchmarkSections().contexts(rows, self._contenders(), self.DATE) == [
            Context("A team", ["bmad"], "Gates.", "Its home.", [])
        ]

    def test_the_combinations_of_a_raw_value_are_returned(self) -> None:
        rows: JsonValue = [{"title": "Both", "tools": ["bmad", "other"], "how": "In turn.", "why": "They fit."}]

        assert BenchmarkSections().combinations(rows, self._contenders(), self.DATE) == [
            Combination("Both", ["bmad", "other"], "In turn.", "They fit.", [])
        ]

    def test_the_needs_of_a_raw_value_are_returned(self) -> None:
        rows = self._raw([self._a_need("hosted")])

        needs = BenchmarkSections().needs(rows, self._contenders(), self._criteria(), self.ENGINE, self.DATE)

        assert needs == [Need("hosted", "A hosted service", ["bmad"], "It is hosted", [], False, [])]

    def test_the_figures_of_a_raw_value_are_returned(self) -> None:
        rows = self._raw([{**self._a_figure("runs"), "sources": [self._a_source("figure")]}])

        assert BenchmarkSections().figures(rows, self.DATE) == [
            Figure("runs", "Tokens read", "1.24 billion", "Measured in December 2026", [self._the_source("figure")])
        ]
