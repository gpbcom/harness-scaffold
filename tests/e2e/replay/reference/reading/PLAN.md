**Plan:** 🟢 Approved

# 🎫 Plan of T1.01: The reading list

**Workflow:** `quick` version 1

<!-- plan:view -->

## 🌊 Waves

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | K01 Tests of the reading list | test-writer | none | K02 |
| 2 | K02 The reading list | implementer | K01 | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · test-writer<br/>Tests of the reading list"]
  end
  subgraph W2["Wave 2"]
    direction TB
    K02["K02 · implementer<br/>The reading list"]
  end
  K01 --> K02
```

## 🔧 Tasks

### 🔧 K01: Tests of the reading list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| test-writer | 1 | none | K02 |

**Files:**

- `tests/test_reading.py`

**Done when:** `PYTHONPATH=src python3 -m pytest tests/test_reading.py` collects the tests and fails only because the code is missing.

**Brief:**

Write the tests of `ReadingList`: a new list has nothing to read, an added title is unread, a title marked as read is no longer unread, and the list holds at most 50 titles. The specification is [Reading list](docs/specs/reading-list.md).

**Interface:**

Module `src/reading/reading.py`, imported as `from reading.reading import ReadingList`: `add(title: str) -> None`, `mark_read(title: str) -> None`, `unread() -> List[str]`.

### 🔧 K02: The reading list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| implementer | 2 | K01 | none |

**Files:**

- `src/reading/reading.py`

**Done when:** `PYTHONPATH=src python3 -m pytest tests/test_reading.py` passes.

**Brief:**

Write `ReadingList` so that the tests pass. The specification is [Reading list](docs/specs/reading-list.md).

**Interface:**

Module `src/reading/reading.py`, imported as `from reading.reading import ReadingList`: `add(title: str) -> None`, `mark_read(title: str) -> None`, `unread() -> List[str]`.

<!-- /plan:view -->

<!-- plan:fingerprint 0b8a2fb1f3c6c433dd724dc4b76fa6dcf43e9b40d387d90074764efe3b2744ec -->

<details>
<summary>Task graph, as json</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the reading list",
    "agent": "test-writer",
    "depends-on": [],
    "files": [
      "tests/test_reading.py"
    ],
    "brief": "Write the tests of `ReadingList`: a new list has nothing to read, an added title is unread, a title marked as read is no longer unread, and the list holds at most 50 titles. The specification is [Reading list](docs/specs/reading-list.md).",
    "done-when": "`PYTHONPATH=src python3 -m pytest tests/test_reading.py` collects the tests and fails only because the code is missing.",
    "covers": [],
    "interface": "Module `src/reading/reading.py`, imported as `from reading.reading import ReadingList`: `add(title: str) -> None`, `mark_read(title: str) -> None`, `unread() -> List[str]`."
  },
  {
    "id": "K02",
    "title": "The reading list",
    "agent": "implementer",
    "depends-on": [
      "K01"
    ],
    "files": [
      "src/reading/reading.py"
    ],
    "brief": "Write `ReadingList` so that the tests pass. The specification is [Reading list](docs/specs/reading-list.md).",
    "done-when": "`PYTHONPATH=src python3 -m pytest tests/test_reading.py` passes.",
    "covers": [],
    "interface": "Module `src/reading/reading.py`, imported as `from reading.reading import ReadingList`: `add(title: str) -> None`, `mark_read(title: str) -> None`, `unread() -> List[str]`."
  }
]
```

</details>
