from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder
from tests.layout.documentation.benchmark.schema.field.field import YamlFields
from tests.layout.documentation.benchmark.schema.section.section import BenchmarkSections


class BenchmarkFile:
    """Reads and validates ``docs/benchmark/benchmark.yaml`` (REQ-T11-10; D38).

    Attributes:
        ENGINE (ClassVar[str]): The id of the engine among the contenders.
        FIGURES (ClassVar[Tuple[str, ...]]): The ids a key figure may take.
        KEY_FIGURES_MIN (ClassVar[int]): The fewest key figures.
        KEY_FIGURES_MAX (ClassVar[int]): The most key figures.
        path (Path): The file read.
        fields (YamlFields): The checks of the raw values.
        sections (BenchmarkSections): The reader of the optional sections.
    """

    ENGINE: ClassVar[str] = "harness-scaffold"
    FIGURES: ClassVar[Tuple[str, ...]] = (
        "contenders",
        "criteria",
        "groups",
        "sources",
        "engine-top",
        "engine-sole-top",
    )
    KEY_FIGURES_MIN: ClassVar[int] = 3
    KEY_FIGURES_MAX: ClassVar[int] = 5

    def __init__(self, path: Path) -> None:
        """Create the reader of one file.

        Args:
            path (Path): The file to read.
        """
        self.path = path
        self.fields = YamlFields()
        self.sections = BenchmarkSections(self.fields)

    ############################
    # Internal Helpers Methods #
    ############################

    def _groups(self, value: JsonValue) -> Tuple[Dict[str, str], List[str]]:
        """Read the groups.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Tuple[Dict[str, str], List[str]]: The title of each group by its id, and the ids of the groups of part
                ``ambiguity``, both in file order.

        Raises:
            ValueError: If there is no group, or one breaks the format.
        """
        rows = self.fields.items(value, "groups")
        if not rows:
            raise ValueError(f"Invalid groups: {rows!r}. Must hold at least one group.")
        groups: Dict[str, str] = {}
        ambiguity: List[str] = []
        for index, item in enumerate(rows):
            where = f"groups[{index}]"
            row = self.fields.mapping(item, where, ("id", "title"), ("part",))
            identifier = self.fields.unused(self.fields.text(row["id"], f"{where}.id"), list(groups), f"{where}.id")
            groups[identifier] = self.fields.text(row["title"], f"{where}.title")
            if self.sections.part(row, where) == "ambiguity":
                ambiguity.append(identifier)
        return groups, ambiguity

    def _criteria(self, value: JsonValue, groups: List[str]) -> List[Criterion]:
        """Read the criteria.

        Args:
            value (JsonValue): The raw value.
            groups (List[str]): The ids of the groups.

        Returns:
            List[Criterion]: The criteria, in file order.

        Raises:
            ValueError: If there is no criterion, or one breaks the format.
        """
        rows = self.fields.items(value, "criteria")
        if not rows:
            raise ValueError(f"Invalid criteria: {rows!r}. Must hold at least one criterion.")
        criteria: List[Criterion] = []
        for index, item in enumerate(rows):
            where = f"criteria[{index}]"
            row = self.fields.mapping(item, where, ("id", "title", "group"), ("head-to-head",))
            used = [criterion.id for criterion in criteria]
            criteria.append(
                Criterion(
                    id=self.fields.unused(self.fields.text(row["id"], f"{where}.id"), used, f"{where}.id"),
                    title=self.fields.text(row["title"], f"{where}.title"),
                    group=self.fields.known(row["group"], groups, f"{where}.group"),
                    head_to_head=self.fields.optional_text(row, "head-to-head", where),
                )
            )
        return criteria

    def _contenders(self, value: JsonValue) -> List[Contender]:
        """Read the contenders.

        Args:
            value (JsonValue): The raw value.

        Returns:
            List[Contender]: The contenders, in file order.

        Raises:
            ValueError: If one breaks the format, or the engine is not among them.
        """
        contenders: List[Contender] = []
        for index, item in enumerate(self.fields.items(value, "contenders")):
            where = f"contenders[{index}]"
            required = ("id", "name", "maker", "version", "summary")
            row = self.fields.mapping(item, where, required, ("scored", "sources"))
            used = [contender.id for contender in contenders]
            contenders.append(
                Contender(
                    id=self.fields.unused(self.fields.text(row["id"], f"{where}.id"), used, f"{where}.id"),
                    name=self.fields.text(row["name"], f"{where}.name"),
                    maker=self.fields.text(row["maker"], f"{where}.maker"),
                    version=self.fields.text(row["version"], f"{where}.version"),
                    summary=self.fields.text(row["summary"], f"{where}.summary"),
                    scored=self.fields.flag(row, "scored", where, True),
                    sources=self.fields.sources(row, where),
                )
            )
        if self.ENGINE not in [contender.id for contender in contenders]:
            raise ValueError(f"Invalid contenders: no id {self.ENGINE!r}. Must hold the engine.")
        return contenders

    def _cells(self, value: JsonValue, scored: List[str], criteria: List[str]) -> List[Cell]:
        """Read the cells.

        Args:
            value (JsonValue): The raw value.
            scored (List[str]): The ids of the scored contenders.
            criteria (List[str]): The ids of the criteria.

        Returns:
            List[Cell]: The cells, in file order.

        Raises:
            ValueError: If one breaks the format or repeats a contender and criterion.
        """
        cells: List[Cell] = []
        for index, item in enumerate(self.fields.items(value, "cells")):
            where = f"cells[{index}]"
            required = ("contender", "criterion", "score", "words")
            row = self.fields.mapping(item, where, required, ("sources", "evidence", "judgement", "value"))
            contender = self.fields.known(row["contender"], scored, f"{where}.contender")
            criterion = self.fields.known(row["criterion"], criteria, f"{where}.criterion")
            if any(cell.contender == contender and cell.criterion == criterion for cell in cells):
                raise ValueError(f"Invalid {where}: {contender!r} on {criterion!r}. Must be unique.")
            cells.append(
                Cell(
                    contender=contender,
                    criterion=criterion,
                    score=self.fields.known(row["score"], list(ScoreOrder.SCORES), f"{where}.score"),
                    words=self.fields.text(row["words"], f"{where}.words"),
                    sources=self.fields.sources(row, where),
                    evidence=self.fields.optional_text(row, "evidence", where),
                    judgement=self.fields.flag(row, "judgement", where, False),
                    value=self.fields.optional_text(row, "value", where),
                )
            )
        return cells

    def _key_figures(self, value: JsonValue) -> List[str]:
        """Read the key figures.

        Args:
            value (JsonValue): The raw value.

        Returns:
            List[str]: Their ids, in file order.

        Raises:
            ValueError: If there are too few or too many, or one is unknown.
        """
        items = self.fields.items(value, "key-figures")
        if not self.KEY_FIGURES_MIN <= len(items) <= self.KEY_FIGURES_MAX:
            raise ValueError(
                f"Invalid key-figures: {items!r}. "  # noqa: E501
                f"Must hold {self.KEY_FIGURES_MIN} to {self.KEY_FIGURES_MAX} figures."
            )
        return [
            self.fields.known(item, list(self.FIGURES), f"key-figures[{index}]") for index, item in enumerate(items)
        ]

    def _coming_next(self, value: JsonValue) -> List[Tuple[str, str]]:
        """Read what is coming next.

        Args:
            value (JsonValue): The raw value.

        Returns:
            List[Tuple[str, str]]: The title and the roadmap ticket of each entry.

        Raises:
            ValueError: If an entry breaks the format.
        """
        coming: List[Tuple[str, str]] = []
        for index, item in enumerate(self.fields.items(value, "coming-next")):
            where = f"coming-next[{index}]"
            row = self.fields.mapping(item, where, ("title", "ticket"))
            title = self.fields.text(row["title"], f"{where}.title")
            coming.append((title, self.fields.text(row["ticket"], f"{where}.ticket")))
        return coming

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> Benchmark:
        """Read the file.

        Returns:
            Benchmark: The benchmark it states.

        Raises:
            ValueError: If the file is no YAML or breaks the format.
        """
        try:
            content: JsonValue = yaml.safe_load(self.path.read_text(encoding="utf-8"))
        except yaml.YAMLError as error:
            raise ValueError(f"Invalid benchmark: {self.path.name!r} is no YAML. Must be a mapping.") from error
        required = ("date", "engine-version", "key-figures", "groups", "criteria", "contenders", "cells")
        optional = ("coming-next", "profiles", "contexts", "combinations", "better-fit", "evidence")
        document = self.fields.mapping(content, "", required, optional)
        groups, ambiguity = self._groups(document["groups"])
        criteria = self._criteria(document["criteria"], list(groups))
        contenders = self._contenders(document["contenders"])
        scored = [contender.id for contender in contenders if contender.scored]
        date = self.fields.date(document["date"], "date")
        return Benchmark(
            date=date,
            engine_version=self.fields.text(document["engine-version"], "engine-version"),
            engine=self.ENGINE,
            key_figures=self._key_figures(document["key-figures"]),
            groups=groups,
            criteria=criteria,
            contenders=contenders,
            cells=self._cells(document["cells"], scored, [criterion.id for criterion in criteria]),
            coming_next=self._coming_next(document.get("coming-next", [])),
            ambiguity_groups=ambiguity,
            profiles=self.sections.profiles(document.get("profiles"), contenders, self.ENGINE, date),
            contexts=self.sections.contexts(document.get("contexts"), contenders, date),
            combinations=self.sections.combinations(document.get("combinations"), contenders, date),
            needs=self.sections.needs(document.get("better-fit"), contenders, criteria, self.ENGINE, date),
            evidence=self.sections.figures(document.get("evidence"), date),
        )
