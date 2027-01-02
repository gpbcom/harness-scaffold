# 🎫 T0.10: First frozen binary built by cx_Freeze on the three operating systems

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Freezes `hscaffold` into a folder that holds a program needing no Python, built by cx_Freeze.
- Adds a second frozen program that prints what the registry finds, so CI can compare it with the Python registry.
- Adds a CI job that freezes on Linux, macOS and Windows, runs the build with no Python on its path and uploads it.
- Keeps cx_Freeze out of the default install, in its own dependency group.

## 🏗️ How it works

1. **The freeze group:** cx_Freeze lives in its own group, so the usual `uv sync` never installs it, in [`pyproject.toml:35`](../../../pyproject.toml#L35).
2. **The CI job starts:** one `freeze` job runs on a matrix of the three runners, none stopping the others, in [`.github/workflows/ci.yml:68-75`](../../../.github/workflows/ci.yml#L68-L75).
3. **Install:** it syncs the locked freeze group without an editable install, so a real dist-info exists, in [`.github/workflows/ci.yml:82-83`](../../../.github/workflows/ci.yml#L82-L83).
4. **Freeze:** it runs the set-up script, whose `freeze` method calls cx_Freeze's `setup` with the `build_exe` options, in [`packaging/freeze/freeze_setup.py:88-101`](../../../packaging/freeze/freeze_setup.py#L88-L101).
5. **Options:** the whole `hscaffold` package is included, quietly, in the build folder, in [`packaging/freeze/freeze_setup.py:59-70`](../../../packaging/freeze/freeze_setup.py#L59-L70).
6. **Metadata:** the dist-info of `harness-scaffold` is copied to `lib/`, so `importlib.metadata` and entry points work when frozen, in [`packaging/freeze/freeze_setup.py:46-57`](../../../packaging/freeze/freeze_setup.py#L46-L57).
7. **Two programs:** `hscaffold` and `hscaffold-registry-listing` are built from two entry scripts, in [`packaging/freeze/freeze_setup.py:72-82`](../../../packaging/freeze/freeze_setup.py#L72-L82).
8. **The `hscaffold` entry:** it only calls the engine's command line, in [`packaging/freeze/hscaffold_entry.py:7`](../../../packaging/freeze/hscaffold_entry.py#L7).
9. **The listing entry:** it sets up logging on stderr, then writes one sorted JSON line to stdout, in [`packaging/freeze/registry_listing_entry.py:66-76`](../../../packaging/freeze/registry_listing_entry.py#L66-L76). The names of every kind come from the registry in [`packaging/freeze/registry_listing_entry.py:43-56`](../../../packaging/freeze/registry_listing_entry.py#L43-L56), rendered at [`packaging/freeze/registry_listing_entry.py:58-64`](../../../packaging/freeze/registry_listing_entry.py#L58-L64).
10. **Binary tests:** the `Binary` step sets `HSCAFFOLD_FROZEN_BUILD`, so the tests run the build, in [`.github/workflows/ci.yml:87-90`](../../../.github/workflows/ci.yml#L87-L90). The build is copied to a temporary folder, or the test is skipped when the variable is unset, in [`tests/packaging/freeze/test_frozen_binary.py:22-31`](../../../tests/packaging/freeze/test_frozen_binary.py#L22-L31).
11. **No Python:** the child process gets a `PATH` holding only the build, checked in [`tests/packaging/freeze/test_frozen_binary.py:39-47`](../../../tests/packaging/freeze/test_frozen_binary.py#L39-L47) and [`tests/packaging/freeze/test_frozen_binary.py:69-72`](../../../tests/packaging/freeze/test_frozen_binary.py#L69-L72).
12. **Criteria 1 and 3:** `--version` prints the name and version, and twice gives the same result and writes no file, in [`tests/packaging/freeze/test_frozen_binary.py:74-85`](../../../tests/packaging/freeze/test_frozen_binary.py#L74-L85).
13. **Criterion 4:** the frozen listing equals the Python registry's, and the [`pyproject.toml`](../../../pyproject.toml) entry points for each kind, in [`tests/packaging/freeze/test_frozen_binary.py:92-105`](../../../tests/packaging/freeze/test_frozen_binary.py#L92-L105).
14. **Upload (criterion 2):** the build folder is uploaded under a platform name, even after a failed binary test, but only when freezing succeeded, in [`.github/workflows/ci.yml:91-97`](../../../.github/workflows/ci.yml#L91-L97).

```mermaid
flowchart LR
    A[ci.yml freeze job x3 runners] --> B[uv sync freeze group]
    B --> C[freeze_setup.py]
    C --> D[build/freeze: hscaffold, hscaffold-registry-listing, dist-info]
    D --> E[test_frozen_binary.py]
    D --> F[upload artefact]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/.graphify/GRAPH_REPORT.md`](../../../.github/workflows/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +89 | −0 |
| [`.github/workflows/.graphify/graph.svg`](../../../.github/workflows/.graphify/graph.svg) | Added | 🔄 generated | +2181 | −0 |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [1-3](../../../.github/workflows/README.md#L1), [5-10](../../../.github/workflows/README.md#L5), [12-16](../../../.github/workflows/README.md#L12), [18-138](../../../.github/workflows/README.md#L18) | +135 | −6 |
| [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml) | Modified | [67-97](../../../.github/workflows/ci.yml#L67) | +31 | −0 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [1-3](../../../packaging/README.md#L1), [5-10](../../../packaging/README.md#L5), [12-161](../../../packaging/README.md#L12) | +159 | −3 |
| [`packaging/freeze/freeze_setup.py`](../../../packaging/freeze/freeze_setup.py) | Added | [1-106](../../../packaging/freeze/freeze_setup.py#L1) | +106 | −0 |
| [`packaging/freeze/hscaffold_entry.py`](../../../packaging/freeze/hscaffold_entry.py) | Added | [1-7](../../../packaging/freeze/hscaffold_entry.py#L1) | +7 | −0 |
| [`packaging/freeze/registry_listing_entry.py`](../../../packaging/freeze/registry_listing_entry.py) | Added | [1-80](../../../packaging/freeze/registry_listing_entry.py#L1) | +80 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [35](../../../pyproject.toml#L35) | +1 | −0 |
| [`tests/packaging/freeze/test_freeze_group.py`](../../../tests/packaging/freeze/test_freeze_group.py) | Added | [1-57](../../../tests/packaging/freeze/test_freeze_group.py#L1) | +57 | −0 |
| [`tests/packaging/freeze/test_freeze_job.py`](../../../tests/packaging/freeze/test_freeze_job.py) | Added | [1-104](../../../tests/packaging/freeze/test_freeze_job.py#L1) | +104 | −0 |
| [`tests/packaging/freeze/test_frozen_binary.py`](../../../tests/packaging/freeze/test_frozen_binary.py) | Added | [1-109](../../../tests/packaging/freeze/test_frozen_binary.py#L1) | +109 | −0 |
| [`tests/packaging/freeze/test_registry_listing_entry.py`](../../../tests/packaging/freeze/test_registry_listing_entry.py) | Added | [1-92](../../../tests/packaging/freeze/test_registry_listing_entry.py#L1) | +92 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +241 | −2 |
| **14 files** | | | **+3392** | **−11** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), line [`35`](../../../pyproject.toml#L35), and [`uv.lock`](../../../uv.lock): the `freeze` dependency group and the relock that adds cx_Freeze.
- [`packaging/freeze/freeze_setup.py`](../../../packaging/freeze/freeze_setup.py), lines [`14-106`](../../../packaging/freeze/freeze_setup.py#L14-L106): the `FreezeSetup` class that builds the options and runs cx_Freeze.
- [`packaging/freeze/hscaffold_entry.py`](../../../packaging/freeze/hscaffold_entry.py): the entry script of the `hscaffold` program.
- [`packaging/freeze/registry_listing_entry.py`](../../../packaging/freeze/registry_listing_entry.py), lines [`15-80`](../../../packaging/freeze/registry_listing_entry.py#L15-L80): the entry script of the registry listing program.
- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml), lines [`68-97`](../../../.github/workflows/ci.yml#L68-L97): the `freeze` job, added to the existing workflow so that `automerge.yml` waits for it.
- [`tests/packaging/freeze/test_registry_listing_entry.py`](../../../tests/packaging/freeze/test_registry_listing_entry.py): the listing script run unfrozen, loaded by path, against throw-away packages (sorting, duplicates, missing targets, text format).
- [`tests/packaging/freeze/test_frozen_binary.py`](../../../tests/packaging/freeze/test_frozen_binary.py): the tests that judge the build, skipped unless `HSCAFFOLD_FROZEN_BUILD` is set.
- [`tests/packaging/freeze/test_freeze_job.py`](../../../tests/packaging/freeze/test_freeze_job.py): pins the job's runners, steps, order and upload settings.
- [`tests/packaging/freeze/test_freeze_group.py`](../../../tests/packaging/freeze/test_freeze_group.py): the group exists, holds cx_Freeze, is not a default group and is in the lock.
- [`packaging/README.md`](../../../packaging/README.md) and [`.github/workflows/README.md`](../../../.github/workflows/README.md): rewritten for Harness-Scaffold, with Apache-2.0 badges and footers (lines [`9`](../../../packaging/README.md#L9) and [`161`](../../../packaging/README.md#L161), [`9`](../../../.github/workflows/README.md#L9) and [`138`](../../../.github/workflows/README.md#L138)) and a drawn code graph ([`.github/workflows/README.md:96-100`](../../../.github/workflows/README.md#L96-L100)).
- [`.github/workflows/.graphify/GRAPH_REPORT.md`](../../../.github/workflows/.graphify/GRAPH_REPORT.md) and [`.github/workflows/.graphify/graph.svg`](../../../.github/workflows/.graphify/graph.svg): the drawn graph of the workflows folder.

## 🧪 How to test it

```bash
uv run pytest tests/packaging/freeze
uv sync --locked --group freeze --no-editable && uv run --no-sync python packaging/freeze/freeze_setup.py
HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze
```

The first command runs the unfrozen tests, and the binary tests skip. The second freezes. The third runs the binary tests on the build, as the CI job does.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 1364 passed, 10 skipped (the ten binary tests).
- [Harness pytest](tests-evidences/pytest-harness.txt): 2507 passed.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Ticket references](tests-evidences/ticket-refs.txt), [the plan view](tests-evidences/plan-view.txt) and [the run onto develop](tests-evidences/onto-develop.txt): clean.
- [Planner facts](tests-evidences/planner-facts.md): the facts the plan relied on.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/tickets/T0.10/tests-evidences/`](tests-evidences/) | The ten binary tests are all skipped in the evidence, so the `freeze` job on the pull request is their first run. Confirm it passes on the three runners before merging. If a local freeze was run, record its `HSCAFFOLD_FROZEN_BUILD` pytest output. |
| [`tests/packaging/freeze/test_frozen_binary.py`](../../../tests/packaging/freeze/test_frozen_binary.py) | [`pyproject.toml`](../../../pyproject.toml) declares no entry points yet, so both listings are empty and the comparison passes even if the build reads no dist-info. Once a first-party pack declares one, assert that the build sees the `harness-scaffold` distribution (task K02). |
| [`tests/packaging/freeze/test_freeze_job.py`](../../../tests/packaging/freeze/test_freeze_job.py) | `Step` and `Job` are module-level aliases that do not follow the `<Name>T` exception. Move them into the class or rename them (task K03). |
| [`packaging/README.md`](../../../packaging/README.md) | The Overview says the entry scripts import the command line and the registry "and nothing else", but the listing script also imports `LogSetup` and `SecretMask`. Reword (task K09). |
| [`packaging/freeze/freeze_setup.py`](../../../packaging/freeze/freeze_setup.py) | `_metadata` fails with a bare `IndexError` on `names[0]` when no dist-info is listed. Log at `ERROR` and raise a clear `SE` error naming a missing `--no-editable` sync. `_executables` has two statements and does not log (task K07). |
| [`.claude/skills/readme/templates/README.md`](../../../.claude/skills/readme/templates/README.md) and [`docs/tickets/LESSONS.md`](../LESSONS.md) | The readme template still holds the source project's AGPL-3.0 badge and "AI-native ERP" footer. Adapt it and record the lesson. The ruff evidence also left out `packaging/freeze/*.py`, which CI checks. Both are outside this ticket. |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Line [`100`](../../../.github/workflows/README.md#L100) is one line of about 230 characters, the rest wraps at 120 (task K09). |
