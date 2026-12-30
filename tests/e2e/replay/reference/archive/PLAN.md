**Plan:** 🟢 Approved

# 🎫 Plan of T1.02: Archive a title

**Workflow:** `quick` version 1

<!-- plan:view -->

## 🌊 Waves

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | K01 Tests of archive a title | test-writer | none | K02 |
| 2 | K02 Archive a title | implementer | K01 | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · test-writer<br/>Tests of archive a title"]
  end
  subgraph W2["Wave 2"]
    direction TB
    K02["K02 · implementer<br/>Archive a title"]
  end
  K01 --> K02
```

## 🔧 Tasks

### 🔧 K01: Tests of archive a title

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| test-writer | 1 | none | K02 |

**Files:**

- `tests/test_archive.py`

**Done when:** `PYTHONPATH=src python3 -m pytest tests/test_archive.py` collects the tests and fails only because the code is missing.

**Brief:**

Write the tests of `ReadingList.archive`: an archived title is not unread, a read title can be archived, the other titles stay, and archiving frees a place on a full list. The specification is [Archiving a title](docs/specs/archive.md).

**Interface:**

Module `src/reading/reading.py`: `ReadingList.archive(title: str) -> None`.

### 🔧 K02: Archive a title

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| implementer | 2 | K01 | none |

**Files:**

- `src/reading/reading.py`

**Done when:** `PYTHONPATH=src python3 -m pytest tests/test_archive.py` passes.

**Brief:**

Add `archive` to `ReadingList` so that the tests pass, and leave what it does today as it is. The specification is [Archiving a title](docs/specs/archive.md).

**Interface:**

Module `src/reading/reading.py`: `ReadingList.archive(title: str) -> None`.

<!-- /plan:view -->

<!-- plan:fingerprint 7158646016619f92b89b5862f24b3ca055c01e0eb1dbcc1ace75c5f5f630c420 -->

<details>
<summary>Task graph, as json</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of archive a title",
    "agent": "test-writer",
    "depends-on": [],
    "files": [
      "tests/test_archive.py"
    ],
    "brief": "Write the tests of `ReadingList.archive`: an archived title is not unread, a read title can be archived, the other titles stay, and archiving frees a place on a full list. The specification is [Archiving a title](docs/specs/archive.md).",
    "done-when": "`PYTHONPATH=src python3 -m pytest tests/test_archive.py` collects the tests and fails only because the code is missing.",
    "covers": [],
    "interface": "Module `src/reading/reading.py`: `ReadingList.archive(title: str) -> None`."
  },
  {
    "id": "K02",
    "title": "Archive a title",
    "agent": "implementer",
    "depends-on": [
      "K01"
    ],
    "files": [
      "src/reading/reading.py"
    ],
    "brief": "Add `archive` to `ReadingList` so that the tests pass, and leave what it does today as it is. The specification is [Archiving a title](docs/specs/archive.md).",
    "done-when": "`PYTHONPATH=src python3 -m pytest tests/test_archive.py` passes.",
    "covers": [],
    "interface": "Module `src/reading/reading.py`: `ReadingList.archive(title: str) -> None`."
  }
]
```

</details>
