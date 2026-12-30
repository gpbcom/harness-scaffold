**Plan:** 🟢 Approved

# 🎫 Plan of T1.03: The total of a month

**Workflow:** `quick` version 1

<!-- plan:view -->

## 🌊 Waves

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | K01 Tests of the total of a month | test-writer | none | K02 |
| 2 | K02 The total of a month | implementer | K01 | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · test-writer<br/>Tests of the total of a month"]
  end
  subgraph W2["Wave 2"]
    direction TB
    K02["K02 · implementer<br/>The total of a month"]
  end
  K01 --> K02
```

## 🔧 Tasks

### 🔧 K01: Tests of the total of a month

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| test-writer | 1 | none | K02 |

**Files:**

- `test/test_monthly.py`

**Done when:** `uv run pytest test/test_monthly.py` collects the tests and fails only because the code is missing.

**Brief:**

Write the tests of `Ledger.monthly_total`: only the amounts of the month are summed, the same month of another year is left out, and a month with no amount comes to 0. The specification is [Monthly total](docs/specs/monthly-total.md).

**Interface:**

Module `src/ledger/ledger.py`: `Ledger.monthly_total(year: int, month: int) -> int`.

### 🔧 K02: The total of a month

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| implementer | 2 | K01 | none |

**Files:**

- `src/ledger/ledger.py`

**Done when:** `uv run pytest test/test_monthly.py` passes.

**Brief:**

Add `monthly_total` to `Ledger` so that the tests pass, and leave `add` and `total` as they are. The specification is [Monthly total](docs/specs/monthly-total.md).

**Interface:**

Module `src/ledger/ledger.py`: `Ledger.monthly_total(year: int, month: int) -> int`.

<!-- /plan:view -->

<!-- plan:fingerprint bad3e4a4f8d895b2dbd6c5261f7febb280ecede8c107b25d8f5a9137cbf47b88 -->

<details>
<summary>Task graph, as json</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the total of a month",
    "agent": "test-writer",
    "depends-on": [],
    "files": [
      "test/test_monthly.py"
    ],
    "brief": "Write the tests of `Ledger.monthly_total`: only the amounts of the month are summed, the same month of another year is left out, and a month with no amount comes to 0. The specification is [Monthly total](docs/specs/monthly-total.md).",
    "done-when": "`uv run pytest test/test_monthly.py` collects the tests and fails only because the code is missing.",
    "covers": [],
    "interface": "Module `src/ledger/ledger.py`: `Ledger.monthly_total(year: int, month: int) -> int`."
  },
  {
    "id": "K02",
    "title": "The total of a month",
    "agent": "implementer",
    "depends-on": [
      "K01"
    ],
    "files": [
      "src/ledger/ledger.py"
    ],
    "brief": "Add `monthly_total` to `Ledger` so that the tests pass, and leave `add` and `total` as they are. The specification is [Monthly total](docs/specs/monthly-total.md).",
    "done-when": "`uv run pytest test/test_monthly.py` passes.",
    "covers": [],
    "interface": "Module `src/ledger/ledger.py`: `Ledger.monthly_total(year: int, month: int) -> int`."
  }
]
```

</details>
