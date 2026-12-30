from __future__ import annotations

# Standard library imports
import datetime
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.data.section.combination import Combination
from tests.layout.documentation.benchmark.data.section.context import Context
from tests.layout.documentation.benchmark.data.section.figure import Figure
from tests.layout.documentation.benchmark.data.section.need import Need
from tests.layout.documentation.benchmark.data.section.profile import Profile
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.schema.field.field import YamlFields


class BenchmarkSections:
    """Reads the optional sections of ``docs/benchmark/benchmark.yaml`` (REQ-T11-10; D38).

    Attributes:
        NEEDS_MAX (ClassVar[int]): The most needs of ``better-fit``.
        PARTS (ClassVar[Tuple[str, ...]]): The parts a group may belong to, the default first.
        fields (YamlFields): The checks of the raw values.
    """

    NEEDS_MAX: ClassVar[int] = 15
    PARTS: ClassVar[Tuple[str, ...]] = ("matrix", "ambiguity")

    def __init__(self, fields: Optional[YamlFields] = None) -> None:
        """Create the reader of the sections.

        Args:
            fields (Optional[YamlFields]): The checks of the raw values, new ones when not given.
        """
        self.fields = fields if fields else YamlFields()

    ############################
    # Internal Helpers Methods #
    ############################

    def _rows(
        self, value: JsonValue, key: str, required: Tuple[str, ...], optional: Tuple[str, ...] = ()
    ) -> List[Tuple[str, Dict[str, JsonValue]]]:
        """Read the items of a section as mappings.

        Args:
            value (JsonValue): The raw value of the section, ``None`` when absent.
            key (str): The key of the section.
            required (Tuple[str, ...]): The keys each item must hold.
            optional (Tuple[str, ...]): The keys each item may hold.

        Returns:
            List[Tuple[str, Dict[str, JsonValue]]]: The key path and the mapping of each item.

        Raises:
            ValueError: If it is no list, or an item is no mapping with the keys of its format.
        """
        if value is None:
            return []
        rows: List[Tuple[str, Dict[str, JsonValue]]] = []
        for index, item in enumerate(self.fields.items(value, key)):
            where = f"{key}[{index}]"
            rows.append((where, self.fields.mapping(item, where, required, optional)))
        return rows

    def _sources(self, row: Dict[str, JsonValue], path: str, date: datetime.date) -> List[Source]:
        """Read the sources of an item, each with the day it was read.

        Args:
            row (Dict[str, JsonValue]): The mapping that holds them.
            path (str): The key path of the mapping.
            date (datetime.date): The day of the benchmark.

        Returns:
            List[Source]: The sources, empty when the key is absent.

        Raises:
            ValueError: If a source breaks the format, has no read date or was read after the day of the benchmark.
        """
        sources = self.fields.sources(row, path)
        for index, source in enumerate(sources):
            if source.read is None or source.read > date:
                raise ValueError(
                    f"Invalid {path}.sources[{index}].read: {source.read}. "  # noqa: E501
                    f"Must be a date no later than {date}."
                )
        return sources

    def _ids(self, value: JsonValue, known: List[str], path: str) -> List[str]:
        """Read a list of known ids that is not empty.

        Args:
            value (JsonValue): The raw value.
            known (List[str]): The ids it may name.
            path (str): The key path of the value.

        Returns:
            List[str]: The ids, in file order.

        Raises:
            ValueError: If it is no list, it is empty, or it names an unknown id.
        """
        identifiers = enumerate(self.fields.texts(value, path))
        return [self.fields.known(identifier, known, f"{path}[{index}]") for index, identifier in identifiers]

    ############################
    # Publicly Exposed Methods #
    ############################

    def part(self, row: Dict[str, JsonValue], path: str) -> str:
        """Read the part of a group.

        Args:
            row (Dict[str, JsonValue]): The mapping of the group.
            path (str): The key path of the group.

        Returns:
            str: The part, ``matrix`` when absent.

        Raises:
            ValueError: If the part is not one of ``PARTS``.
        """
        return self.fields.known(row.get("part", self.PARTS[0]), list(self.PARTS), f"{path}.part")

    def profiles(
        self, value: JsonValue, contenders: List[Contender], engine: str, date: datetime.date
    ) -> List[Profile]:
        """Read the profiles.

        Args:
            value (JsonValue): The raw value of ``profiles``, ``None`` when absent.
            contenders (List[Contender]): The contenders.
            engine (str): The id of the engine.
            date (datetime.date): The day of the benchmark.

        Returns:
            List[Profile]: The profiles, in file order.

        Raises:
            ValueError: If one breaks the format, or a contender but the engine has none.
        """
        ids = [contender.id for contender in contenders]
        required = ("contender", "what", "strengths", "gaps", "choose-when", "sources")
        profiles: List[Profile] = []
        for where, row in self._rows(value, "profiles", required):
            contender = self.fields.known(row["contender"], ids, f"{where}.contender")
            if contender == engine:
                raise ValueError(
                    f"Invalid {where}.contender: {contender!r}. "  # noqa: E501
                    "Must not be the engine."
                )
            used = [profile.contender for profile in profiles]
            sources = self._sources(row, where, date)
            if not sources:
                raise ValueError(
                    f"Invalid {where}.sources: {sources!r}. "  # noqa: E501
                    "Must hold at least one source."
                )
            profiles.append(
                Profile(
                    contender=self.fields.unused(contender, used, f"{where}.contender"),
                    what=self.fields.text(row["what"], f"{where}.what"),
                    strengths=self.fields.texts(row["strengths"], f"{where}.strengths"),
                    gaps=self.fields.texts(row["gaps"], f"{where}.gaps"),
                    choose_when=self.fields.text(row["choose-when"], f"{where}.choose-when"),
                    sources=sources,
                )
            )
        profiled = [profile.contender for profile in profiles]
        missing = [identifier for identifier in ids if identifier != engine and identifier not in profiled]
        if value is not None and missing:
            raise ValueError(
                f"Invalid profiles: no profile of {missing[0]!r}. "  # noqa: E501
                "Must hold one for each contender but the engine."
            )
        return profiles

    def contexts(self, value: JsonValue, contenders: List[Contender], date: datetime.date) -> List[Context]:
        """Read the contexts.

        Args:
            value (JsonValue): The raw value of ``contexts``, ``None`` when absent.
            contenders (List[Contender]): The contenders.
            date (datetime.date): The day of the benchmark.

        Returns:
            List[Context]: The contexts, in file order.

        Raises:
            ValueError: If one breaks the format.
        """
        ids = [contender.id for contender in contenders]
        rows = self._rows(value, "contexts", ("context", "use", "why", "engine"), ("sources",))
        return [
            Context(
                context=self.fields.text(row["context"], f"{where}.context"),
                use=self._ids(row["use"], ids, f"{where}.use"),
                why=self.fields.text(row["why"], f"{where}.why"),
                engine=self.fields.text(row["engine"], f"{where}.engine"),
                sources=self._sources(row, where, date),
            )
            for where, row in rows
        ]

    def combinations(self, value: JsonValue, contenders: List[Contender], date: datetime.date) -> List[Combination]:
        """Read the combinations.

        Args:
            value (JsonValue): The raw value of ``combinations``, ``None`` when absent.
            contenders (List[Contender]): The contenders.
            date (datetime.date): The day of the benchmark.

        Returns:
            List[Combination]: The combinations, in file order.

        Raises:
            ValueError: If one breaks the format.
        """
        ids = [contender.id for contender in contenders]
        rows = self._rows(value, "combinations", ("title", "tools", "how", "why"), ("sources",))
        return [
            Combination(
                title=self.fields.text(row["title"], f"{where}.title"),
                tools=self._ids(row["tools"], ids, f"{where}.tools"),
                how=self.fields.text(row["how"], f"{where}.how"),
                why=self.fields.text(row["why"], f"{where}.why"),
                sources=self._sources(row, where, date),
            )
            for where, row in rows
        ]

    def needs(
        self,
        value: JsonValue,
        contenders: List[Contender],
        criteria: List[Criterion],
        engine: str,
        date: datetime.date,
    ) -> List[Need]:
        """Read the needs of ``better-fit``.

        Args:
            value (JsonValue): The raw value of ``better-fit``, ``None`` when absent.
            contenders (List[Contender]): The contenders.
            criteria (List[Criterion]): The criteria.
            engine (str): The id of the engine.
            date (datetime.date): The day of the benchmark.

        Returns:
            List[Need]: The needs, in file order.

        Raises:
            ValueError: If there are too many, one breaks the format or one names the engine.
        """
        ids = [contender.id for contender in contenders]
        known = [criterion.id for criterion in criteria]
        optional = ("criteria", "weak-point", "sources")
        rows = self._rows(value, "better-fit", ("id", "need", "tools", "why"), optional)
        if len(rows) > self.NEEDS_MAX:
            raise ValueError(
                f"Invalid better-fit: {len(rows)} needs. "  # noqa: E501
                f"Must hold at most {self.NEEDS_MAX}."
            )
        needs: List[Need] = []
        for where, row in rows:
            tools = self._ids(row["tools"], ids, f"{where}.tools")
            if engine in tools:
                raise ValueError(
                    f"Invalid {where}.tools: {engine!r}. "  # noqa: E501
                    "Must not name the engine."
                )
            named = enumerate(self.fields.items(row.get("criteria", []), f"{where}.criteria"))
            used = [need.id for need in needs]
            needs.append(
                Need(
                    id=self.fields.unused(self.fields.text(row["id"], f"{where}.id"), used, f"{where}.id"),
                    need=self.fields.text(row["need"], f"{where}.need"),
                    tools=tools,
                    why=self.fields.text(row["why"], f"{where}.why"),
                    criteria=[self.fields.known(item, known, f"{where}.criteria[{index}]") for index, item in named],
                    weak_point=self.fields.flag(row, "weak-point", where, False),
                    sources=self._sources(row, where, date),
                )
            )
        return needs

    def figures(self, value: JsonValue, date: datetime.date) -> List[Figure]:
        """Read the figures of ``evidence``.

        Args:
            value (JsonValue): The raw value of ``evidence``, ``None`` when absent.
            date (datetime.date): The day of the benchmark.

        Returns:
            List[Figure]: The figures, in file order.

        Raises:
            ValueError: If one breaks the format or repeats an id.
        """
        figures: List[Figure] = []
        for where, row in self._rows(value, "evidence", ("id", "label", "value", "basis"), ("sources",)):
            used = [figure.id for figure in figures]
            figures.append(
                Figure(
                    id=self.fields.unused(self.fields.text(row["id"], f"{where}.id"), used, f"{where}.id"),
                    label=self.fields.text(row["label"], f"{where}.label"),
                    value=self.fields.text(row["value"], f"{where}.value"),
                    basis=self.fields.text(row["basis"], f"{where}.basis"),
                    sources=self._sources(row, where, date),
                )
            )
        return figures
