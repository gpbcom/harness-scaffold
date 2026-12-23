# 🎫 T3.29: Three-way merge of an overridden managed file at upgrade

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T07-07](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md#statement)
- [📏 BR-F3-10](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md#statement)
- [📏 BR-F3-10 An overridden managed file is merged three ways](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)
- [📌 REQ-T07-07 Three-way merge of an overridden managed file](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)
- [📏 BR-F3-02 An override is never overwritten](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📝 UC-F3-01 Upgrade the engine and the managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)
- [📝 UC-F3-02 Customise a managed file through an override](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)
- [🗃️ E-F3-01 Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [🗃️ E-F3-02 Override](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)
- [📌 REQ-T07-03 Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📌 REQ-T07-06 Preview of every change](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📌 REQ-T07-08](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.29 is planned as 16 tasks in three layers, with tests first. Wave 1 has seven test-writer tasks:
- K01: the models
- K02 and K03: the managed three-way merge and its base folder
- K04: the `three-way` override header
- K05: the merge block of the preview
- K06: the upgrade's merge step and `ScopeRender.render_raw`
- K07: the upgrade flow

The implementers follow, each depending on its tests:
- K08: the models in `src/hscaffold/model/managed/merge/`, plus `OverrideMode.THREE_WAY`.
- K09: the pure `ThreeWayMerge`, `MergeBaseFolder` and their errors in `src/hscaffold/managed/three/way/merge/`.
- K10: `OverrideMerge` parses the three-way header.
- K11: `MergeScreen` in `module/lifecycle/preview/`.
- K12: `UpgradeMerge` and `ScopeRender.render_raw` in `module/lifecycle/upgrade/`.
- K13: the `Upgrade` flow, which shows the merge, asks per file and per overlap (team's text first and recommended), handles `--yes` (team's text kept, file named, exit 1), and never writes the override.

Three doc-writer tasks own the README and `.graphify/` of the folders whose code changes:
- K14: `src/hscaffold/managed`
- K15: `src/hscaffold/model/managed`
- K16: `src/hscaffold/module/lifecycle`

No task touches a container README, `pyproject.toml` or `uv.lock`. Each test-writer and implementer pair shares the same interface text, built on the existing `OverrideFolder`, `OverrideMerge`, `ScopeRender`, `UpgradeDiff`, `Upgrade`, `TerminalView`, `ConfirmPrompt` and `ChoicePrompt`. The one folder near the limit, `tests/lifecycle/upgrade/upgrade` (4 of 5), gets only one new file (K07), so it reaches the limit and no sub-folder is needed.

## 🧐 Assumptions

- The override's opt-in key (`merge: three-way`) is Proposed in REQ-T07-07, while BR-F3-10 offers the merge for any overridden file in the preview; this ticket takes the opt-in as written in REQ-T07-07, to be confirmed by the owner.
- The roadmap row names the folders `src/hscaffold/managed/three/way/merge/`, `src/hscaffold/module/lifecycle/preview/` and `src/hscaffold/module/lifecycle/upgrade/`, while REQ-T07-07 names `tests/managed/merge/`; the roadmap's paths are taken.
- Where the two pages differ on `--yes` with an overlap, BR-F3-10 (team's text kept, listed, exit `1`) is taken, as the most conservative option.
- The preview's layout is that of S-F3-01, whose page does not detail merged hunks; the display of merged and overlapping hunks is taken from REQ-T07-07 criterion 3.
- The merge is not built on the clarification mechanism of T3.32; the overlap question is the minimum REQ-T07-07 criterion 2 states.
- The opt-in key `merge: three-way` that REQ-T07-07 marks as Proposed is written as a new override mode, `three-way` (`OverrideMode.THREE_WAY`, E-F3-02 field `mode`). It uses the existing header mechanism: the override's first line is the comment `hscaffold-override: three-way`, wrapped like the `extend` header. To be confirmed by the owner.
- No specification says where the engine's previous render is kept, and the manifest holds only hashes. The render an override was made against (the base) is therefore kept at `.hscaffold/bases/<path>`. It is recorded only with the first confirmed write after the override opts in, and never rewritten. Until a base exists, the file behaves as today: the override wins whole (D47).
- With `--yes` and an overlap, the BR-F3-10 row is followed: the non-overlapping changes are merged, the overlap keeps the team's text, the file is named, and the exit code is 1. REQ-T07-07 criterion 4 instead says the file is skipped. TICKET.md takes BR-F3-10.
- The overlap question offers only two answers: 'team' (recommended, the default and listed first) and 'engine'. The 'or edit' choice of the S-F3-01 mock-up, whose wording is Proposed, is left out, and the shared clarification mechanism of T3.32 is not used.
- A merge is offered only when the engine's render differs from the base. A drifted managed file is never merged: it stays on the existing replace-or-skip path.
- A merge accepted earlier is recognised when the disk holds the merged text with every overlap on the team's side. So a merge that earlier took the engine's side at an overlap is offered again at the next upgrade, which is the conservative outcome.
- The merge is line-based (`difflib`), with line ends normalised to `\n` and a BOM stripped, as REQ-T07-05 asks.
- The tests of the merge are in `tests/managed/three/way/merge/`, under the roadmap's folder `src/hscaffold/managed/three/way/merge/` (TICKET.md), not in REQ-T07-07's `tests/managed/merge/`. The new models are in `src/hscaffold/model/managed/merge/` (D37).
- `uninstall` and `doctor` do not yet know `.hscaffold/bases/`. Removing or diagnosing the bases is left to a follow-up, since no specification of this ticket asks for it.
- `tests/lifecycle/upgrade/upgrade/` reaches its five-file limit with K07's `test_merge.py`. The tests of `UpgradeMerge` therefore go in `tests/lifecycle/upgrade/test_merge.py`.
- No relayed user request reached this planner: only the workflow's task was acted on.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08) | 1 of 1 |
| 3 | [K09](#k09), [K10](#k10), [K11](#k11), [K15](#k15) | 4 of 4 |
| 4 | [K12](#k12), [K14](#k14) | 2 of 2 |
| 5 | [K13](#k13) | 1 of 1 |
| 6 | [K16](#k16) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the merge models and of the three-way override mode | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the pure three-way merge and its errors | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the merge base folder | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests of the three-way override header | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests of the merge block of the upgrade preview | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) Tests of the upgrade's merge step and of the raw render | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K07](#k07) Tests of the upgrade flow with a three-way override | 🧪 test-writer | none | [K13](#k13) |
| 2 | [K08](#k08) Merge models and the three-way override mode | 🐍 implementer | [K01](#k01) | [K09](#k09), [K10](#k10), [K11](#k11), [K15](#k15) |
| 3 | [K09](#k09) The pure three-way merge, its base folder and its errors | 🐍 implementer | [K02](#k02), [K03](#k03), [K08](#k08) | [K12](#k12), [K14](#k14) |
| 3 | [K10](#k10) Parse the three-way override header | 🐍 implementer | [K04](#k04), [K08](#k08) | [K12](#k12), [K14](#k14) |
| 3 | [K11](#k11) The merge block of the upgrade preview | 🐍 implementer | [K05](#k05), [K08](#k08) | [K13](#k13), [K16](#k16) |
| 3 | [K15](#k15) README of model/managed/ with the merge models | 📝 doc-writer | [K08](#k08) | none |
| 4 | [K12](#k12) The upgrade's merge step and the raw render | 🐍 implementer | [K06](#k06), [K09](#k09), [K10](#k10) | [K13](#k13), [K16](#k16) |
| 4 | [K14](#k14) README of managed/ with the three-way merge | 📝 doc-writer | [K09](#k09), [K10](#k10) | none |
| 5 | [K13](#k13) The upgrade flow merges three-way overrides | 🐍 implementer | [K07](#k07), [K11](#k11), [K12](#k12) | [K16](#k16) |
| 6 | [K16](#k16) README of module/lifecycle/ with the merge at upgrade | 📝 doc-writer | [K11](#k11), [K12](#k12), [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the merge models and of the three-way override mode"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the pure three-way merge and its errors"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the merge base folder"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the three-way override header"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the merge block of the upgrade preview"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the upgrade's merge step and of the raw render"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the upgrade flow with a three-way override"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Merge models and the three-way override mode"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The pure three-way merge, its base folder and its errors"]:::implementer
    K10["K10 · 🐍 implementer<br/>Parse the three-way override header"]:::implementer
    K11["K11 · 🐍 implementer<br/>The merge block of the upgrade preview"]:::implementer
    K15["K15 · 📝 doc-writer<br/>README of model/managed/ with the merge models"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>The upgrade's merge step and the raw render"]:::implementer
    K14["K14 · 📝 doc-writer<br/>README of managed/ with the three-way merge"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The upgrade flow merges three-way overrides"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K16["K16 · 📝 doc-writer<br/>README of module/lifecycle/ with the merge at upgrade"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K09
  K08 --> K09
  K04 --> K10
  K08 --> K10
  K05 --> K11
  K08 --> K11
  K08 --> K15
  K06 --> K12
  K09 --> K12
  K10 --> K12
  K09 --> K14
  K10 --> K14
  K07 --> K13
  K11 --> K13
  K12 --> K13
  K11 --> K16
  K12 --> K16
  K13 --> K16
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the merge models and of the three-way override mode

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/managed/merge/test_enums.py`
- `tests/model/managed/merge/test_merge.py`
- `tests/model/managed/merge/hunk/test_hunk.py`
- `tests/model/managed/override/test_enums.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/managed/merge tests/model/managed/override/test_enums.py` fails only on the import of the not-yet-written modules pinned in the interface (`hscaffold.model.managed.merge...`). `tests/model/managed/override/test_enums.py` collects.

**Brief:**

Write the tests of the new Pydantic models of the three-way merge, and update the override enums' test for the new mode `three-way`.

Specifications applied: BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md), E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md, field `mode`), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to write:
- `tests/model/managed/merge/test_enums.py`: one `TestEnums` class for `MergeHunkKind` and `OverlapChoice`: their values, members sorted by name, kebab-case values, one member per value, StrEnum, an unknown value refused. Follow the shape of `tests/model/managed/override/test_enums.py`.
- `tests/model/managed/merge/hunk/test_hunk.py`: `TestMergeHunk` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` parametrised on each field with its own exception, `test_rejects_unknown_keys`, `test_round_trip`). Add tests for `kept_lines` (MERGED with a team change, MERGED with an engine change, OVERLAP keeps the team's lines), `is_engine_change`, a `start_line` of 0 and a bool refused with `SEMergeHunkInvalidStartLine`.
- `tests/model/managed/merge/test_merge.py`: `TestFileMerge` with the same six tests, plus: hunks given out of order come back sorted by `start_line`; a dict hunk is validated; `merged_hunks`, `overlaps`, `has_overlap` and `engine_changes`; a path with `..`, absolute or with a drive is refused with `SEFileMergeInvalidPath`; a backslash is read as `/`.
- `tests/model/managed/override/test_enums.py` (existing): the modes now hold `THREE_WAY = "three-way"` and are three, sorted by name. Keep every other test as it is.

Rules: AGENT.md "Tests" (one `Test<Subject>` class per file, sentence names, `pytest.raises` with the specific exception, no `__init__.py`, no mocks). Import exceptions from their package (`hscaffold.model.managed.merge.exception`, `hscaffold.model.managed.merge.hunk.exception`). The modules do not exist yet: the only collection error you may leave is the import of the modules pinned in the interface. Report it.

Interface (the tests and the code meet on it): Module `hscaffold.model.managed.override.enums` (changed, src/hscaffold/model/managed/override/enums.py):
- `@unique class OverrideMode(StrEnum)`: `EXTEND = "extend"`, `REPLACE = "replace"`, `THREE_WAY = "three-way"` (members in name order; `Attributes:` lists THREE_WAY: the override is the team's whole file, merged three ways with the engine's new render at upgrade). `OverrideFormat` is unchanged.

Module `hscaffold.model.managed.merge.enums` (new, src/hscaffold/model/managed/merge/enums.py), its enums in name order:
- `@unique class MergeHunkKind(StrEnum)`: `MERGED = "merged"` (one side changed, or both made the same change), `OVERLAP = "overlap"` (both sides changed the same lines differently).
- `@unique class OverlapChoice(StrEnum)`: `ENGINE = "engine"` (take the engine's text), `TEAM = "team"` (keep the team's text, the recommended one).

Module `hscaffold.model.managed.merge.hunk.hunk` (new): `class MergeHunk(BaseModel)` with `model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)`:
- `START_LINE_MIN: ClassVar[int] = 1`
- `kind: MergeHunkKind`: required, a member or its value.
- `start_line: int`: required. It is the 1-based line of the base where the hunk starts, or `len(base lines) + 1` for an insertion at the end. It must be an int >= `START_LINE_MIN`, and a bool is refused.
- `base_lines: List[str] = []`, `team_lines: List[str] = []`, `engine_lines: List[str] = []`: each line keeps its `"\n"`, `None` becomes `[]`, and only a list of strings is accepted.
- `@property kept_lines -> List[str]`:
  - MERGED: `team_lines` when they differ from `base_lines`, else `engine_lines`.
  - OVERLAP: `team_lines`.
- `@property is_engine_change -> bool`: `engine_lines != base_lines`.
- Raises exceptions from the package `hscaffold.model.managed.merge.hunk.exception`:
  - They are in the file `merge_hunk_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.
  - `SEInvalidMergeHunkException(SEInvalidModelException)` comes first.
  - Then `SEMergeHunkInvalidBaseLines`, `SEMergeHunkInvalidEngineLines`, `SEMergeHunkInvalidKind`, `SEMergeHunkInvalidStartLine` and `SEMergeHunkInvalidTeamLines`, each a subclass of `SEInvalidMergeHunkException`, raised by the validator of its field.

Module `hscaffold.model.managed.merge.merge` (new): `class FileMerge(BaseModel)` with the same `model_config`:
- `path: str`: required. It is stripped and a `\\` is read as `/`. It must be non-empty and relative, with no drive and no `..` segment.
- Three texts, where `None` becomes `""` and a non-string is refused:
  - `base_text: str = ""`: the engine's previous render.
  - `team_text: str = ""`: the override's text.
  - `engine_text: str = ""`: the engine's new render.
- `hunks: List[MergeHunk] = []`: `MergeHunk` items or dicts validated as one. `None` becomes `[]`. They are sorted by `start_line`.
- `@property merged_hunks -> List[MergeHunk]` (kind MERGED, in order), `@property overlaps -> List[MergeHunk]` (kind OVERLAP, in order), `@property has_overlap -> bool`, `@property engine_changes -> List[MergeHunk]` (the hunks whose `is_engine_change`).
- Raises exceptions from the package `hscaffold.model.managed.merge.exception`:
  - They are in the file `file_merge_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.
  - `SEInvalidFileMergeException(SEInvalidModelException)` comes first.
  - Then `SEFileMergeInvalidBaseText`, `SEFileMergeInvalidEngineText`, `SEFileMergeInvalidHunks`, `SEFileMergeInvalidPath` and `SEFileMergeInvalidTeamText`.

Model exceptions are built like the existing ones, as in `SEFileMergeInvalidPath(f"Invalid path: {value!r}.", "Must be ...")`. `SEInvalidModelException` comes from `hscaffold.exception`. The models never log.

### <a id="k02"></a>K02: Tests of the pure three-way merge and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/managed/three/way/merge/test_merge.py`
- `tests/managed/three/way/merge/exception/test_merge_errors.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/three/way/merge/test_merge.py tests/managed/three/way/merge/exception/test_merge_errors.py` fails only on the import of the not-yet-written modules pinned in the interface.

**Brief:**

Write the tests of `ThreeWayMerge`, the pure line-based merge of the engine's previous render (base), the team's override and the engine's new render. Also write the tests of the error family of the package.

Specifications applied:
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 and 2, the measure, and "Tests" on the three systems.
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): the examples table.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- Repository layout (docs/specs/03-technical/repository-layout.md).

`tests/managed/three/way/merge/test_merge.py` holds one `TestThreeWayMerge` class. Cover:
- The team changed line 3 and the engine changed line 20: two MERGED hunks, no overlap, and `resolve` holds both changes.
- Both changed line 3 differently: one OVERLAP hunk with both sides.
  - `resolve` with no choice keeps the team's lines.
  - `resolve` with `[OverlapChoice.ENGINE]` takes the engine's.
  - The other regions are merged.
- Both made the identical change: a MERGED hunk, no overlap.
- Team == base: `resolve` gives the engine text. Engine == base: `resolve` gives the team text.
- Edge cases: insertions at the start and at the end, deletions, empty texts.
- `\r\n` and `\r` inputs and a leading BOM are normalised to `\n`, and the stored texts are normalised.
- The same inputs give an equal `FileMerge`.
- `resolve` with more choices than overlaps raises `SEMergeChoicesInvalid`.
- `unmerged` returns the engine's changes.

`tests/managed/three/way/merge/exception/test_merge_errors.py` holds one `TestMergeErrors` class. Cover:
- The hierarchy: `SEMergeError` is an `SEError`, and the three are subclasses of it.
- `cause` and `action` are kept.
- The package re-exports a sorted `__all__`.
- Look at an existing errors test in `tests/managed/override/exception/test_override_errors.py` for the shape.

Rules: AGENT.md "Tests". Prefer real inputs to mocks. Name the tests as sentences. Only the import of the modules pinned in the interface may fail at collection: report it.

Interface (the tests and the code meet on it): Models used, built by the models task (read only here):
- `hscaffold.model.managed.merge.enums`: `MergeHunkKind` (`MERGED = "merged"`, `OVERLAP = "overlap"`) and `OverlapChoice` (`ENGINE = "engine"`, `TEAM = "team"`).
- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk`, a frozen Pydantic model:
  - Fields: `kind: MergeHunkKind`; `start_line: int` >= 1, the 1-based line of the base where the hunk starts (`len(base lines) + 1` for an insertion at the end); `base_lines`, `team_lines`, `engine_lines: List[str]`, each line with its `\n`.
  - `kept_lines -> List[str]`: MERGED gives `team_lines` when they differ from `base_lines`, else `engine_lines`. OVERLAP gives `team_lines`.
  - `is_engine_change -> bool`.
- `hscaffold.model.managed.merge.merge.FileMerge`, a frozen Pydantic model:
  - Fields: `path: str`; `base_text`, `team_text`, `engine_text: str`; `hunks: List[MergeHunk]`, sorted by `start_line`.
  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.

Package `hscaffold.managed.three.way.merge.exception`:
- The file is src/hscaffold/managed/three/way/merge/exception/merge_errors.py. `__init__.py` re-exports the four in a sorted `__all__`.
- `class SEMergeError(SEError)`: base class for every error raised while merging an overridden file three ways or keeping its base.
- `class SEMergeBaseUnreadable(SEMergeError)`: a base leaves its folder, cannot be read or is not UTF-8.
- `class SEMergeBaseUnwritable(SEMergeError)`: a base leaves its folder or cannot be written.
- `class SEMergeChoicesInvalid(SEMergeError)`: more overlap choices than overlaps.
- Built like `SEOverrideInvalid`: `SEMergeBaseUnreadable(cause: str, action: str)`, with `error.cause` holding the cause. `SEError` comes from `hscaffold.exception`.

Module `hscaffold.managed.three.way.merge.merge`: `class ThreeWayMerge`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge`:
  - Normalises `\r\n` and `\r` to `\n` and strips a leading BOM in the three texts, and stores the normalised texts in `base_text`, `team_text` and `engine_text`.
  - Compares base to team and base to engine line by line (`difflib.SequenceMatcher` on lines kept with their ends).
  - A region where only one side changed, or where both made the identical change, is one MERGED hunk.
  - A region where both sides changed differently and their base ranges overlap or touch (the same insertion point included) is one OVERLAP hunk.
  - Every region where a side differs from the base is a hunk, sorted by `start_line`.
  - Pure: no disk access, and the same inputs give an equal `FileMerge`.
- `def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str`:
  - Rebuilds the text from `base_text`. Every MERGED hunk is replaced by its `kept_lines`.
  - The n-th OVERLAP hunk is replaced by `team_lines` when `choices[n]` is TEAM or is missing, and by `engine_lines` when it is ENGINE.
  - With no hunk it returns `team_text`.
  - Raises `SEMergeChoicesInvalid` when `len(choices) > len(merge.overlaps)`.
- `def unmerged(self, merge: FileMerge) -> List[MergeHunk]`: returns `merge.engine_changes`, the engine's changes a declined merge loses.
- Guarantees:
  - When no hunk overlaps, `resolve(merge)` holds the team's and the engine's changes.
  - Team == base gives `resolve(...) == engine`, and engine == base gives `resolve(...) == team`.
  - No content is logged, only paths and counts.

Module `hscaffold.managed.three.way.merge.base.folder`: `class MergeBaseFolder`
- `DEFAULT_FOLDER: ClassVar[str] = ".hscaffold/bases"`. Attributes: `root: Path`, `path: Path` (`root / (folder or DEFAULT_FOLDER)`) and `logger: Logger`.
- `def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- `def read(self, target: str) -> Optional[str]`:
  - A `\\` in the target is read as `/`. Returns `None` when no base file exists, else the UTF-8 text with a leading BOM stripped.
  - Raises `SEMergeBaseUnreadable` when the target is absolute, holds a `..` segment, resolves outside the folder, or the file cannot be read or is not UTF-8.
- `def save(self, target: str, text: str) -> None`:
  - Writes `text.encode("utf-8")` at `path / target`, creating the parent folders. No BOM is written, and the line ends stay as given.
  - Raises `SEMergeBaseUnwritable` when the target leaves the folder or the file cannot be written.
- It never touches `.hscaffold/overrides/`, and logs paths only.

### <a id="k03"></a>K03: Tests of the merge base folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/managed/three/way/merge/base/test_folder.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/three/way/merge/base/test_folder.py` fails only on the import of the not-yet-written modules pinned in the interface.

**Brief:**

Write the tests of `MergeBaseFolder`, the folder `.hscaffold/bases/` where the engine keeps the render each three-way override was made against. That render is the base of the three-way merge (the "engine's previous render").

Specifications applied:
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criterion 5 and the measure.
- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).
- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).
- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).

`tests/managed/three/way/merge/base/test_folder.py` holds one `TestMergeBaseFolder` class, on `tmp_path`. Cover:
- `read` returns `None` when no base exists.
- `save` then `read` round-trips UTF-8 text, nested targets included (`.claude/agents/planner.md`), and creates the folders.
- A BOM is stripped on read. A backslash target is read as `/`.
- A custom `folder` is used.
- `..`, absolute and drive targets raise `SEMergeBaseUnreadable` on read and `SEMergeBaseUnwritable` on save.
- Invalid UTF-8 raises `SEMergeBaseUnreadable`.
- `save` writes nothing under `.hscaffold/overrides/`: an override file placed there stays byte-identical.
- The bytes written are `text.encode("utf-8")` exactly.

Rules: AGENT.md "Tests". No mocks: use real files. A test that needs a read-only file must work on the three systems, or be skipped on the system where it cannot. Only the import of the modules pinned in the interface may fail at collection: report it.

Interface (the tests and the code meet on it): Models used, built by the models task (read only here):
- `hscaffold.model.managed.merge.enums`: `MergeHunkKind` (`MERGED = "merged"`, `OVERLAP = "overlap"`) and `OverlapChoice` (`ENGINE = "engine"`, `TEAM = "team"`).
- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk`, a frozen Pydantic model:
  - Fields: `kind: MergeHunkKind`; `start_line: int` >= 1, the 1-based line of the base where the hunk starts (`len(base lines) + 1` for an insertion at the end); `base_lines`, `team_lines`, `engine_lines: List[str]`, each line with its `\n`.
  - `kept_lines -> List[str]`: MERGED gives `team_lines` when they differ from `base_lines`, else `engine_lines`. OVERLAP gives `team_lines`.
  - `is_engine_change -> bool`.
- `hscaffold.model.managed.merge.merge.FileMerge`, a frozen Pydantic model:
  - Fields: `path: str`; `base_text`, `team_text`, `engine_text: str`; `hunks: List[MergeHunk]`, sorted by `start_line`.
  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.

Package `hscaffold.managed.three.way.merge.exception`:
- The file is src/hscaffold/managed/three/way/merge/exception/merge_errors.py. `__init__.py` re-exports the four in a sorted `__all__`.
- `class SEMergeError(SEError)`: base class for every error raised while merging an overridden file three ways or keeping its base.
- `class SEMergeBaseUnreadable(SEMergeError)`: a base leaves its folder, cannot be read or is not UTF-8.
- `class SEMergeBaseUnwritable(SEMergeError)`: a base leaves its folder or cannot be written.
- `class SEMergeChoicesInvalid(SEMergeError)`: more overlap choices than overlaps.
- Built like `SEOverrideInvalid`: `SEMergeBaseUnreadable(cause: str, action: str)`, with `error.cause` holding the cause. `SEError` comes from `hscaffold.exception`.

Module `hscaffold.managed.three.way.merge.merge`: `class ThreeWayMerge`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge`:
  - Normalises `\r\n` and `\r` to `\n` and strips a leading BOM in the three texts, and stores the normalised texts in `base_text`, `team_text` and `engine_text`.
  - Compares base to team and base to engine line by line (`difflib.SequenceMatcher` on lines kept with their ends).
  - A region where only one side changed, or where both made the identical change, is one MERGED hunk.
  - A region where both sides changed differently and their base ranges overlap or touch (the same insertion point included) is one OVERLAP hunk.
  - Every region where a side differs from the base is a hunk, sorted by `start_line`.
  - Pure: no disk access, and the same inputs give an equal `FileMerge`.
- `def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str`:
  - Rebuilds the text from `base_text`. Every MERGED hunk is replaced by its `kept_lines`.
  - The n-th OVERLAP hunk is replaced by `team_lines` when `choices[n]` is TEAM or is missing, and by `engine_lines` when it is ENGINE.
  - With no hunk it returns `team_text`.
  - Raises `SEMergeChoicesInvalid` when `len(choices) > len(merge.overlaps)`.
- `def unmerged(self, merge: FileMerge) -> List[MergeHunk]`: returns `merge.engine_changes`, the engine's changes a declined merge loses.
- Guarantees:
  - When no hunk overlaps, `resolve(merge)` holds the team's and the engine's changes.
  - Team == base gives `resolve(...) == engine`, and engine == base gives `resolve(...) == team`.
  - No content is logged, only paths and counts.

Module `hscaffold.managed.three.way.merge.base.folder`: `class MergeBaseFolder`
- `DEFAULT_FOLDER: ClassVar[str] = ".hscaffold/bases"`. Attributes: `root: Path`, `path: Path` (`root / (folder or DEFAULT_FOLDER)`) and `logger: Logger`.
- `def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- `def read(self, target: str) -> Optional[str]`:
  - A `\\` in the target is read as `/`. Returns `None` when no base file exists, else the UTF-8 text with a leading BOM stripped.
  - Raises `SEMergeBaseUnreadable` when the target is absolute, holds a `..` segment, resolves outside the folder, or the file cannot be read or is not UTF-8.
- `def save(self, target: str, text: str) -> None`:
  - Writes `text.encode("utf-8")` at `path / target`, creating the parent folders. No BOM is written, and the line ends stay as given.
  - Raises `SEMergeBaseUnwritable` when the target leaves the folder or the file cannot be written.
- It never touches `.hscaffold/overrides/`, and logs paths only.

### <a id="k04"></a>K04: Tests of the three-way override header

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/managed/override/merge/override/merge/test_three_way.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/override/merge/override/merge/test_three_way.py` collects, or fails only on a name pinned in the interface and not written yet.

**Brief:**

Write the tests of the opt-in of an override to the three-way merge. An override whose first line is the comment `hscaffold-override: three-way` is parsed as an override of mode `three-way`. Until the person confirms a merge, it renders exactly as a replace override does.

Specifications applied:
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 and 6, the opt-in `merge: three-way`, which is Proposed.
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).
- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md, field `mode`).
- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

`tests/managed/override/merge/override/merge/test_three_way.py` holds one `TestThreeWayOverride` class. Read `conftest.py` and `test_parse.py` in that folder for the existing fixtures and shape. Cover:
- `three_way_header` for `.md`, `.json` and `.yaml` paths.
- `parse` of a text whose first line is that header gives `OverrideMode.THREE_WAY`, with the rest as `content`. The same holds with a BOM, with `\r\n` line ends, and with trailing spaces on the header line.
- A header alone gives an empty content.
- The extend header still gives EXTEND.
- Another first line still gives REPLACE with the whole text.
- `merge_override` of a THREE_WAY override returns its content, as REPLACE does, whatever the generated text.
- A THREE_WAY override of a `.json` target with invalid JSON raises `SEOverrideInvalid`.

Rules: AGENT.md "Tests". Do not change the existing test files of that folder. Only the use of names pinned in the interface and not written yet may fail: report it.

Interface (the tests and the code meet on it): Model, changed by the models task: `hscaffold.model.managed.override.enums.OverrideMode` gains `THREE_WAY = "three-way"` beside `EXTEND = "extend"` and `REPLACE = "replace"`. `hscaffold.model.managed.override.override.Override(path, mode, content)` is otherwise unchanged.

Module `hscaffold.managed.override.merge.merge`, the existing `class OverrideMerge`, changed:
- `THREE_WAY_TEXT: ClassVar[str] = "hscaffold-override: three-way"`
- `def three_way_header(self, path: str) -> str`: wrapped in a comment as `header()` does:
  - `"<!-- hscaffold-override: three-way -->"` for `.md`, `.markdown`, `.html` and `.xml`.
  - `"// hscaffold-override: three-way"` for `.json`, `.jsonc`, `.js` and `.ts`.
  - `"# hscaffold-override: three-way"` otherwise.
  - No line end.
- `def parse(self, path: str, text: str) -> Override`: unchanged for every other text.
  - After the BOM is stripped and the line ends are normalised to `\n`, a first line whose `rstrip()` equals `three_way_header(path)` gives `Override(path=path, mode=OverrideMode.THREE_WAY, content=<the text after the first line, "" when none>)`.
  - Raises `SEOverrideInvalid` as before.
- `def merge_override(self, generated: str, override: Override) -> str`: a THREE_WAY override returns `override.content` exactly as REPLACE does.
  - JSON and YAML content is checked, and `SEOverrideInvalid` is raised when it is invalid.
  - The managed file stays the override until the person confirms a merge.
- Unchanged: `HEADER_TEXT = "hscaffold-override: extend"`, `header(path)` and `target_format(path)`.
- `SEOverrideInvalid` comes from `hscaffold.managed.override.exception`.

### <a id="k05"></a>K05: Tests of the merge block of the upgrade preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/lifecycle/preview/test_merge.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/lifecycle/preview/test_merge.py` fails only on the import of the not-yet-written modules pinned in the interface.

**Brief:**

Write the tests of `MergeScreen`, the block "Merged three ways" the upgrade preview prints after the file changes. It shows each merged file with its merged hunks and its overlapping hunks, both sides of an overlap with the team's text first, and the engine's changes a declined merge leaves out.

Specifications applied:
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 2 and 3.
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).
- REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md).
- UC-F3-01 A8 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).
- The mock-up of S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).

`tests/lifecycle/preview/test_merge.py` holds one `TestMergeScreen` class. Build `FileMerge` and `MergeHunk` values directly. Print through `TerminalConsole(probe=TtyProbe(interactive=False))` and read `probe.output.getvalue()`, as `tests/lifecycle/preview/test_screen.py` does. Cover:
- An empty sequence prints nothing.
- One file with an engine change at line 20 and a team change at line 3:
  - The title is printed.
  - One MERGED_LINE is printed for line 20.
  - No line is printed for the team-only hunk.
- An overlap at line 12 prints OVERLAP_LINE with "keep your text (recommended)".
- Several files keep their order.
- `display_overlap` prints TEAM_SIDE and the team's lines before ENGINE_SIDE and the engine's lines.
- `display_unmerged` prints one UNMERGED_LINE per engine change.
- No content of a line appears in the logs (caplog).

Rules: AGENT.md "Tests". Only the import of the modules pinned in the interface may fail at collection: report it.

Interface (the tests and the code meet on it): Models used, built by the models task (read only here):
- `hscaffold.model.managed.merge.enums.MergeHunkKind`: `MERGED = "merged"`, `OVERLAP = "overlap"`.
- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk(kind: MergeHunkKind, start_line: int, base_lines: List[str] = [], team_lines: List[str] = [], engine_lines: List[str] = [])`:
  - A frozen model. `start_line` is the 1-based line in the base, and each line keeps its `\n`.
  - Properties: `kept_lines -> List[str]` and `is_engine_change -> bool` (`engine_lines != base_lines`).
- `hscaffold.model.managed.merge.merge.FileMerge(path: str, base_text: str = "", team_text: str = "", engine_text: str = "", hunks: List[MergeHunk] = [])`:
  - A frozen model, with its hunks sorted by `start_line`.
  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.

Module `hscaffold.module.lifecycle.preview.merge`: `class MergeScreen(TerminalView[Sequence[FileMerge]])`, with `TerminalView` from `hscaffold.terminal.view.view`:
- `TITLE: ClassVar[str] = "Merged three ways"`
- `MERGED_LINE: ClassVar[str] = "merged  {path}  line {line}: the engine's change kept with yours"`
- `OVERLAP_LINE: ClassVar[str] = "overlap  {path}  line {line}: keep your text (recommended), or take the engine's"`
- `UNMERGED_LINE: ClassVar[str] = "unmerged  {path}  line {line}: the engine's change was not merged"`
- `TEAM_SIDE: ClassVar[str] = "Your text, line {line}:"`
- `ENGINE_SIDE: ClassVar[str] = "The engine's text, line {line}:"`
- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`: `super().__init__(console)`, and it stores its own logger.
- `def display(self, shown: Sequence[FileMerge]) -> None`:
  - Prints nothing for an empty sequence.
  - Otherwise prints `console.text(TITLE)`. Then, for each `FileMerge` in order and each of its hunks in `start_line` order, it prints:
    - `console.line(LineKind.RUNNING, MERGED_LINE.format(path=merge.path, line=hunk.start_line))` for a MERGED hunk whose `is_engine_change` is True. A team-only hunk is the override and is not printed.
    - `console.line(LineKind.WARNING, OVERLAP_LINE.format(...))` for an OVERLAP hunk.
- `def display_overlap(self, merge: FileMerge, hunk: MergeHunk) -> None`:
  - Prints `console.text(TEAM_SIDE.format(line=hunk.start_line))`, then each of `hunk.team_lines` with its `\n` stripped through `console.text`.
  - Then prints `console.text(ENGINE_SIDE.format(line=hunk.start_line))` and each of `hunk.engine_lines` the same way.
- `def display_unmerged(self, merge: FileMerge) -> None`: prints `console.line(LineKind.INFORMATION, UNMERGED_LINE.format(path=merge.path, line=hunk.start_line))` for each hunk of `merge.engine_changes`.
- Logs counts and paths, never the content of a line.

`LineKind` comes from `hscaffold.terminal.theme.enums`, and `TerminalConsole` from `hscaffold.terminal.console.console`.

### <a id="k06"></a>K06: Tests of the upgrade's merge step and of the raw render

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/lifecycle/upgrade/merge/test_merge.py`
- `tests/lifecycle/upgrade/test_scope_render.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/lifecycle/upgrade/merge/test_merge.py tests/lifecycle/upgrade/test_scope_render.py` fails only on the import of the not-yet-written modules pinned in the interface. The existing tests of `test_scope_render.py` still collect.

**Brief:**

Write the tests of `UpgradeMerge`, which finds the three-way overrides of a scope, merges each with its base and the engine's new render, and records missing bases. Also add the tests of `ScopeRender.render_raw`, the render before any override is merged.

Specifications applied:
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1, 5 and 6, and the measure.
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).
- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).
- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).
- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

`tests/lifecycle/upgrade/merge/test_merge.py` holds one `TestUpgradeMerge` class, on `tmp_path` with real files: overrides in `.hscaffold/overrides/<path>`, bases in `.hscaffold/bases/<path>`. Cover:
- No override, a replace override and an extend override give no merge.
- A three-way override with no base gives no merge.
- A three-way override with a base equal to the raw render (the engine is unchanged) gives no merge, `\r\n` included.
- A three-way override with an older base gives one `FileMerge`:
  - Its `team_text` is the override without its header line.
  - Its `engine_text` is the raw render.
- Merges come in path order.
- An invalid override (`../` target, or invalid JSON for a `.json` target) or an unreadable base is skipped without raising.
- `save_missing_bases`:
  - Saves the raw render only for three-way overrides with no base, and returns the saved paths sorted.
  - Never rewrites an existing base.
  - Never changes a byte of the overrides folder.
- `merges` writes nothing: snapshot the folder before and after.

`tests/lifecycle/upgrade/test_scope_render.py` (existing): add tests to its `TestScopeRender` class, and leave the existing tests unchanged. Cover:
- `render_raw` returns, for the same config and toolset, the same paths as `render`.
- With an override in place, `render_raw` gives the template's text, while `render` gives the override's.

Reuse the fixtures already in that file.

Rules: AGENT.md "Tests". No mocks. Only the import of the modules pinned in the interface, or a call to `render_raw`, may fail before the code is written: report it.

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.scope_render`, the existing `class ScopeRender`, with one new public method:
- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`:
  - Returns the rendered text of every managed file of the scope, keyed by its path, before any override is merged. The paths are the same as those of `render()`.
  - It writes nothing.
- `render(config, chosen) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]` keeps its signature and its result.

Module `hscaffold.module.lifecycle.upgrade.merge.merge`: `class UpgradeMerge`
- Attributes: `scope_root: Path`, `overrides: OverrideFolder`, `bases: MergeBaseFolder`, `merge: ThreeWayMerge` and `logger: Logger`.
- `def __init__(self, scope_root: Path, overrides: Optional[OverrideFolder] = None, bases: Optional[MergeBaseFolder] = None, merge: Optional[ThreeWayMerge] = None, logger: Optional[Logger] = None) -> None`: the defaults are `OverrideFolder(scope_root)`, `MergeBaseFolder(scope_root)` and `ThreeWayMerge()`.
- `def merges(self, raw: Mapping[str, str]) -> List[FileMerge]`:
  - For each path of `raw`, sorted, it reads the override with `overrides.read(path)`.
  - It keeps the path only when the override's mode is `OverrideMode.THREE_WAY`, `bases.read(path)` returns a base, and that base, line ends normalised to `\n`, differs from `raw[path]` normalised the same way.
  - For a kept path it returns `merge.merge(path, base, override.content, raw[path])`.
  - `SEOverrideInvalid` or `SEMergeBaseUnreadable` skips the path with a WARNING log, and the file stays the override.
  - It only reads.
- `def save_missing_bases(self, raw: Mapping[str, str]) -> List[str]`:
  - For each path of `raw`, sorted, whose override is THREE_WAY and has no base yet, it calls `bases.save(path, raw[path])`.
  - Returns the saved paths, sorted.
  - It never rewrites an existing base, and never writes the overrides folder.
  - Raises `SEMergeBaseUnwritable`.

Names it uses, pinned by other tasks:
- `hscaffold.managed.override.folder.OverrideFolder(root).read(target) -> Optional[Override]` raises `SEOverrideInvalid`, from `hscaffold.managed.override.exception`. Its folder is `.hscaffold/overrides`.
- A three-way override file's first line is the header:
  - `"<!-- hscaffold-override: three-way -->"` for a `.md` target.
  - `"// hscaffold-override: three-way"` for `.json` and `.js`.
  - `"# hscaffold-override: three-way"` otherwise.
  - The rest of the file is the team's whole file, which `Override.content` holds.
- `hscaffold.model.managed.override.enums.OverrideMode.THREE_WAY = "three-way"`.
- `hscaffold.managed.three.way.merge.base.folder.MergeBaseFolder(root)`:
  - `DEFAULT_FOLDER = ".hscaffold/bases"`.
  - `read(target) -> Optional[str]` raises `SEMergeBaseUnreadable`, and `save(target, text) -> None` raises `SEMergeBaseUnwritable`. Both come from `hscaffold.managed.three.way.merge.exception`.
- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().merge(path, base, team, engine) -> FileMerge`.
- `hscaffold.model.managed.merge.merge.FileMerge`:
  - Fields: `path`, `base_text`, `team_text`, `engine_text` and `hunks`. The texts are normalised to `\n`.
  - Properties: `merged_hunks`, `overlaps`, `has_overlap` and `engine_changes`.

### <a id="k07"></a>K07: Tests of the upgrade flow with a three-way override

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/lifecycle/upgrade/upgrade/test_merge.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/lifecycle/upgrade/upgrade/test_merge.py` collects, or fails only on a name pinned in the interface and not written yet.

**Brief:**

Write the end-to-end tests of `Upgrade` with an override that opts in to the three-way merge: preview, interactive answers, `--yes`, no terminal, decline, dry run, and a second run.

Specifications applied:
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): every row of its examples.
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 to 6, and the measure.
- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).
- UC-F3-01 A8 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).
- UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

`tests/lifecycle/upgrade/upgrade/test_merge.py` holds one `TestUpgradeMerge` class. The folder then holds 5 Python files, its limit: add no other file there.
- Reuse, without changing them, the fixtures of `conftest.py` (`project`, `home`, `roots`, `templates`) and the helpers of `helpers.py` (`build_upgrade`, `install`, `write_templates`, `agent_spec`, `instructions_spec`, `snapshot`, `AGENT_PATH`).
- Keep the multi-line templates and the texts of this file as class constants.
- Scenario:
  - Write a multi-line agent template.
  - Place a three-way override at `<project>/.hscaffold/overrides/.claude/agents/planner.md`: its first line is `<!-- hscaffold-override: three-way -->`, and the rest is the render with the team's change on one line.
  - `install` (the first `--yes` run writes the override as today and records the base at `.hscaffold/bases/.claude/agents/planner.md`).
  - Change the template on another line, or on the same line for an overlap.
  - Run `build_upgrade(...).upgrade()`.

Cover:
1. Interactive `y` to the merge and `y` to write: the managed file holds both changes, exit SUCCESS, and the preview shows "Merged three ways" and the merged line.
2. An overlap, interactive: both sides are printed, the team's first, and the question is asked.
   - Answering `team` keeps the team's lines and `engine` takes the engine's.
   - Nothing is written before the final confirmation.
3. `--yes` with an overlap: the non-overlapping engine change is merged, the overlap keeps the team's text, OVERLAP_KEPT names the file, and exit FAILURE (1).
4. The override file is byte-identical after every run (all answers).
5. Declining the merge (`n`, then `y` to write): the managed file stays the override, and the output lists the unmerged engine change.
6. No terminal and no `--yes`: nothing is written, the bases included (snapshot before and after), and exit FAILURE.
7. `dry_run`: nothing written, exit SUCCESS.
8. A second run after an accepted merge changes nothing, and no merge question is asked.
9. An override without the header (replace) behaves as before: no merge block and no merge question.

Rules: AGENT.md "Tests". Answers go through `TtyProbe(answers=...)`, one line per question in the order the interface gives. Do not change the existing tests, `helpers.py` or `conftest.py`. Only the names pinned in the interface and not written yet may fail at collection: report them.

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.upgrade`, the existing `class Upgrade(LifecycleFlow)`. Its constructor `Upgrade(roots, engine_version, scope=None, dry_run=False, assume_yes=False, toolset=None, console=None, logger=None)` and `upgrade() -> ExitCode` are unchanged.

New ClassVars:
- `MERGE_QUESTION: ClassVar[str] = "Merge the engine's changes into {path}?"`
- `OVERLAP_QUESTION: ClassVar[str] = "Line {line} of {path}: keep your text or take the engine's?"`
- `OVERLAP_KEPT: ClassVar[str] = "Kept your text where the engine's change overlaps it: {path}."`

Behaviour of each scope:
1. `files, overrides = ScopeRender(...).render(config, scope)`, `raw = ScopeRender(...).render_raw(config, scope)` and `merges = UpgradeMerge(root).merges(raw)`.
2. Two kinds of merge are never offered:
   - A merge whose path the diff marks DRIFTED.
   - A merge already taken before. Its text resolved with every overlap on the team's side (`ThreeWayMerge().resolve(merge)`) equals the disk bytes decoded as UTF-8. Its content replaces the render's in `files` before `UpgradeDiff.compare`, so the file shows as unchanged.
3. `PreviewScreen(COMMAND, console).display(preview)`, then `MergeScreen(console).display(offered merges)`.
4. With `dry_run`, or with `preview.is_up_to_date` and no offered merge, nothing is written and the scope returns `ExitCode.SUCCESS`.
5. Without `assume_yes`, the questions come in this order:
   - The existing per-file REPLACE_QUESTION of drifted files first.
   - Then, for each offered merge in path order, `ConfirmPrompt(console, MERGE_QUESTION.format(path=merge.path), YES_OPTION, default=False).ask()`.
   - On YES, for each overlap in order: `MergeScreen.display_overlap(merge, hunk)`, then `ChoicePrompt(console, OVERLAP_QUESTION.format(line=hunk.start_line, path=merge.path), YES_OPTION, [OverlapChoice.TEAM.value, OverlapChoice.ENGINE.value], default=OverlapChoice.TEAM.value).ask()`, whose answer is `"team"` or `"engine"`.
   - On NO or UNATTENDED: `MergeScreen.display_unmerged(merge)`, and the file stays the override.
   - Then the existing WRITE_QUESTION. Its UNATTENDED, NO and YES outcomes are unchanged.
6. With `assume_yes`, every offered merge is taken with every overlap on the team's side. Each file with an overlap is named with `console.line(LineKind.WARNING, OVERLAP_KEPT.format(path=merge.path))`.
7. On writing:
   - The resolved text of each accepted merge (UTF-8 bytes) replaces the render's content in the batch given to `Generation.generate`. It is written even when the preview marks the file unchanged.
   - Then `UpgradeMerge(root).save_missing_bases(raw)` records the base of each three-way override that has none.
   - The done sentence is unchanged when no merge is written, and ends with `" Merged: {n}."` when n merges are written.
8. The exit code is FAILURE in three cases, SUCCESS otherwise:
   - A drifted file is skipped (as before).
   - Nothing is written for lack of a terminal (as before).
   - `assume_yes` kept the team's text at an overlap.
   - A declined write stays SUCCESS, with nothing written.

Guarantees:
- The override file under `.hscaffold/overrides/` is byte-identical after any run.
- With no three-way override, every existing test of `tests/lifecycle` passes unchanged.
- Nothing is written, bases included, without the write confirmation or `--yes`.

Names it uses, pinned by other tasks:
- `hscaffold.module.lifecycle.upgrade.merge.merge.UpgradeMerge(scope_root)` with `merges(raw: Mapping[str, str]) -> List[FileMerge]` and `save_missing_bases(raw) -> List[str]`.
- `ScopeRender.render_raw(config, chosen=None) -> Dict[str, str]`.
- `hscaffold.module.lifecycle.preview.merge.MergeScreen(console)` with `display(Sequence[FileMerge])`, `display_overlap(merge, hunk)` and `display_unmerged(merge)`, and its constants:
  - `TITLE = "Merged three ways"`
  - `MERGED_LINE = "merged  {path}  line {line}: the engine's change kept with yours"`
  - `OVERLAP_LINE = "overlap  {path}  line {line}: keep your text (recommended), or take the engine's"`
  - `UNMERGED_LINE = "unmerged  {path}  line {line}: the engine's change was not merged"`
  - `TEAM_SIDE = "Your text, line {line}:"`
  - `ENGINE_SIDE = "The engine's text, line {line}:"`
- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().resolve(merge, choices: Sequence[OverlapChoice] = ()) -> str`.
- `hscaffold.model.managed.merge.enums.OverlapChoice` (`ENGINE = "engine"`, `TEAM = "team"`).
- `hscaffold.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices, default=None)`.
- `FileMerge` with `path`, `hunks`, `overlaps`, `has_overlap` and `engine_changes`. `MergeHunk` with `start_line`, `team_lines` and `engine_lines`.
- The three-way override is the file `.hscaffold/overrides/<path>`: its first line is `"<!-- hscaffold-override: three-way -->"` for a `.md` target, and the rest is the team's whole file.
- The base is the file `.hscaffold/bases/<path>`.

### <a id="k08"></a>K08: Merge models and the three-way override mode

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K10](#k10), [K11](#k11), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/managed/override/enums.py`
- `src/hscaffold/model/managed/merge/__init__.py`
- `src/hscaffold/model/managed/merge/enums.py`
- `src/hscaffold/model/managed/merge/merge.py`
- `src/hscaffold/model/managed/merge/exception/__init__.py`
- `src/hscaffold/model/managed/merge/exception/file_merge_exceptions.py`
- `src/hscaffold/model/managed/merge/hunk/__init__.py`
- `src/hscaffold/model/managed/merge/hunk/hunk.py`
- `src/hscaffold/model/managed/merge/hunk/exception/__init__.py`
- `src/hscaffold/model/managed/merge/hunk/exception/merge_hunk_exceptions.py`

**Done when:** `uv run pytest tests/model/managed/merge tests/model/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/model/managed tests/model/managed` report nothing.

**Brief:**

Write the Pydantic models of the three-way merge in `src/hscaffold/model/managed/merge/`, and add `OverrideMode.THREE_WAY = "three-way"`, so that the tests K01 wrote pass.

Specifications applied:
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): the opt-in `merge: three-way` is Proposed. It is taken as the mode `three-way` of E-F3-02.
- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- Repository layout (docs/specs/03-technical/repository-layout.md).

Rules (AGENT.md "Pydantic models", "Exceptions" and "Data and enums", and the Harness-Scaffold section at its top):
- Pydantic models only, never dataclasses. No `@classmethod`.
- Every field has a `Field(description=...)` and a `validate_<field>` with `mode="before"` that raises its own exception. `None` becomes the default. A bool is rejected for `start_line`. Use `extra="forbid"`, `frozen=True` and `validate_default=True`.
- `model/` imports only `hscaffold.model` and `hscaffold.exception`, and never logs.
- Grouped exception files with the base first, sorted by name. The `exception/__init__.py` files re-export them in a sorted `__all__`.
- Enums in `enums.py`, with `@unique`, sorted by name, kebab-case values and members listed under `Attributes:`.
- Google docstrings everywhere, the two method banners, no `|` unions, `List` from `typing`, British English.

Use `src/hscaffold/model/managed/override/override.py` and its `exception/` as the model to follow. Also add THREE_WAY to the `Attributes:` of `OverrideMode`. `Override.validate_mode` already accepts any member, so leave `override.py` untouched.

The tests are K01's: `tests/model/managed/merge/` and `tests/model/managed/override/test_enums.py`. Change no test. A test that contradicts the interface is reported in `blocked_by`.

Interface (the tests and the code meet on it): Module `hscaffold.model.managed.override.enums` (changed, src/hscaffold/model/managed/override/enums.py):
- `@unique class OverrideMode(StrEnum)`: `EXTEND = "extend"`, `REPLACE = "replace"`, `THREE_WAY = "three-way"` (members in name order; `Attributes:` lists THREE_WAY: the override is the team's whole file, merged three ways with the engine's new render at upgrade). `OverrideFormat` is unchanged.

Module `hscaffold.model.managed.merge.enums` (new, src/hscaffold/model/managed/merge/enums.py), its enums in name order:
- `@unique class MergeHunkKind(StrEnum)`: `MERGED = "merged"` (one side changed, or both made the same change), `OVERLAP = "overlap"` (both sides changed the same lines differently).
- `@unique class OverlapChoice(StrEnum)`: `ENGINE = "engine"` (take the engine's text), `TEAM = "team"` (keep the team's text, the recommended one).

Module `hscaffold.model.managed.merge.hunk.hunk` (new): `class MergeHunk(BaseModel)` with `model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)`:
- `START_LINE_MIN: ClassVar[int] = 1`
- `kind: MergeHunkKind`: required, a member or its value.
- `start_line: int`: required. It is the 1-based line of the base where the hunk starts, or `len(base lines) + 1` for an insertion at the end. It must be an int >= `START_LINE_MIN`, and a bool is refused.
- `base_lines: List[str] = []`, `team_lines: List[str] = []`, `engine_lines: List[str] = []`: each line keeps its `"\n"`, `None` becomes `[]`, and only a list of strings is accepted.
- `@property kept_lines -> List[str]`:
  - MERGED: `team_lines` when they differ from `base_lines`, else `engine_lines`.
  - OVERLAP: `team_lines`.
- `@property is_engine_change -> bool`: `engine_lines != base_lines`.
- Raises exceptions from the package `hscaffold.model.managed.merge.hunk.exception`:
  - They are in the file `merge_hunk_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.
  - `SEInvalidMergeHunkException(SEInvalidModelException)` comes first.
  - Then `SEMergeHunkInvalidBaseLines`, `SEMergeHunkInvalidEngineLines`, `SEMergeHunkInvalidKind`, `SEMergeHunkInvalidStartLine` and `SEMergeHunkInvalidTeamLines`, each a subclass of `SEInvalidMergeHunkException`, raised by the validator of its field.

Module `hscaffold.model.managed.merge.merge` (new): `class FileMerge(BaseModel)` with the same `model_config`:
- `path: str`: required. It is stripped and a `\\` is read as `/`. It must be non-empty and relative, with no drive and no `..` segment.
- Three texts, where `None` becomes `""` and a non-string is refused:
  - `base_text: str = ""`: the engine's previous render.
  - `team_text: str = ""`: the override's text.
  - `engine_text: str = ""`: the engine's new render.
- `hunks: List[MergeHunk] = []`: `MergeHunk` items or dicts validated as one. `None` becomes `[]`. They are sorted by `start_line`.
- `@property merged_hunks -> List[MergeHunk]` (kind MERGED, in order), `@property overlaps -> List[MergeHunk]` (kind OVERLAP, in order), `@property has_overlap -> bool`, `@property engine_changes -> List[MergeHunk]` (the hunks whose `is_engine_change`).
- Raises exceptions from the package `hscaffold.model.managed.merge.exception`:
  - They are in the file `file_merge_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.
  - `SEInvalidFileMergeException(SEInvalidModelException)` comes first.
  - Then `SEFileMergeInvalidBaseText`, `SEFileMergeInvalidEngineText`, `SEFileMergeInvalidHunks`, `SEFileMergeInvalidPath` and `SEFileMergeInvalidTeamText`.

Model exceptions are built like the existing ones, as in `SEFileMergeInvalidPath(f"Invalid path: {value!r}.", "Must be ...")`. `SEInvalidModelException` comes from `hscaffold.exception`. The models never log.

### <a id="k09"></a>K09: The pure three-way merge, its base folder and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K03](#k03), [K08](#k08) | [K12](#k12), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/three/__init__.py`
- `src/hscaffold/managed/three/way/__init__.py`
- `src/hscaffold/managed/three/way/merge/__init__.py`
- `src/hscaffold/managed/three/way/merge/merge.py`
- `src/hscaffold/managed/three/way/merge/exception/__init__.py`
- `src/hscaffold/managed/three/way/merge/exception/merge_errors.py`
- `src/hscaffold/managed/three/way/merge/base/__init__.py`
- `src/hscaffold/managed/three/way/merge/base/folder.py`

**Done when:** `uv run pytest tests/managed/three/way/merge -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/managed tests/managed` report nothing.

**Brief:**

Build the package `src/hscaffold/managed/three/way/merge/`. It holds three things:
- `ThreeWayMerge`: the pure line-based merge of the engine's previous render, the team's override and the engine's new render, built on `difflib`.
- `MergeBaseFolder`: it reads and writes the bases in `.hscaffold/bases/`.
- The error family `SEMergeError`.

The tests K02 and K03 wrote must pass.

Specifications applied:
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1, 2 and 5, and the measure (overrides changed by a merge: 0, overlaps resolved without an answer: 0).
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).
- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).
- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- Repository layout (docs/specs/03-technical/repository-layout.md): `managed/` holds the templates, the rendering, the manifest, the overrides and the drift.

Follow `src/hscaffold/managed/override/folder.py`, its path checks and its errors, as the model for `MergeBaseFolder`. Follow `src/hscaffold/managed/override/exception/` for the error package.

Rules (AGENT.md):
- One class per file, the two banners, async after sync.
- Each class stores its own logger, taken as its last argument.
- Lazy logs. Log at ERROR before each raise. No content is logged, only paths and counts.
- Messages follow the `exception-and-log-messages` skill.
- `encoding`-safe byte reads and writes.
- No module-level code. Constants are ClassVars.
- No `|` unions, no `Any`, Google docstrings, British English.
- Everything must run on Linux, macOS and Windows: use `pathlib` paths and `\n` normalisation.

Change no test. A test that contradicts the interface is reported in `blocked_by`.

Interface (the tests and the code meet on it): Models used, built by the models task (read only here):
- `hscaffold.model.managed.merge.enums`: `MergeHunkKind` (`MERGED = "merged"`, `OVERLAP = "overlap"`) and `OverlapChoice` (`ENGINE = "engine"`, `TEAM = "team"`).
- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk`, a frozen Pydantic model:
  - Fields: `kind: MergeHunkKind`; `start_line: int` >= 1, the 1-based line of the base where the hunk starts (`len(base lines) + 1` for an insertion at the end); `base_lines`, `team_lines`, `engine_lines: List[str]`, each line with its `\n`.
  - `kept_lines -> List[str]`: MERGED gives `team_lines` when they differ from `base_lines`, else `engine_lines`. OVERLAP gives `team_lines`.
  - `is_engine_change -> bool`.
- `hscaffold.model.managed.merge.merge.FileMerge`, a frozen Pydantic model:
  - Fields: `path: str`; `base_text`, `team_text`, `engine_text: str`; `hunks: List[MergeHunk]`, sorted by `start_line`.
  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.

Package `hscaffold.managed.three.way.merge.exception`:
- The file is src/hscaffold/managed/three/way/merge/exception/merge_errors.py. `__init__.py` re-exports the four in a sorted `__all__`.
- `class SEMergeError(SEError)`: base class for every error raised while merging an overridden file three ways or keeping its base.
- `class SEMergeBaseUnreadable(SEMergeError)`: a base leaves its folder, cannot be read or is not UTF-8.
- `class SEMergeBaseUnwritable(SEMergeError)`: a base leaves its folder or cannot be written.
- `class SEMergeChoicesInvalid(SEMergeError)`: more overlap choices than overlaps.
- Built like `SEOverrideInvalid`: `SEMergeBaseUnreadable(cause: str, action: str)`, with `error.cause` holding the cause. `SEError` comes from `hscaffold.exception`.

Module `hscaffold.managed.three.way.merge.merge`: `class ThreeWayMerge`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge`:
  - Normalises `\r\n` and `\r` to `\n` and strips a leading BOM in the three texts, and stores the normalised texts in `base_text`, `team_text` and `engine_text`.
  - Compares base to team and base to engine line by line (`difflib.SequenceMatcher` on lines kept with their ends).
  - A region where only one side changed, or where both made the identical change, is one MERGED hunk.
  - A region where both sides changed differently and their base ranges overlap or touch (the same insertion point included) is one OVERLAP hunk.
  - Every region where a side differs from the base is a hunk, sorted by `start_line`.
  - Pure: no disk access, and the same inputs give an equal `FileMerge`.
- `def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str`:
  - Rebuilds the text from `base_text`. Every MERGED hunk is replaced by its `kept_lines`.
  - The n-th OVERLAP hunk is replaced by `team_lines` when `choices[n]` is TEAM or is missing, and by `engine_lines` when it is ENGINE.
  - With no hunk it returns `team_text`.
  - Raises `SEMergeChoicesInvalid` when `len(choices) > len(merge.overlaps)`.
- `def unmerged(self, merge: FileMerge) -> List[MergeHunk]`: returns `merge.engine_changes`, the engine's changes a declined merge loses.
- Guarantees:
  - When no hunk overlaps, `resolve(merge)` holds the team's and the engine's changes.
  - Team == base gives `resolve(...) == engine`, and engine == base gives `resolve(...) == team`.
  - No content is logged, only paths and counts.

Module `hscaffold.managed.three.way.merge.base.folder`: `class MergeBaseFolder`
- `DEFAULT_FOLDER: ClassVar[str] = ".hscaffold/bases"`. Attributes: `root: Path`, `path: Path` (`root / (folder or DEFAULT_FOLDER)`) and `logger: Logger`.
- `def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None`
- `def read(self, target: str) -> Optional[str]`:
  - A `\\` in the target is read as `/`. Returns `None` when no base file exists, else the UTF-8 text with a leading BOM stripped.
  - Raises `SEMergeBaseUnreadable` when the target is absolute, holds a `..` segment, resolves outside the folder, or the file cannot be read or is not UTF-8.
- `def save(self, target: str, text: str) -> None`:
  - Writes `text.encode("utf-8")` at `path / target`, creating the parent folders. No BOM is written, and the line ends stay as given.
  - Raises `SEMergeBaseUnwritable` when the target leaves the folder or the file cannot be written.
- It never touches `.hscaffold/overrides/`, and logs paths only.

### <a id="k10"></a>K10: Parse the three-way override header

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K08](#k08) | [K12](#k12), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/override/merge/merge.py`

**Done when:** `uv run pytest tests/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/managed/override` report nothing.

**Brief:**

Teach `OverrideMerge` the opt-in header `hscaffold-override: three-way`. `parse` returns an override of mode THREE_WAY, and `merge_override` renders it as a REPLACE override, so that the managed file stays the override until the person confirms a merge. The tests K04 wrote must pass, and every existing test of `tests/managed/override/` must pass unchanged.

Specifications applied:
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 and 6.
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).
- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).
- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Share the comment wrapping between `header` and `three_way_header` through a private helper. Add the THREE_WAY case to the `match override.mode` of `merge_override`. Update the class docstring's `Attributes:` with the new ClassVar.

Rules: AGENT.md (banners, docstrings, lazy logs, `match`/`case` on enums, no `|` unions, British English). Change no test.

Interface (the tests and the code meet on it): Model, changed by the models task: `hscaffold.model.managed.override.enums.OverrideMode` gains `THREE_WAY = "three-way"` beside `EXTEND = "extend"` and `REPLACE = "replace"`. `hscaffold.model.managed.override.override.Override(path, mode, content)` is otherwise unchanged.

Module `hscaffold.managed.override.merge.merge`, the existing `class OverrideMerge`, changed:
- `THREE_WAY_TEXT: ClassVar[str] = "hscaffold-override: three-way"`
- `def three_way_header(self, path: str) -> str`: wrapped in a comment as `header()` does:
  - `"<!-- hscaffold-override: three-way -->"` for `.md`, `.markdown`, `.html` and `.xml`.
  - `"// hscaffold-override: three-way"` for `.json`, `.jsonc`, `.js` and `.ts`.
  - `"# hscaffold-override: three-way"` otherwise.
  - No line end.
- `def parse(self, path: str, text: str) -> Override`: unchanged for every other text.
  - After the BOM is stripped and the line ends are normalised to `\n`, a first line whose `rstrip()` equals `three_way_header(path)` gives `Override(path=path, mode=OverrideMode.THREE_WAY, content=<the text after the first line, "" when none>)`.
  - Raises `SEOverrideInvalid` as before.
- `def merge_override(self, generated: str, override: Override) -> str`: a THREE_WAY override returns `override.content` exactly as REPLACE does.
  - JSON and YAML content is checked, and `SEOverrideInvalid` is raised when it is invalid.
  - The managed file stays the override until the person confirms a merge.
- Unchanged: `HEADER_TEXT = "hscaffold-override: extend"`, `header(path)` and `target_format(path)`.
- `SEOverrideInvalid` comes from `hscaffold.managed.override.exception`.

### <a id="k11"></a>K11: The merge block of the upgrade preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K08](#k08) | [K13](#k13), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/preview/merge.py`

**Done when:** `uv run pytest tests/lifecycle/preview -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/module/lifecycle/preview tests/lifecycle/preview` report nothing.

**Brief:**

Write `MergeScreen` in `src/hscaffold/module/lifecycle/preview/merge.py`. It is the "Merged three ways" block of the upgrade preview: each merged file with its merged and its overlapping hunks, both sides of an overlap with the team's text first, and the engine's changes a declined merge leaves out. The tests K05 wrote must pass.

Specifications applied:
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 2 and 3.
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).
- REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md).
- UC-F3-01 A8 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).
- The mock-up of S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).

Follow `src/hscaffold/module/lifecycle/preview/screen.py` (`PreviewScreen`): print only through the console, and leave `PreviewScreen` unchanged.

Rules: AGENT.md (one class per file, banners, docstrings with every attribute, lazy logs at DEBUG and INFO, no content in logs, no `|` unions, British English). Change no test.

Interface (the tests and the code meet on it): Models used, built by the models task (read only here):
- `hscaffold.model.managed.merge.enums.MergeHunkKind`: `MERGED = "merged"`, `OVERLAP = "overlap"`.
- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk(kind: MergeHunkKind, start_line: int, base_lines: List[str] = [], team_lines: List[str] = [], engine_lines: List[str] = [])`:
  - A frozen model. `start_line` is the 1-based line in the base, and each line keeps its `\n`.
  - Properties: `kept_lines -> List[str]` and `is_engine_change -> bool` (`engine_lines != base_lines`).
- `hscaffold.model.managed.merge.merge.FileMerge(path: str, base_text: str = "", team_text: str = "", engine_text: str = "", hunks: List[MergeHunk] = [])`:
  - A frozen model, with its hunks sorted by `start_line`.
  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.

Module `hscaffold.module.lifecycle.preview.merge`: `class MergeScreen(TerminalView[Sequence[FileMerge]])`, with `TerminalView` from `hscaffold.terminal.view.view`:
- `TITLE: ClassVar[str] = "Merged three ways"`
- `MERGED_LINE: ClassVar[str] = "merged  {path}  line {line}: the engine's change kept with yours"`
- `OVERLAP_LINE: ClassVar[str] = "overlap  {path}  line {line}: keep your text (recommended), or take the engine's"`
- `UNMERGED_LINE: ClassVar[str] = "unmerged  {path}  line {line}: the engine's change was not merged"`
- `TEAM_SIDE: ClassVar[str] = "Your text, line {line}:"`
- `ENGINE_SIDE: ClassVar[str] = "The engine's text, line {line}:"`
- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`: `super().__init__(console)`, and it stores its own logger.
- `def display(self, shown: Sequence[FileMerge]) -> None`:
  - Prints nothing for an empty sequence.
  - Otherwise prints `console.text(TITLE)`. Then, for each `FileMerge` in order and each of its hunks in `start_line` order, it prints:
    - `console.line(LineKind.RUNNING, MERGED_LINE.format(path=merge.path, line=hunk.start_line))` for a MERGED hunk whose `is_engine_change` is True. A team-only hunk is the override and is not printed.
    - `console.line(LineKind.WARNING, OVERLAP_LINE.format(...))` for an OVERLAP hunk.
- `def display_overlap(self, merge: FileMerge, hunk: MergeHunk) -> None`:
  - Prints `console.text(TEAM_SIDE.format(line=hunk.start_line))`, then each of `hunk.team_lines` with its `\n` stripped through `console.text`.
  - Then prints `console.text(ENGINE_SIDE.format(line=hunk.start_line))` and each of `hunk.engine_lines` the same way.
- `def display_unmerged(self, merge: FileMerge) -> None`: prints `console.line(LineKind.INFORMATION, UNMERGED_LINE.format(path=merge.path, line=hunk.start_line))` for each hunk of `merge.engine_changes`.
- Logs counts and paths, never the content of a line.

`LineKind` comes from `hscaffold.terminal.theme.enums`, and `TerminalConsole` from `hscaffold.terminal.console.console`.

### <a id="k15"></a>K15: README of model/managed/ with the merge models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/managed/README.md`
- `src/hscaffold/model/managed/.graphify/graph.svg`
- `src/hscaffold/model/managed/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/managed` prints nothing.

**Brief:**

Update `src/hscaffold/model/managed/README.md` for the new models of `merge/` and the new override mode `three-way`, then redraw its graph (TKT-29).

The models to describe:
- `FileMerge` and `MergeHunk`, with the exceptions of each.
- The enums `MergeHunkKind` and `OverlapChoice`.
- `OverrideMode.THREE_WAY`.

Add them to the layout table and the Mermaid diagram.

Specifications to link:
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)
- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)

Write them as relative links from the README.

Use the `readme` skill for the shape. Redraw with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/managed`. Write plain British English. Do not touch the container README `src/hscaffold/model/README.md`.

### <a id="k12"></a>K12: The upgrade's merge step and the raw render

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K09](#k09), [K10](#k10) | [K13](#k13), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/upgrade/merge/__init__.py`
- `src/hscaffold/module/lifecycle/upgrade/merge/merge.py`
- `src/hscaffold/module/lifecycle/upgrade/scope_render.py`

**Done when:** `uv run pytest tests/lifecycle/upgrade -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/module/lifecycle/upgrade tests/lifecycle/upgrade` report nothing.

**Brief:**

Write two things:
- `UpgradeMerge` in `src/hscaffold/module/lifecycle/upgrade/merge/merge.py`: it finds the three-way overrides of a scope, merges each with its base and the engine's new render, and records the bases that are missing.
- `ScopeRender.render_raw`: the render of a scope before any override is merged.

The tests K06 wrote must pass, and every existing test of `tests/lifecycle/upgrade/` must pass unchanged.

Specifications applied:
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1, 5 and 6, and the measure.
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).
- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).
- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).
- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

In `scope_render.py`, `render` and `render_raw` share the rendering loop through a private helper. Keep `render`'s result byte for byte.

Rules: AGENT.md:
- Each class stores its own logger, last argument.
- `src/` never passes a logger when it creates a class.
- WARNING for a skipped override or base, ERROR before a raise.
- No content logged.
- `match`/`case` on `OverrideMode`.
- Banners, docstrings, no `|` unions, British English.

Change no test.

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.scope_render`, the existing `class ScopeRender`, with one new public method:
- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`:
  - Returns the rendered text of every managed file of the scope, keyed by its path, before any override is merged. The paths are the same as those of `render()`.
  - It writes nothing.
- `render(config, chosen) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]` keeps its signature and its result.

Module `hscaffold.module.lifecycle.upgrade.merge.merge`: `class UpgradeMerge`
- Attributes: `scope_root: Path`, `overrides: OverrideFolder`, `bases: MergeBaseFolder`, `merge: ThreeWayMerge` and `logger: Logger`.
- `def __init__(self, scope_root: Path, overrides: Optional[OverrideFolder] = None, bases: Optional[MergeBaseFolder] = None, merge: Optional[ThreeWayMerge] = None, logger: Optional[Logger] = None) -> None`: the defaults are `OverrideFolder(scope_root)`, `MergeBaseFolder(scope_root)` and `ThreeWayMerge()`.
- `def merges(self, raw: Mapping[str, str]) -> List[FileMerge]`:
  - For each path of `raw`, sorted, it reads the override with `overrides.read(path)`.
  - It keeps the path only when the override's mode is `OverrideMode.THREE_WAY`, `bases.read(path)` returns a base, and that base, line ends normalised to `\n`, differs from `raw[path]` normalised the same way.
  - For a kept path it returns `merge.merge(path, base, override.content, raw[path])`.
  - `SEOverrideInvalid` or `SEMergeBaseUnreadable` skips the path with a WARNING log, and the file stays the override.
  - It only reads.
- `def save_missing_bases(self, raw: Mapping[str, str]) -> List[str]`:
  - For each path of `raw`, sorted, whose override is THREE_WAY and has no base yet, it calls `bases.save(path, raw[path])`.
  - Returns the saved paths, sorted.
  - It never rewrites an existing base, and never writes the overrides folder.
  - Raises `SEMergeBaseUnwritable`.

Names it uses, pinned by other tasks:
- `hscaffold.managed.override.folder.OverrideFolder(root).read(target) -> Optional[Override]` raises `SEOverrideInvalid`, from `hscaffold.managed.override.exception`. Its folder is `.hscaffold/overrides`.
- A three-way override file's first line is the header:
  - `"<!-- hscaffold-override: three-way -->"` for a `.md` target.
  - `"// hscaffold-override: three-way"` for `.json` and `.js`.
  - `"# hscaffold-override: three-way"` otherwise.
  - The rest of the file is the team's whole file, which `Override.content` holds.
- `hscaffold.model.managed.override.enums.OverrideMode.THREE_WAY = "three-way"`.
- `hscaffold.managed.three.way.merge.base.folder.MergeBaseFolder(root)`:
  - `DEFAULT_FOLDER = ".hscaffold/bases"`.
  - `read(target) -> Optional[str]` raises `SEMergeBaseUnreadable`, and `save(target, text) -> None` raises `SEMergeBaseUnwritable`. Both come from `hscaffold.managed.three.way.merge.exception`.
- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().merge(path, base, team, engine) -> FileMerge`.
- `hscaffold.model.managed.merge.merge.FileMerge`:
  - Fields: `path`, `base_text`, `team_text`, `engine_text` and `hunks`. The texts are normalised to `\n`.
  - Properties: `merged_hunks`, `overlaps`, `has_overlap` and `engine_changes`. UpgradeMerge lives in its own folder, upgrade/merge/merge.py, so that it does not sit beside UpgradeDiff (one-class-per-entity); diff.py and UpgradeDiff are not changed by this ticket.

### <a id="k14"></a>K14: README of managed/ with the three-way merge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/README.md`
- `src/hscaffold/managed/.graphify/graph.svg`
- `src/hscaffold/managed/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.

**Brief:**

Update `src/hscaffold/managed/README.md` for the new package `three/way/merge/` and for the three-way override header of `override/merge/`, then redraw its graph (TKT-29).

What the README must cover:
- The three-way merge of an overridden managed file.
- What the base is and where it is kept (`.hscaffold/bases/<path>`).
- How an override opts in: the first line `<!-- hscaffold-override: three-way -->` for Markdown, `// ...` for JSON and JS, `# ...` otherwise.
- That an overlap is never resolved silently.
- That the override file is never written.

Add the new folders to the layout table and the Mermaid diagram.

Specifications to link:
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)
- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)
- Repository layout (docs/specs/03-technical/repository-layout.md)

Write them as relative links from the README.

Use the `readme` skill (`.claude/skills/readme/`) for the shape. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed`. Write plain British English, with no em dash. Do not touch the container READMEs (`src/hscaffold/README.md`).

### <a id="k13"></a>K13: The upgrade flow merges three-way overrides

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K11](#k11), [K12](#k12) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/upgrade/upgrade.py`

**Done when:** `uv run pytest tests/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/module/lifecycle tests/lifecycle` report nothing.

**Brief:**

Wire the three-way merge into `Upgrade._upgrade_scope` and `_apply`. The flow must:
- Show the merge block after the preview.
- Ask per file, then per overlap, with the team's text first and recommended.
- With `--yes`, keep the team's text at an overlap, name the file and exit 1.
- On decline or with no terminal, list the unmerged engine changes and write nothing without approval.
- Record missing bases only with a confirmed write.
- Never write the override file.

The tests K07 wrote must pass, and every existing test of `tests/lifecycle/` must pass unchanged.

Specifications applied:
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): its examples table. With `--yes`, the BR-F3-10 row is taken.
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 to 6.
- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).
- UC-F3-01 A8 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).
- UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md).
- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md): the manifest hash is that of the written merged text, through `Generation`.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Keep the method small: split it into private helpers under "Internal Helpers Methods" (offered merges, questions, resolution). Update the class docstring's `Attributes:` with the new ClassVars.

Rules: AGENT.md:
- `match`/`case` on `ConfirmAnswer`.
- Lazy logs, no content logged.
- No logger passed when creating `UpgradeMerge`, `MergeScreen`, `ThreeWayMerge` or prompts.
- Banners, docstrings with `Raises:` (add `SEMergeBaseUnwritable` where `_apply` may raise it).
- No `|` unions, British English.

Change no test.

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.upgrade`, the existing `class Upgrade(LifecycleFlow)`. Its constructor `Upgrade(roots, engine_version, scope=None, dry_run=False, assume_yes=False, toolset=None, console=None, logger=None)` and `upgrade() -> ExitCode` are unchanged.

New ClassVars:
- `MERGE_QUESTION: ClassVar[str] = "Merge the engine's changes into {path}?"`
- `OVERLAP_QUESTION: ClassVar[str] = "Line {line} of {path}: keep your text or take the engine's?"`
- `OVERLAP_KEPT: ClassVar[str] = "Kept your text where the engine's change overlaps it: {path}."`

Behaviour of each scope:
1. `files, overrides = ScopeRender(...).render(config, scope)`, `raw = ScopeRender(...).render_raw(config, scope)` and `merges = UpgradeMerge(root).merges(raw)`.
2. Two kinds of merge are never offered:
   - A merge whose path the diff marks DRIFTED.
   - A merge already taken before. Its text resolved with every overlap on the team's side (`ThreeWayMerge().resolve(merge)`) equals the disk bytes decoded as UTF-8. Its content replaces the render's in `files` before `UpgradeDiff.compare`, so the file shows as unchanged.
3. `PreviewScreen(COMMAND, console).display(preview)`, then `MergeScreen(console).display(offered merges)`.
4. With `dry_run`, or with `preview.is_up_to_date` and no offered merge, nothing is written and the scope returns `ExitCode.SUCCESS`.
5. Without `assume_yes`, the questions come in this order:
   - The existing per-file REPLACE_QUESTION of drifted files first.
   - Then, for each offered merge in path order, `ConfirmPrompt(console, MERGE_QUESTION.format(path=merge.path), YES_OPTION, default=False).ask()`.
   - On YES, for each overlap in order: `MergeScreen.display_overlap(merge, hunk)`, then `ChoicePrompt(console, OVERLAP_QUESTION.format(line=hunk.start_line, path=merge.path), YES_OPTION, [OverlapChoice.TEAM.value, OverlapChoice.ENGINE.value], default=OverlapChoice.TEAM.value).ask()`, whose answer is `"team"` or `"engine"`.
   - On NO or UNATTENDED: `MergeScreen.display_unmerged(merge)`, and the file stays the override.
   - Then the existing WRITE_QUESTION. Its UNATTENDED, NO and YES outcomes are unchanged.
6. With `assume_yes`, every offered merge is taken with every overlap on the team's side. Each file with an overlap is named with `console.line(LineKind.WARNING, OVERLAP_KEPT.format(path=merge.path))`.
7. On writing:
   - The resolved text of each accepted merge (UTF-8 bytes) replaces the render's content in the batch given to `Generation.generate`. It is written even when the preview marks the file unchanged.
   - Then `UpgradeMerge(root).save_missing_bases(raw)` records the base of each three-way override that has none.
   - The done sentence is unchanged when no merge is written, and ends with `" Merged: {n}."` when n merges are written.
8. The exit code is FAILURE in three cases, SUCCESS otherwise:
   - A drifted file is skipped (as before).
   - Nothing is written for lack of a terminal (as before).
   - `assume_yes` kept the team's text at an overlap.
   - A declined write stays SUCCESS, with nothing written.

Guarantees:
- The override file under `.hscaffold/overrides/` is byte-identical after any run.
- With no three-way override, every existing test of `tests/lifecycle` passes unchanged.
- Nothing is written, bases included, without the write confirmation or `--yes`.

Names it uses, pinned by other tasks:
- `hscaffold.module.lifecycle.upgrade.merge.merge.UpgradeMerge(scope_root)` with `merges(raw: Mapping[str, str]) -> List[FileMerge]` and `save_missing_bases(raw) -> List[str]`.
- `ScopeRender.render_raw(config, chosen=None) -> Dict[str, str]`.
- `hscaffold.module.lifecycle.preview.merge.MergeScreen(console)` with `display(Sequence[FileMerge])`, `display_overlap(merge, hunk)` and `display_unmerged(merge)`, and its constants:
  - `TITLE = "Merged three ways"`
  - `MERGED_LINE = "merged  {path}  line {line}: the engine's change kept with yours"`
  - `OVERLAP_LINE = "overlap  {path}  line {line}: keep your text (recommended), or take the engine's"`
  - `UNMERGED_LINE = "unmerged  {path}  line {line}: the engine's change was not merged"`
  - `TEAM_SIDE = "Your text, line {line}:"`
  - `ENGINE_SIDE = "The engine's text, line {line}:"`
- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().resolve(merge, choices: Sequence[OverlapChoice] = ()) -> str`.
- `hscaffold.model.managed.merge.enums.OverlapChoice` (`ENGINE = "engine"`, `TEAM = "team"`).
- `hscaffold.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices, default=None)`.
- `FileMerge` with `path`, `hunks`, `overlaps`, `has_overlap` and `engine_changes`. `MergeHunk` with `start_line`, `team_lines` and `engine_lines`.
- The three-way override is the file `.hscaffold/overrides/<path>`: its first line is `"<!-- hscaffold-override: three-way -->"` for a `.md` target, and the rest is the team's whole file.
- The base is the file `.hscaffold/bases/<path>`.

### <a id="k16"></a>K16: README of module/lifecycle/ with the merge at upgrade

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/lifecycle/.graphify/graph.svg`
- `src/hscaffold/module/lifecycle/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.

**Brief:**

Update `src/hscaffold/module/lifecycle/README.md` for the three-way merge at upgrade, then redraw its graph (TKT-29).

What the README must cover:
- `UpgradeMerge` and `ScopeRender.render_raw`.
- The "Merged three ways" block of `MergeScreen` in the preview.
- The questions: per file, then per overlap, with "team" recommended.
- `--yes`: the team's text is kept at an overlap, the file is named, and the exit code is 1.
- Decline and no terminal: the unmerged changes are listed and nothing is written.
- The base recorded with the first confirmed write.
- A plain override behaves as before.

Update the Mermaid diagram of the upgrade flow.

Specifications to link:
- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)
- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)
- REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

Write them as relative links from the README.

Use the `readme` skill for the shape. Redraw with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/lifecycle`. Write plain British English. Do not touch the container README `src/hscaffold/module/README.md`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the merge models and of the three-way override mode",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/managed/merge/test_enums.py",
      "tests/model/managed/merge/test_merge.py",
      "tests/model/managed/merge/hunk/test_hunk.py",
      "tests/model/managed/override/test_enums.py"
    ],
    "brief": "Write the tests of the new Pydantic models of the three-way merge, and update the override enums' test for the new mode `three-way`.\n\nSpecifications applied: BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md), E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md, field `mode`), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to write:\n- `tests/model/managed/merge/test_enums.py`: one `TestEnums` class for `MergeHunkKind` and `OverlapChoice`: their values, members sorted by name, kebab-case values, one member per value, StrEnum, an unknown value refused. Follow the shape of `tests/model/managed/override/test_enums.py`.\n- `tests/model/managed/merge/hunk/test_hunk.py`: `TestMergeHunk` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` parametrised on each field with its own exception, `test_rejects_unknown_keys`, `test_round_trip`). Add tests for `kept_lines` (MERGED with a team change, MERGED with an engine change, OVERLAP keeps the team's lines), `is_engine_change`, a `start_line` of 0 and a bool refused with `SEMergeHunkInvalidStartLine`.\n- `tests/model/managed/merge/test_merge.py`: `TestFileMerge` with the same six tests, plus: hunks given out of order come back sorted by `start_line`; a dict hunk is validated; `merged_hunks`, `overlaps`, `has_overlap` and `engine_changes`; a path with `..`, absolute or with a drive is refused with `SEFileMergeInvalidPath`; a backslash is read as `/`.\n- `tests/model/managed/override/test_enums.py` (existing): the modes now hold `THREE_WAY = \"three-way\"` and are three, sorted by name. Keep every other test as it is.\n\nRules: AGENT.md \"Tests\" (one `Test<Subject>` class per file, sentence names, `pytest.raises` with the specific exception, no `__init__.py`, no mocks). Import exceptions from their package (`hscaffold.model.managed.merge.exception`, `hscaffold.model.managed.merge.hunk.exception`). The modules do not exist yet: the only collection error you may leave is the import of the modules pinned in the interface. Report it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.managed.override.enums` (changed, src/hscaffold/model/managed/override/enums.py):\n- `@unique class OverrideMode(StrEnum)`: `EXTEND = \"extend\"`, `REPLACE = \"replace\"`, `THREE_WAY = \"three-way\"` (members in name order; `Attributes:` lists THREE_WAY: the override is the team's whole file, merged three ways with the engine's new render at upgrade). `OverrideFormat` is unchanged.\n\nModule `hscaffold.model.managed.merge.enums` (new, src/hscaffold/model/managed/merge/enums.py), its enums in name order:\n- `@unique class MergeHunkKind(StrEnum)`: `MERGED = \"merged\"` (one side changed, or both made the same change), `OVERLAP = \"overlap\"` (both sides changed the same lines differently).\n- `@unique class OverlapChoice(StrEnum)`: `ENGINE = \"engine\"` (take the engine's text), `TEAM = \"team\"` (keep the team's text, the recommended one).\n\nModule `hscaffold.model.managed.merge.hunk.hunk` (new): `class MergeHunk(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)`:\n- `START_LINE_MIN: ClassVar[int] = 1`\n- `kind: MergeHunkKind`: required, a member or its value.\n- `start_line: int`: required. It is the 1-based line of the base where the hunk starts, or `len(base lines) + 1` for an insertion at the end. It must be an int >= `START_LINE_MIN`, and a bool is refused.\n- `base_lines: List[str] = []`, `team_lines: List[str] = []`, `engine_lines: List[str] = []`: each line keeps its `\"\\n\"`, `None` becomes `[]`, and only a list of strings is accepted.\n- `@property kept_lines -> List[str]`:\n  - MERGED: `team_lines` when they differ from `base_lines`, else `engine_lines`.\n  - OVERLAP: `team_lines`.\n- `@property is_engine_change -> bool`: `engine_lines != base_lines`.\n- Raises exceptions from the package `hscaffold.model.managed.merge.hunk.exception`:\n  - They are in the file `merge_hunk_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.\n  - `SEInvalidMergeHunkException(SEInvalidModelException)` comes first.\n  - Then `SEMergeHunkInvalidBaseLines`, `SEMergeHunkInvalidEngineLines`, `SEMergeHunkInvalidKind`, `SEMergeHunkInvalidStartLine` and `SEMergeHunkInvalidTeamLines`, each a subclass of `SEInvalidMergeHunkException`, raised by the validator of its field.\n\nModule `hscaffold.model.managed.merge.merge` (new): `class FileMerge(BaseModel)` with the same `model_config`:\n- `path: str`: required. It is stripped and a `\\\\` is read as `/`. It must be non-empty and relative, with no drive and no `..` segment.\n- Three texts, where `None` becomes `\"\"` and a non-string is refused:\n  - `base_text: str = \"\"`: the engine's previous render.\n  - `team_text: str = \"\"`: the override's text.\n  - `engine_text: str = \"\"`: the engine's new render.\n- `hunks: List[MergeHunk] = []`: `MergeHunk` items or dicts validated as one. `None` becomes `[]`. They are sorted by `start_line`.\n- `@property merged_hunks -> List[MergeHunk]` (kind MERGED, in order), `@property overlaps -> List[MergeHunk]` (kind OVERLAP, in order), `@property has_overlap -> bool`, `@property engine_changes -> List[MergeHunk]` (the hunks whose `is_engine_change`).\n- Raises exceptions from the package `hscaffold.model.managed.merge.exception`:\n  - They are in the file `file_merge_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.\n  - `SEInvalidFileMergeException(SEInvalidModelException)` comes first.\n  - Then `SEFileMergeInvalidBaseText`, `SEFileMergeInvalidEngineText`, `SEFileMergeInvalidHunks`, `SEFileMergeInvalidPath` and `SEFileMergeInvalidTeamText`.\n\nModel exceptions are built like the existing ones, as in `SEFileMergeInvalidPath(f\"Invalid path: {value!r}.\", \"Must be ...\")`. `SEInvalidModelException` comes from `hscaffold.exception`. The models never log.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/managed/merge tests/model/managed/override/test_enums.py` fails only on the import of the not-yet-written modules pinned in the interface (`hscaffold.model.managed.merge...`). `tests/model/managed/override/test_enums.py` collects.",
    "interface": "Module `hscaffold.model.managed.override.enums` (changed, src/hscaffold/model/managed/override/enums.py):\n- `@unique class OverrideMode(StrEnum)`: `EXTEND = \"extend\"`, `REPLACE = \"replace\"`, `THREE_WAY = \"three-way\"` (members in name order; `Attributes:` lists THREE_WAY: the override is the team's whole file, merged three ways with the engine's new render at upgrade). `OverrideFormat` is unchanged.\n\nModule `hscaffold.model.managed.merge.enums` (new, src/hscaffold/model/managed/merge/enums.py), its enums in name order:\n- `@unique class MergeHunkKind(StrEnum)`: `MERGED = \"merged\"` (one side changed, or both made the same change), `OVERLAP = \"overlap\"` (both sides changed the same lines differently).\n- `@unique class OverlapChoice(StrEnum)`: `ENGINE = \"engine\"` (take the engine's text), `TEAM = \"team\"` (keep the team's text, the recommended one).\n\nModule `hscaffold.model.managed.merge.hunk.hunk` (new): `class MergeHunk(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)`:\n- `START_LINE_MIN: ClassVar[int] = 1`\n- `kind: MergeHunkKind`: required, a member or its value.\n- `start_line: int`: required. It is the 1-based line of the base where the hunk starts, or `len(base lines) + 1` for an insertion at the end. It must be an int >= `START_LINE_MIN`, and a bool is refused.\n- `base_lines: List[str] = []`, `team_lines: List[str] = []`, `engine_lines: List[str] = []`: each line keeps its `\"\\n\"`, `None` becomes `[]`, and only a list of strings is accepted.\n- `@property kept_lines -> List[str]`:\n  - MERGED: `team_lines` when they differ from `base_lines`, else `engine_lines`.\n  - OVERLAP: `team_lines`.\n- `@property is_engine_change -> bool`: `engine_lines != base_lines`.\n- Raises exceptions from the package `hscaffold.model.managed.merge.hunk.exception`:\n  - They are in the file `merge_hunk_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.\n  - `SEInvalidMergeHunkException(SEInvalidModelException)` comes first.\n  - Then `SEMergeHunkInvalidBaseLines`, `SEMergeHunkInvalidEngineLines`, `SEMergeHunkInvalidKind`, `SEMergeHunkInvalidStartLine` and `SEMergeHunkInvalidTeamLines`, each a subclass of `SEInvalidMergeHunkException`, raised by the validator of its field.\n\nModule `hscaffold.model.managed.merge.merge` (new): `class FileMerge(BaseModel)` with the same `model_config`:\n- `path: str`: required. It is stripped and a `\\\\` is read as `/`. It must be non-empty and relative, with no drive and no `..` segment.\n- Three texts, where `None` becomes `\"\"` and a non-string is refused:\n  - `base_text: str = \"\"`: the engine's previous render.\n  - `team_text: str = \"\"`: the override's text.\n  - `engine_text: str = \"\"`: the engine's new render.\n- `hunks: List[MergeHunk] = []`: `MergeHunk` items or dicts validated as one. `None` becomes `[]`. They are sorted by `start_line`.\n- `@property merged_hunks -> List[MergeHunk]` (kind MERGED, in order), `@property overlaps -> List[MergeHunk]` (kind OVERLAP, in order), `@property has_overlap -> bool`, `@property engine_changes -> List[MergeHunk]` (the hunks whose `is_engine_change`).\n- Raises exceptions from the package `hscaffold.model.managed.merge.exception`:\n  - They are in the file `file_merge_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.\n  - `SEInvalidFileMergeException(SEInvalidModelException)` comes first.\n  - Then `SEFileMergeInvalidBaseText`, `SEFileMergeInvalidEngineText`, `SEFileMergeInvalidHunks`, `SEFileMergeInvalidPath` and `SEFileMergeInvalidTeamText`.\n\nModel exceptions are built like the existing ones, as in `SEFileMergeInvalidPath(f\"Invalid path: {value!r}.\", \"Must be ...\")`. `SEInvalidModelException` comes from `hscaffold.exception`. The models never log.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the pure three-way merge and its errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/three/way/merge/test_merge.py",
      "tests/managed/three/way/merge/exception/test_merge_errors.py"
    ],
    "brief": "Write the tests of `ThreeWayMerge`, the pure line-based merge of the engine's previous render (base), the team's override and the engine's new render. Also write the tests of the error family of the package.\n\nSpecifications applied:\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 and 2, the measure, and \"Tests\" on the three systems.\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): the examples table.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md).\n\n`tests/managed/three/way/merge/test_merge.py` holds one `TestThreeWayMerge` class. Cover:\n- The team changed line 3 and the engine changed line 20: two MERGED hunks, no overlap, and `resolve` holds both changes.\n- Both changed line 3 differently: one OVERLAP hunk with both sides.\n  - `resolve` with no choice keeps the team's lines.\n  - `resolve` with `[OverlapChoice.ENGINE]` takes the engine's.\n  - The other regions are merged.\n- Both made the identical change: a MERGED hunk, no overlap.\n- Team == base: `resolve` gives the engine text. Engine == base: `resolve` gives the team text.\n- Edge cases: insertions at the start and at the end, deletions, empty texts.\n- `\\r\\n` and `\\r` inputs and a leading BOM are normalised to `\\n`, and the stored texts are normalised.\n- The same inputs give an equal `FileMerge`.\n- `resolve` with more choices than overlaps raises `SEMergeChoicesInvalid`.\n- `unmerged` returns the engine's changes.\n\n`tests/managed/three/way/merge/exception/test_merge_errors.py` holds one `TestMergeErrors` class. Cover:\n- The hierarchy: `SEMergeError` is an `SEError`, and the three are subclasses of it.\n- `cause` and `action` are kept.\n- The package re-exports a sorted `__all__`.\n- Look at an existing errors test in `tests/managed/override/exception/test_override_errors.py` for the shape.\n\nRules: AGENT.md \"Tests\". Prefer real inputs to mocks. Name the tests as sentences. Only the import of the modules pinned in the interface may fail at collection: report it.\n\nInterface (the tests and the code meet on it): Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums`: `MergeHunkKind` (`MERGED = \"merged\"`, `OVERLAP = \"overlap\"`) and `OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk`, a frozen Pydantic model:\n  - Fields: `kind: MergeHunkKind`; `start_line: int` >= 1, the 1-based line of the base where the hunk starts (`len(base lines) + 1` for an insertion at the end); `base_lines`, `team_lines`, `engine_lines: List[str]`, each line with its `\\n`.\n  - `kept_lines -> List[str]`: MERGED gives `team_lines` when they differ from `base_lines`, else `engine_lines`. OVERLAP gives `team_lines`.\n  - `is_engine_change -> bool`.\n- `hscaffold.model.managed.merge.merge.FileMerge`, a frozen Pydantic model:\n  - Fields: `path: str`; `base_text`, `team_text`, `engine_text: str`; `hunks: List[MergeHunk]`, sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nPackage `hscaffold.managed.three.way.merge.exception`:\n- The file is src/hscaffold/managed/three/way/merge/exception/merge_errors.py. `__init__.py` re-exports the four in a sorted `__all__`.\n- `class SEMergeError(SEError)`: base class for every error raised while merging an overridden file three ways or keeping its base.\n- `class SEMergeBaseUnreadable(SEMergeError)`: a base leaves its folder, cannot be read or is not UTF-8.\n- `class SEMergeBaseUnwritable(SEMergeError)`: a base leaves its folder or cannot be written.\n- `class SEMergeChoicesInvalid(SEMergeError)`: more overlap choices than overlaps.\n- Built like `SEOverrideInvalid`: `SEMergeBaseUnreadable(cause: str, action: str)`, with `error.cause` holding the cause. `SEError` comes from `hscaffold.exception`.\n\nModule `hscaffold.managed.three.way.merge.merge`: `class ThreeWayMerge`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge`:\n  - Normalises `\\r\\n` and `\\r` to `\\n` and strips a leading BOM in the three texts, and stores the normalised texts in `base_text`, `team_text` and `engine_text`.\n  - Compares base to team and base to engine line by line (`difflib.SequenceMatcher` on lines kept with their ends).\n  - A region where only one side changed, or where both made the identical change, is one MERGED hunk.\n  - A region where both sides changed differently and their base ranges overlap or touch (the same insertion point included) is one OVERLAP hunk.\n  - Every region where a side differs from the base is a hunk, sorted by `start_line`.\n  - Pure: no disk access, and the same inputs give an equal `FileMerge`.\n- `def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str`:\n  - Rebuilds the text from `base_text`. Every MERGED hunk is replaced by its `kept_lines`.\n  - The n-th OVERLAP hunk is replaced by `team_lines` when `choices[n]` is TEAM or is missing, and by `engine_lines` when it is ENGINE.\n  - With no hunk it returns `team_text`.\n  - Raises `SEMergeChoicesInvalid` when `len(choices) > len(merge.overlaps)`.\n- `def unmerged(self, merge: FileMerge) -> List[MergeHunk]`: returns `merge.engine_changes`, the engine's changes a declined merge loses.\n- Guarantees:\n  - When no hunk overlaps, `resolve(merge)` holds the team's and the engine's changes.\n  - Team == base gives `resolve(...) == engine`, and engine == base gives `resolve(...) == team`.\n  - No content is logged, only paths and counts.\n\nModule `hscaffold.managed.three.way.merge.base.folder`: `class MergeBaseFolder`\n- `DEFAULT_FOLDER: ClassVar[str] = \".hscaffold/bases\"`. Attributes: `root: Path`, `path: Path` (`root / (folder or DEFAULT_FOLDER)`) and `logger: Logger`.\n- `def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- `def read(self, target: str) -> Optional[str]`:\n  - A `\\\\` in the target is read as `/`. Returns `None` when no base file exists, else the UTF-8 text with a leading BOM stripped.\n  - Raises `SEMergeBaseUnreadable` when the target is absolute, holds a `..` segment, resolves outside the folder, or the file cannot be read or is not UTF-8.\n- `def save(self, target: str, text: str) -> None`:\n  - Writes `text.encode(\"utf-8\")` at `path / target`, creating the parent folders. No BOM is written, and the line ends stay as given.\n  - Raises `SEMergeBaseUnwritable` when the target leaves the folder or the file cannot be written.\n- It never touches `.hscaffold/overrides/`, and logs paths only.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/three/way/merge/test_merge.py tests/managed/three/way/merge/exception/test_merge_errors.py` fails only on the import of the not-yet-written modules pinned in the interface.",
    "interface": "Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums`: `MergeHunkKind` (`MERGED = \"merged\"`, `OVERLAP = \"overlap\"`) and `OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk`, a frozen Pydantic model:\n  - Fields: `kind: MergeHunkKind`; `start_line: int` >= 1, the 1-based line of the base where the hunk starts (`len(base lines) + 1` for an insertion at the end); `base_lines`, `team_lines`, `engine_lines: List[str]`, each line with its `\\n`.\n  - `kept_lines -> List[str]`: MERGED gives `team_lines` when they differ from `base_lines`, else `engine_lines`. OVERLAP gives `team_lines`.\n  - `is_engine_change -> bool`.\n- `hscaffold.model.managed.merge.merge.FileMerge`, a frozen Pydantic model:\n  - Fields: `path: str`; `base_text`, `team_text`, `engine_text: str`; `hunks: List[MergeHunk]`, sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nPackage `hscaffold.managed.three.way.merge.exception`:\n- The file is src/hscaffold/managed/three/way/merge/exception/merge_errors.py. `__init__.py` re-exports the four in a sorted `__all__`.\n- `class SEMergeError(SEError)`: base class for every error raised while merging an overridden file three ways or keeping its base.\n- `class SEMergeBaseUnreadable(SEMergeError)`: a base leaves its folder, cannot be read or is not UTF-8.\n- `class SEMergeBaseUnwritable(SEMergeError)`: a base leaves its folder or cannot be written.\n- `class SEMergeChoicesInvalid(SEMergeError)`: more overlap choices than overlaps.\n- Built like `SEOverrideInvalid`: `SEMergeBaseUnreadable(cause: str, action: str)`, with `error.cause` holding the cause. `SEError` comes from `hscaffold.exception`.\n\nModule `hscaffold.managed.three.way.merge.merge`: `class ThreeWayMerge`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge`:\n  - Normalises `\\r\\n` and `\\r` to `\\n` and strips a leading BOM in the three texts, and stores the normalised texts in `base_text`, `team_text` and `engine_text`.\n  - Compares base to team and base to engine line by line (`difflib.SequenceMatcher` on lines kept with their ends).\n  - A region where only one side changed, or where both made the identical change, is one MERGED hunk.\n  - A region where both sides changed differently and their base ranges overlap or touch (the same insertion point included) is one OVERLAP hunk.\n  - Every region where a side differs from the base is a hunk, sorted by `start_line`.\n  - Pure: no disk access, and the same inputs give an equal `FileMerge`.\n- `def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str`:\n  - Rebuilds the text from `base_text`. Every MERGED hunk is replaced by its `kept_lines`.\n  - The n-th OVERLAP hunk is replaced by `team_lines` when `choices[n]` is TEAM or is missing, and by `engine_lines` when it is ENGINE.\n  - With no hunk it returns `team_text`.\n  - Raises `SEMergeChoicesInvalid` when `len(choices) > len(merge.overlaps)`.\n- `def unmerged(self, merge: FileMerge) -> List[MergeHunk]`: returns `merge.engine_changes`, the engine's changes a declined merge loses.\n- Guarantees:\n  - When no hunk overlaps, `resolve(merge)` holds the team's and the engine's changes.\n  - Team == base gives `resolve(...) == engine`, and engine == base gives `resolve(...) == team`.\n  - No content is logged, only paths and counts.\n\nModule `hscaffold.managed.three.way.merge.base.folder`: `class MergeBaseFolder`\n- `DEFAULT_FOLDER: ClassVar[str] = \".hscaffold/bases\"`. Attributes: `root: Path`, `path: Path` (`root / (folder or DEFAULT_FOLDER)`) and `logger: Logger`.\n- `def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- `def read(self, target: str) -> Optional[str]`:\n  - A `\\\\` in the target is read as `/`. Returns `None` when no base file exists, else the UTF-8 text with a leading BOM stripped.\n  - Raises `SEMergeBaseUnreadable` when the target is absolute, holds a `..` segment, resolves outside the folder, or the file cannot be read or is not UTF-8.\n- `def save(self, target: str, text: str) -> None`:\n  - Writes `text.encode(\"utf-8\")` at `path / target`, creating the parent folders. No BOM is written, and the line ends stay as given.\n  - Raises `SEMergeBaseUnwritable` when the target leaves the folder or the file cannot be written.\n- It never touches `.hscaffold/overrides/`, and logs paths only.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the merge base folder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/three/way/merge/base/test_folder.py"
    ],
    "brief": "Write the tests of `MergeBaseFolder`, the folder `.hscaffold/bases/` where the engine keeps the render each three-way override was made against. That render is the base of the three-way merge (the \"engine's previous render\").\n\nSpecifications applied:\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criterion 5 and the measure.\n- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).\n- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).\n- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).\n\n`tests/managed/three/way/merge/base/test_folder.py` holds one `TestMergeBaseFolder` class, on `tmp_path`. Cover:\n- `read` returns `None` when no base exists.\n- `save` then `read` round-trips UTF-8 text, nested targets included (`.claude/agents/planner.md`), and creates the folders.\n- A BOM is stripped on read. A backslash target is read as `/`.\n- A custom `folder` is used.\n- `..`, absolute and drive targets raise `SEMergeBaseUnreadable` on read and `SEMergeBaseUnwritable` on save.\n- Invalid UTF-8 raises `SEMergeBaseUnreadable`.\n- `save` writes nothing under `.hscaffold/overrides/`: an override file placed there stays byte-identical.\n- The bytes written are `text.encode(\"utf-8\")` exactly.\n\nRules: AGENT.md \"Tests\". No mocks: use real files. A test that needs a read-only file must work on the three systems, or be skipped on the system where it cannot. Only the import of the modules pinned in the interface may fail at collection: report it.\n\nInterface (the tests and the code meet on it): Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums`: `MergeHunkKind` (`MERGED = \"merged\"`, `OVERLAP = \"overlap\"`) and `OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk`, a frozen Pydantic model:\n  - Fields: `kind: MergeHunkKind`; `start_line: int` >= 1, the 1-based line of the base where the hunk starts (`len(base lines) + 1` for an insertion at the end); `base_lines`, `team_lines`, `engine_lines: List[str]`, each line with its `\\n`.\n  - `kept_lines -> List[str]`: MERGED gives `team_lines` when they differ from `base_lines`, else `engine_lines`. OVERLAP gives `team_lines`.\n  - `is_engine_change -> bool`.\n- `hscaffold.model.managed.merge.merge.FileMerge`, a frozen Pydantic model:\n  - Fields: `path: str`; `base_text`, `team_text`, `engine_text: str`; `hunks: List[MergeHunk]`, sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nPackage `hscaffold.managed.three.way.merge.exception`:\n- The file is src/hscaffold/managed/three/way/merge/exception/merge_errors.py. `__init__.py` re-exports the four in a sorted `__all__`.\n- `class SEMergeError(SEError)`: base class for every error raised while merging an overridden file three ways or keeping its base.\n- `class SEMergeBaseUnreadable(SEMergeError)`: a base leaves its folder, cannot be read or is not UTF-8.\n- `class SEMergeBaseUnwritable(SEMergeError)`: a base leaves its folder or cannot be written.\n- `class SEMergeChoicesInvalid(SEMergeError)`: more overlap choices than overlaps.\n- Built like `SEOverrideInvalid`: `SEMergeBaseUnreadable(cause: str, action: str)`, with `error.cause` holding the cause. `SEError` comes from `hscaffold.exception`.\n\nModule `hscaffold.managed.three.way.merge.merge`: `class ThreeWayMerge`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge`:\n  - Normalises `\\r\\n` and `\\r` to `\\n` and strips a leading BOM in the three texts, and stores the normalised texts in `base_text`, `team_text` and `engine_text`.\n  - Compares base to team and base to engine line by line (`difflib.SequenceMatcher` on lines kept with their ends).\n  - A region where only one side changed, or where both made the identical change, is one MERGED hunk.\n  - A region where both sides changed differently and their base ranges overlap or touch (the same insertion point included) is one OVERLAP hunk.\n  - Every region where a side differs from the base is a hunk, sorted by `start_line`.\n  - Pure: no disk access, and the same inputs give an equal `FileMerge`.\n- `def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str`:\n  - Rebuilds the text from `base_text`. Every MERGED hunk is replaced by its `kept_lines`.\n  - The n-th OVERLAP hunk is replaced by `team_lines` when `choices[n]` is TEAM or is missing, and by `engine_lines` when it is ENGINE.\n  - With no hunk it returns `team_text`.\n  - Raises `SEMergeChoicesInvalid` when `len(choices) > len(merge.overlaps)`.\n- `def unmerged(self, merge: FileMerge) -> List[MergeHunk]`: returns `merge.engine_changes`, the engine's changes a declined merge loses.\n- Guarantees:\n  - When no hunk overlaps, `resolve(merge)` holds the team's and the engine's changes.\n  - Team == base gives `resolve(...) == engine`, and engine == base gives `resolve(...) == team`.\n  - No content is logged, only paths and counts.\n\nModule `hscaffold.managed.three.way.merge.base.folder`: `class MergeBaseFolder`\n- `DEFAULT_FOLDER: ClassVar[str] = \".hscaffold/bases\"`. Attributes: `root: Path`, `path: Path` (`root / (folder or DEFAULT_FOLDER)`) and `logger: Logger`.\n- `def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- `def read(self, target: str) -> Optional[str]`:\n  - A `\\\\` in the target is read as `/`. Returns `None` when no base file exists, else the UTF-8 text with a leading BOM stripped.\n  - Raises `SEMergeBaseUnreadable` when the target is absolute, holds a `..` segment, resolves outside the folder, or the file cannot be read or is not UTF-8.\n- `def save(self, target: str, text: str) -> None`:\n  - Writes `text.encode(\"utf-8\")` at `path / target`, creating the parent folders. No BOM is written, and the line ends stay as given.\n  - Raises `SEMergeBaseUnwritable` when the target leaves the folder or the file cannot be written.\n- It never touches `.hscaffold/overrides/`, and logs paths only.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/three/way/merge/base/test_folder.py` fails only on the import of the not-yet-written modules pinned in the interface.",
    "interface": "Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums`: `MergeHunkKind` (`MERGED = \"merged\"`, `OVERLAP = \"overlap\"`) and `OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk`, a frozen Pydantic model:\n  - Fields: `kind: MergeHunkKind`; `start_line: int` >= 1, the 1-based line of the base where the hunk starts (`len(base lines) + 1` for an insertion at the end); `base_lines`, `team_lines`, `engine_lines: List[str]`, each line with its `\\n`.\n  - `kept_lines -> List[str]`: MERGED gives `team_lines` when they differ from `base_lines`, else `engine_lines`. OVERLAP gives `team_lines`.\n  - `is_engine_change -> bool`.\n- `hscaffold.model.managed.merge.merge.FileMerge`, a frozen Pydantic model:\n  - Fields: `path: str`; `base_text`, `team_text`, `engine_text: str`; `hunks: List[MergeHunk]`, sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nPackage `hscaffold.managed.three.way.merge.exception`:\n- The file is src/hscaffold/managed/three/way/merge/exception/merge_errors.py. `__init__.py` re-exports the four in a sorted `__all__`.\n- `class SEMergeError(SEError)`: base class for every error raised while merging an overridden file three ways or keeping its base.\n- `class SEMergeBaseUnreadable(SEMergeError)`: a base leaves its folder, cannot be read or is not UTF-8.\n- `class SEMergeBaseUnwritable(SEMergeError)`: a base leaves its folder or cannot be written.\n- `class SEMergeChoicesInvalid(SEMergeError)`: more overlap choices than overlaps.\n- Built like `SEOverrideInvalid`: `SEMergeBaseUnreadable(cause: str, action: str)`, with `error.cause` holding the cause. `SEError` comes from `hscaffold.exception`.\n\nModule `hscaffold.managed.three.way.merge.merge`: `class ThreeWayMerge`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge`:\n  - Normalises `\\r\\n` and `\\r` to `\\n` and strips a leading BOM in the three texts, and stores the normalised texts in `base_text`, `team_text` and `engine_text`.\n  - Compares base to team and base to engine line by line (`difflib.SequenceMatcher` on lines kept with their ends).\n  - A region where only one side changed, or where both made the identical change, is one MERGED hunk.\n  - A region where both sides changed differently and their base ranges overlap or touch (the same insertion point included) is one OVERLAP hunk.\n  - Every region where a side differs from the base is a hunk, sorted by `start_line`.\n  - Pure: no disk access, and the same inputs give an equal `FileMerge`.\n- `def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str`:\n  - Rebuilds the text from `base_text`. Every MERGED hunk is replaced by its `kept_lines`.\n  - The n-th OVERLAP hunk is replaced by `team_lines` when `choices[n]` is TEAM or is missing, and by `engine_lines` when it is ENGINE.\n  - With no hunk it returns `team_text`.\n  - Raises `SEMergeChoicesInvalid` when `len(choices) > len(merge.overlaps)`.\n- `def unmerged(self, merge: FileMerge) -> List[MergeHunk]`: returns `merge.engine_changes`, the engine's changes a declined merge loses.\n- Guarantees:\n  - When no hunk overlaps, `resolve(merge)` holds the team's and the engine's changes.\n  - Team == base gives `resolve(...) == engine`, and engine == base gives `resolve(...) == team`.\n  - No content is logged, only paths and counts.\n\nModule `hscaffold.managed.three.way.merge.base.folder`: `class MergeBaseFolder`\n- `DEFAULT_FOLDER: ClassVar[str] = \".hscaffold/bases\"`. Attributes: `root: Path`, `path: Path` (`root / (folder or DEFAULT_FOLDER)`) and `logger: Logger`.\n- `def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- `def read(self, target: str) -> Optional[str]`:\n  - A `\\\\` in the target is read as `/`. Returns `None` when no base file exists, else the UTF-8 text with a leading BOM stripped.\n  - Raises `SEMergeBaseUnreadable` when the target is absolute, holds a `..` segment, resolves outside the folder, or the file cannot be read or is not UTF-8.\n- `def save(self, target: str, text: str) -> None`:\n  - Writes `text.encode(\"utf-8\")` at `path / target`, creating the parent folders. No BOM is written, and the line ends stay as given.\n  - Raises `SEMergeBaseUnwritable` when the target leaves the folder or the file cannot be written.\n- It never touches `.hscaffold/overrides/`, and logs paths only.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the three-way override header",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/override/merge/override/merge/test_three_way.py"
    ],
    "brief": "Write the tests of the opt-in of an override to the three-way merge. An override whose first line is the comment `hscaffold-override: three-way` is parsed as an override of mode `three-way`. Until the person confirms a merge, it renders exactly as a replace override does.\n\nSpecifications applied:\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 and 6, the opt-in `merge: three-way`, which is Proposed.\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).\n- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md, field `mode`).\n- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n`tests/managed/override/merge/override/merge/test_three_way.py` holds one `TestThreeWayOverride` class. Read `conftest.py` and `test_parse.py` in that folder for the existing fixtures and shape. Cover:\n- `three_way_header` for `.md`, `.json` and `.yaml` paths.\n- `parse` of a text whose first line is that header gives `OverrideMode.THREE_WAY`, with the rest as `content`. The same holds with a BOM, with `\\r\\n` line ends, and with trailing spaces on the header line.\n- A header alone gives an empty content.\n- The extend header still gives EXTEND.\n- Another first line still gives REPLACE with the whole text.\n- `merge_override` of a THREE_WAY override returns its content, as REPLACE does, whatever the generated text.\n- A THREE_WAY override of a `.json` target with invalid JSON raises `SEOverrideInvalid`.\n\nRules: AGENT.md \"Tests\". Do not change the existing test files of that folder. Only the use of names pinned in the interface and not written yet may fail: report it.\n\nInterface (the tests and the code meet on it): Model, changed by the models task: `hscaffold.model.managed.override.enums.OverrideMode` gains `THREE_WAY = \"three-way\"` beside `EXTEND = \"extend\"` and `REPLACE = \"replace\"`. `hscaffold.model.managed.override.override.Override(path, mode, content)` is otherwise unchanged.\n\nModule `hscaffold.managed.override.merge.merge`, the existing `class OverrideMerge`, changed:\n- `THREE_WAY_TEXT: ClassVar[str] = \"hscaffold-override: three-way\"`\n- `def three_way_header(self, path: str) -> str`: wrapped in a comment as `header()` does:\n  - `\"<!-- hscaffold-override: three-way -->\"` for `.md`, `.markdown`, `.html` and `.xml`.\n  - `\"// hscaffold-override: three-way\"` for `.json`, `.jsonc`, `.js` and `.ts`.\n  - `\"# hscaffold-override: three-way\"` otherwise.\n  - No line end.\n- `def parse(self, path: str, text: str) -> Override`: unchanged for every other text.\n  - After the BOM is stripped and the line ends are normalised to `\\n`, a first line whose `rstrip()` equals `three_way_header(path)` gives `Override(path=path, mode=OverrideMode.THREE_WAY, content=<the text after the first line, \"\" when none>)`.\n  - Raises `SEOverrideInvalid` as before.\n- `def merge_override(self, generated: str, override: Override) -> str`: a THREE_WAY override returns `override.content` exactly as REPLACE does.\n  - JSON and YAML content is checked, and `SEOverrideInvalid` is raised when it is invalid.\n  - The managed file stays the override until the person confirms a merge.\n- Unchanged: `HEADER_TEXT = \"hscaffold-override: extend\"`, `header(path)` and `target_format(path)`.\n- `SEOverrideInvalid` comes from `hscaffold.managed.override.exception`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/override/merge/override/merge/test_three_way.py` collects, or fails only on a name pinned in the interface and not written yet.",
    "interface": "Model, changed by the models task: `hscaffold.model.managed.override.enums.OverrideMode` gains `THREE_WAY = \"three-way\"` beside `EXTEND = \"extend\"` and `REPLACE = \"replace\"`. `hscaffold.model.managed.override.override.Override(path, mode, content)` is otherwise unchanged.\n\nModule `hscaffold.managed.override.merge.merge`, the existing `class OverrideMerge`, changed:\n- `THREE_WAY_TEXT: ClassVar[str] = \"hscaffold-override: three-way\"`\n- `def three_way_header(self, path: str) -> str`: wrapped in a comment as `header()` does:\n  - `\"<!-- hscaffold-override: three-way -->\"` for `.md`, `.markdown`, `.html` and `.xml`.\n  - `\"// hscaffold-override: three-way\"` for `.json`, `.jsonc`, `.js` and `.ts`.\n  - `\"# hscaffold-override: three-way\"` otherwise.\n  - No line end.\n- `def parse(self, path: str, text: str) -> Override`: unchanged for every other text.\n  - After the BOM is stripped and the line ends are normalised to `\\n`, a first line whose `rstrip()` equals `three_way_header(path)` gives `Override(path=path, mode=OverrideMode.THREE_WAY, content=<the text after the first line, \"\" when none>)`.\n  - Raises `SEOverrideInvalid` as before.\n- `def merge_override(self, generated: str, override: Override) -> str`: a THREE_WAY override returns `override.content` exactly as REPLACE does.\n  - JSON and YAML content is checked, and `SEOverrideInvalid` is raised when it is invalid.\n  - The managed file stays the override until the person confirms a merge.\n- Unchanged: `HEADER_TEXT = \"hscaffold-override: extend\"`, `header(path)` and `target_format(path)`.\n- `SEOverrideInvalid` comes from `hscaffold.managed.override.exception`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the merge block of the upgrade preview",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/lifecycle/preview/test_merge.py"
    ],
    "brief": "Write the tests of `MergeScreen`, the block \"Merged three ways\" the upgrade preview prints after the file changes. It shows each merged file with its merged hunks and its overlapping hunks, both sides of an overlap with the team's text first, and the engine's changes a declined merge leaves out.\n\nSpecifications applied:\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 2 and 3.\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).\n- REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md).\n- UC-F3-01 A8 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).\n- The mock-up of S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).\n\n`tests/lifecycle/preview/test_merge.py` holds one `TestMergeScreen` class. Build `FileMerge` and `MergeHunk` values directly. Print through `TerminalConsole(probe=TtyProbe(interactive=False))` and read `probe.output.getvalue()`, as `tests/lifecycle/preview/test_screen.py` does. Cover:\n- An empty sequence prints nothing.\n- One file with an engine change at line 20 and a team change at line 3:\n  - The title is printed.\n  - One MERGED_LINE is printed for line 20.\n  - No line is printed for the team-only hunk.\n- An overlap at line 12 prints OVERLAP_LINE with \"keep your text (recommended)\".\n- Several files keep their order.\n- `display_overlap` prints TEAM_SIDE and the team's lines before ENGINE_SIDE and the engine's lines.\n- `display_unmerged` prints one UNMERGED_LINE per engine change.\n- No content of a line appears in the logs (caplog).\n\nRules: AGENT.md \"Tests\". Only the import of the modules pinned in the interface may fail at collection: report it.\n\nInterface (the tests and the code meet on it): Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums.MergeHunkKind`: `MERGED = \"merged\"`, `OVERLAP = \"overlap\"`.\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk(kind: MergeHunkKind, start_line: int, base_lines: List[str] = [], team_lines: List[str] = [], engine_lines: List[str] = [])`:\n  - A frozen model. `start_line` is the 1-based line in the base, and each line keeps its `\\n`.\n  - Properties: `kept_lines -> List[str]` and `is_engine_change -> bool` (`engine_lines != base_lines`).\n- `hscaffold.model.managed.merge.merge.FileMerge(path: str, base_text: str = \"\", team_text: str = \"\", engine_text: str = \"\", hunks: List[MergeHunk] = [])`:\n  - A frozen model, with its hunks sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nModule `hscaffold.module.lifecycle.preview.merge`: `class MergeScreen(TerminalView[Sequence[FileMerge]])`, with `TerminalView` from `hscaffold.terminal.view.view`:\n- `TITLE: ClassVar[str] = \"Merged three ways\"`\n- `MERGED_LINE: ClassVar[str] = \"merged  {path}  line {line}: the engine's change kept with yours\"`\n- `OVERLAP_LINE: ClassVar[str] = \"overlap  {path}  line {line}: keep your text (recommended), or take the engine's\"`\n- `UNMERGED_LINE: ClassVar[str] = \"unmerged  {path}  line {line}: the engine's change was not merged\"`\n- `TEAM_SIDE: ClassVar[str] = \"Your text, line {line}:\"`\n- `ENGINE_SIDE: ClassVar[str] = \"The engine's text, line {line}:\"`\n- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`: `super().__init__(console)`, and it stores its own logger.\n- `def display(self, shown: Sequence[FileMerge]) -> None`:\n  - Prints nothing for an empty sequence.\n  - Otherwise prints `console.text(TITLE)`. Then, for each `FileMerge` in order and each of its hunks in `start_line` order, it prints:\n    - `console.line(LineKind.RUNNING, MERGED_LINE.format(path=merge.path, line=hunk.start_line))` for a MERGED hunk whose `is_engine_change` is True. A team-only hunk is the override and is not printed.\n    - `console.line(LineKind.WARNING, OVERLAP_LINE.format(...))` for an OVERLAP hunk.\n- `def display_overlap(self, merge: FileMerge, hunk: MergeHunk) -> None`:\n  - Prints `console.text(TEAM_SIDE.format(line=hunk.start_line))`, then each of `hunk.team_lines` with its `\\n` stripped through `console.text`.\n  - Then prints `console.text(ENGINE_SIDE.format(line=hunk.start_line))` and each of `hunk.engine_lines` the same way.\n- `def display_unmerged(self, merge: FileMerge) -> None`: prints `console.line(LineKind.INFORMATION, UNMERGED_LINE.format(path=merge.path, line=hunk.start_line))` for each hunk of `merge.engine_changes`.\n- Logs counts and paths, never the content of a line.\n\n`LineKind` comes from `hscaffold.terminal.theme.enums`, and `TerminalConsole` from `hscaffold.terminal.console.console`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/lifecycle/preview/test_merge.py` fails only on the import of the not-yet-written modules pinned in the interface.",
    "interface": "Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums.MergeHunkKind`: `MERGED = \"merged\"`, `OVERLAP = \"overlap\"`.\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk(kind: MergeHunkKind, start_line: int, base_lines: List[str] = [], team_lines: List[str] = [], engine_lines: List[str] = [])`:\n  - A frozen model. `start_line` is the 1-based line in the base, and each line keeps its `\\n`.\n  - Properties: `kept_lines -> List[str]` and `is_engine_change -> bool` (`engine_lines != base_lines`).\n- `hscaffold.model.managed.merge.merge.FileMerge(path: str, base_text: str = \"\", team_text: str = \"\", engine_text: str = \"\", hunks: List[MergeHunk] = [])`:\n  - A frozen model, with its hunks sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nModule `hscaffold.module.lifecycle.preview.merge`: `class MergeScreen(TerminalView[Sequence[FileMerge]])`, with `TerminalView` from `hscaffold.terminal.view.view`:\n- `TITLE: ClassVar[str] = \"Merged three ways\"`\n- `MERGED_LINE: ClassVar[str] = \"merged  {path}  line {line}: the engine's change kept with yours\"`\n- `OVERLAP_LINE: ClassVar[str] = \"overlap  {path}  line {line}: keep your text (recommended), or take the engine's\"`\n- `UNMERGED_LINE: ClassVar[str] = \"unmerged  {path}  line {line}: the engine's change was not merged\"`\n- `TEAM_SIDE: ClassVar[str] = \"Your text, line {line}:\"`\n- `ENGINE_SIDE: ClassVar[str] = \"The engine's text, line {line}:\"`\n- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`: `super().__init__(console)`, and it stores its own logger.\n- `def display(self, shown: Sequence[FileMerge]) -> None`:\n  - Prints nothing for an empty sequence.\n  - Otherwise prints `console.text(TITLE)`. Then, for each `FileMerge` in order and each of its hunks in `start_line` order, it prints:\n    - `console.line(LineKind.RUNNING, MERGED_LINE.format(path=merge.path, line=hunk.start_line))` for a MERGED hunk whose `is_engine_change` is True. A team-only hunk is the override and is not printed.\n    - `console.line(LineKind.WARNING, OVERLAP_LINE.format(...))` for an OVERLAP hunk.\n- `def display_overlap(self, merge: FileMerge, hunk: MergeHunk) -> None`:\n  - Prints `console.text(TEAM_SIDE.format(line=hunk.start_line))`, then each of `hunk.team_lines` with its `\\n` stripped through `console.text`.\n  - Then prints `console.text(ENGINE_SIDE.format(line=hunk.start_line))` and each of `hunk.engine_lines` the same way.\n- `def display_unmerged(self, merge: FileMerge) -> None`: prints `console.line(LineKind.INFORMATION, UNMERGED_LINE.format(path=merge.path, line=hunk.start_line))` for each hunk of `merge.engine_changes`.\n- Logs counts and paths, never the content of a line.\n\n`LineKind` comes from `hscaffold.terminal.theme.enums`, and `TerminalConsole` from `hscaffold.terminal.console.console`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the upgrade's merge step and of the raw render",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/lifecycle/upgrade/merge/test_merge.py",
      "tests/lifecycle/upgrade/test_scope_render.py"
    ],
    "brief": "Write the tests of `UpgradeMerge`, which finds the three-way overrides of a scope, merges each with its base and the engine's new render, and records missing bases. Also add the tests of `ScopeRender.render_raw`, the render before any override is merged.\n\nSpecifications applied:\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1, 5 and 6, and the measure.\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).\n- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).\n- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).\n- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n`tests/lifecycle/upgrade/merge/test_merge.py` holds one `TestUpgradeMerge` class, on `tmp_path` with real files: overrides in `.hscaffold/overrides/<path>`, bases in `.hscaffold/bases/<path>`. Cover:\n- No override, a replace override and an extend override give no merge.\n- A three-way override with no base gives no merge.\n- A three-way override with a base equal to the raw render (the engine is unchanged) gives no merge, `\\r\\n` included.\n- A three-way override with an older base gives one `FileMerge`:\n  - Its `team_text` is the override without its header line.\n  - Its `engine_text` is the raw render.\n- Merges come in path order.\n- An invalid override (`../` target, or invalid JSON for a `.json` target) or an unreadable base is skipped without raising.\n- `save_missing_bases`:\n  - Saves the raw render only for three-way overrides with no base, and returns the saved paths sorted.\n  - Never rewrites an existing base.\n  - Never changes a byte of the overrides folder.\n- `merges` writes nothing: snapshot the folder before and after.\n\n`tests/lifecycle/upgrade/test_scope_render.py` (existing): add tests to its `TestScopeRender` class, and leave the existing tests unchanged. Cover:\n- `render_raw` returns, for the same config and toolset, the same paths as `render`.\n- With an override in place, `render_raw` gives the template's text, while `render` gives the override's.\n\nReuse the fixtures already in that file.\n\nRules: AGENT.md \"Tests\". No mocks. Only the import of the modules pinned in the interface, or a call to `render_raw`, may fail before the code is written: report it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.scope_render`, the existing `class ScopeRender`, with one new public method:\n- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`:\n  - Returns the rendered text of every managed file of the scope, keyed by its path, before any override is merged. The paths are the same as those of `render()`.\n  - It writes nothing.\n- `render(config, chosen) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]` keeps its signature and its result.\n\nModule `hscaffold.module.lifecycle.upgrade.merge.merge`: `class UpgradeMerge`\n- Attributes: `scope_root: Path`, `overrides: OverrideFolder`, `bases: MergeBaseFolder`, `merge: ThreeWayMerge` and `logger: Logger`.\n- `def __init__(self, scope_root: Path, overrides: Optional[OverrideFolder] = None, bases: Optional[MergeBaseFolder] = None, merge: Optional[ThreeWayMerge] = None, logger: Optional[Logger] = None) -> None`: the defaults are `OverrideFolder(scope_root)`, `MergeBaseFolder(scope_root)` and `ThreeWayMerge()`.\n- `def merges(self, raw: Mapping[str, str]) -> List[FileMerge]`:\n  - For each path of `raw`, sorted, it reads the override with `overrides.read(path)`.\n  - It keeps the path only when the override's mode is `OverrideMode.THREE_WAY`, `bases.read(path)` returns a base, and that base, line ends normalised to `\\n`, differs from `raw[path]` normalised the same way.\n  - For a kept path it returns `merge.merge(path, base, override.content, raw[path])`.\n  - `SEOverrideInvalid` or `SEMergeBaseUnreadable` skips the path with a WARNING log, and the file stays the override.\n  - It only reads.\n- `def save_missing_bases(self, raw: Mapping[str, str]) -> List[str]`:\n  - For each path of `raw`, sorted, whose override is THREE_WAY and has no base yet, it calls `bases.save(path, raw[path])`.\n  - Returns the saved paths, sorted.\n  - It never rewrites an existing base, and never writes the overrides folder.\n  - Raises `SEMergeBaseUnwritable`.\n\nNames it uses, pinned by other tasks:\n- `hscaffold.managed.override.folder.OverrideFolder(root).read(target) -> Optional[Override]` raises `SEOverrideInvalid`, from `hscaffold.managed.override.exception`. Its folder is `.hscaffold/overrides`.\n- A three-way override file's first line is the header:\n  - `\"<!-- hscaffold-override: three-way -->\"` for a `.md` target.\n  - `\"// hscaffold-override: three-way\"` for `.json` and `.js`.\n  - `\"# hscaffold-override: three-way\"` otherwise.\n  - The rest of the file is the team's whole file, which `Override.content` holds.\n- `hscaffold.model.managed.override.enums.OverrideMode.THREE_WAY = \"three-way\"`.\n- `hscaffold.managed.three.way.merge.base.folder.MergeBaseFolder(root)`:\n  - `DEFAULT_FOLDER = \".hscaffold/bases\"`.\n  - `read(target) -> Optional[str]` raises `SEMergeBaseUnreadable`, and `save(target, text) -> None` raises `SEMergeBaseUnwritable`. Both come from `hscaffold.managed.three.way.merge.exception`.\n- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().merge(path, base, team, engine) -> FileMerge`.\n- `hscaffold.model.managed.merge.merge.FileMerge`:\n  - Fields: `path`, `base_text`, `team_text`, `engine_text` and `hunks`. The texts are normalised to `\\n`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap` and `engine_changes`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/lifecycle/upgrade/merge/test_merge.py tests/lifecycle/upgrade/test_scope_render.py` fails only on the import of the not-yet-written modules pinned in the interface. The existing tests of `test_scope_render.py` still collect.",
    "interface": "Module `hscaffold.module.lifecycle.upgrade.scope_render`, the existing `class ScopeRender`, with one new public method:\n- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`:\n  - Returns the rendered text of every managed file of the scope, keyed by its path, before any override is merged. The paths are the same as those of `render()`.\n  - It writes nothing.\n- `render(config, chosen) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]` keeps its signature and its result.\n\nModule `hscaffold.module.lifecycle.upgrade.merge.merge`: `class UpgradeMerge`\n- Attributes: `scope_root: Path`, `overrides: OverrideFolder`, `bases: MergeBaseFolder`, `merge: ThreeWayMerge` and `logger: Logger`.\n- `def __init__(self, scope_root: Path, overrides: Optional[OverrideFolder] = None, bases: Optional[MergeBaseFolder] = None, merge: Optional[ThreeWayMerge] = None, logger: Optional[Logger] = None) -> None`: the defaults are `OverrideFolder(scope_root)`, `MergeBaseFolder(scope_root)` and `ThreeWayMerge()`.\n- `def merges(self, raw: Mapping[str, str]) -> List[FileMerge]`:\n  - For each path of `raw`, sorted, it reads the override with `overrides.read(path)`.\n  - It keeps the path only when the override's mode is `OverrideMode.THREE_WAY`, `bases.read(path)` returns a base, and that base, line ends normalised to `\\n`, differs from `raw[path]` normalised the same way.\n  - For a kept path it returns `merge.merge(path, base, override.content, raw[path])`.\n  - `SEOverrideInvalid` or `SEMergeBaseUnreadable` skips the path with a WARNING log, and the file stays the override.\n  - It only reads.\n- `def save_missing_bases(self, raw: Mapping[str, str]) -> List[str]`:\n  - For each path of `raw`, sorted, whose override is THREE_WAY and has no base yet, it calls `bases.save(path, raw[path])`.\n  - Returns the saved paths, sorted.\n  - It never rewrites an existing base, and never writes the overrides folder.\n  - Raises `SEMergeBaseUnwritable`.\n\nNames it uses, pinned by other tasks:\n- `hscaffold.managed.override.folder.OverrideFolder(root).read(target) -> Optional[Override]` raises `SEOverrideInvalid`, from `hscaffold.managed.override.exception`. Its folder is `.hscaffold/overrides`.\n- A three-way override file's first line is the header:\n  - `\"<!-- hscaffold-override: three-way -->\"` for a `.md` target.\n  - `\"// hscaffold-override: three-way\"` for `.json` and `.js`.\n  - `\"# hscaffold-override: three-way\"` otherwise.\n  - The rest of the file is the team's whole file, which `Override.content` holds.\n- `hscaffold.model.managed.override.enums.OverrideMode.THREE_WAY = \"three-way\"`.\n- `hscaffold.managed.three.way.merge.base.folder.MergeBaseFolder(root)`:\n  - `DEFAULT_FOLDER = \".hscaffold/bases\"`.\n  - `read(target) -> Optional[str]` raises `SEMergeBaseUnreadable`, and `save(target, text) -> None` raises `SEMergeBaseUnwritable`. Both come from `hscaffold.managed.three.way.merge.exception`.\n- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().merge(path, base, team, engine) -> FileMerge`.\n- `hscaffold.model.managed.merge.merge.FileMerge`:\n  - Fields: `path`, `base_text`, `team_text`, `engine_text` and `hunks`. The texts are normalised to `\\n`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap` and `engine_changes`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the upgrade flow with a three-way override",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/lifecycle/upgrade/upgrade/test_merge.py"
    ],
    "brief": "Write the end-to-end tests of `Upgrade` with an override that opts in to the three-way merge: preview, interactive answers, `--yes`, no terminal, decline, dry run, and a second run.\n\nSpecifications applied:\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): every row of its examples.\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 to 6, and the measure.\n- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n- UC-F3-01 A8 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).\n- UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n`tests/lifecycle/upgrade/upgrade/test_merge.py` holds one `TestUpgradeMerge` class. The folder then holds 5 Python files, its limit: add no other file there.\n- Reuse, without changing them, the fixtures of `conftest.py` (`project`, `home`, `roots`, `templates`) and the helpers of `helpers.py` (`build_upgrade`, `install`, `write_templates`, `agent_spec`, `instructions_spec`, `snapshot`, `AGENT_PATH`).\n- Keep the multi-line templates and the texts of this file as class constants.\n- Scenario:\n  - Write a multi-line agent template.\n  - Place a three-way override at `<project>/.hscaffold/overrides/.claude/agents/planner.md`: its first line is `<!-- hscaffold-override: three-way -->`, and the rest is the render with the team's change on one line.\n  - `install` (the first `--yes` run writes the override as today and records the base at `.hscaffold/bases/.claude/agents/planner.md`).\n  - Change the template on another line, or on the same line for an overlap.\n  - Run `build_upgrade(...).upgrade()`.\n\nCover:\n1. Interactive `y` to the merge and `y` to write: the managed file holds both changes, exit SUCCESS, and the preview shows \"Merged three ways\" and the merged line.\n2. An overlap, interactive: both sides are printed, the team's first, and the question is asked.\n   - Answering `team` keeps the team's lines and `engine` takes the engine's.\n   - Nothing is written before the final confirmation.\n3. `--yes` with an overlap: the non-overlapping engine change is merged, the overlap keeps the team's text, OVERLAP_KEPT names the file, and exit FAILURE (1).\n4. The override file is byte-identical after every run (all answers).\n5. Declining the merge (`n`, then `y` to write): the managed file stays the override, and the output lists the unmerged engine change.\n6. No terminal and no `--yes`: nothing is written, the bases included (snapshot before and after), and exit FAILURE.\n7. `dry_run`: nothing written, exit SUCCESS.\n8. A second run after an accepted merge changes nothing, and no merge question is asked.\n9. An override without the header (replace) behaves as before: no merge block and no merge question.\n\nRules: AGENT.md \"Tests\". Answers go through `TtyProbe(answers=...)`, one line per question in the order the interface gives. Do not change the existing tests, `helpers.py` or `conftest.py`. Only the names pinned in the interface and not written yet may fail at collection: report them.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.upgrade`, the existing `class Upgrade(LifecycleFlow)`. Its constructor `Upgrade(roots, engine_version, scope=None, dry_run=False, assume_yes=False, toolset=None, console=None, logger=None)` and `upgrade() -> ExitCode` are unchanged.\n\nNew ClassVars:\n- `MERGE_QUESTION: ClassVar[str] = \"Merge the engine's changes into {path}?\"`\n- `OVERLAP_QUESTION: ClassVar[str] = \"Line {line} of {path}: keep your text or take the engine's?\"`\n- `OVERLAP_KEPT: ClassVar[str] = \"Kept your text where the engine's change overlaps it: {path}.\"`\n\nBehaviour of each scope:\n1. `files, overrides = ScopeRender(...).render(config, scope)`, `raw = ScopeRender(...).render_raw(config, scope)` and `merges = UpgradeMerge(root).merges(raw)`.\n2. Two kinds of merge are never offered:\n   - A merge whose path the diff marks DRIFTED.\n   - A merge already taken before. Its text resolved with every overlap on the team's side (`ThreeWayMerge().resolve(merge)`) equals the disk bytes decoded as UTF-8. Its content replaces the render's in `files` before `UpgradeDiff.compare`, so the file shows as unchanged.\n3. `PreviewScreen(COMMAND, console).display(preview)`, then `MergeScreen(console).display(offered merges)`.\n4. With `dry_run`, or with `preview.is_up_to_date` and no offered merge, nothing is written and the scope returns `ExitCode.SUCCESS`.\n5. Without `assume_yes`, the questions come in this order:\n   - The existing per-file REPLACE_QUESTION of drifted files first.\n   - Then, for each offered merge in path order, `ConfirmPrompt(console, MERGE_QUESTION.format(path=merge.path), YES_OPTION, default=False).ask()`.\n   - On YES, for each overlap in order: `MergeScreen.display_overlap(merge, hunk)`, then `ChoicePrompt(console, OVERLAP_QUESTION.format(line=hunk.start_line, path=merge.path), YES_OPTION, [OverlapChoice.TEAM.value, OverlapChoice.ENGINE.value], default=OverlapChoice.TEAM.value).ask()`, whose answer is `\"team\"` or `\"engine\"`.\n   - On NO or UNATTENDED: `MergeScreen.display_unmerged(merge)`, and the file stays the override.\n   - Then the existing WRITE_QUESTION. Its UNATTENDED, NO and YES outcomes are unchanged.\n6. With `assume_yes`, every offered merge is taken with every overlap on the team's side. Each file with an overlap is named with `console.line(LineKind.WARNING, OVERLAP_KEPT.format(path=merge.path))`.\n7. On writing:\n   - The resolved text of each accepted merge (UTF-8 bytes) replaces the render's content in the batch given to `Generation.generate`. It is written even when the preview marks the file unchanged.\n   - Then `UpgradeMerge(root).save_missing_bases(raw)` records the base of each three-way override that has none.\n   - The done sentence is unchanged when no merge is written, and ends with `\" Merged: {n}.\"` when n merges are written.\n8. The exit code is FAILURE in three cases, SUCCESS otherwise:\n   - A drifted file is skipped (as before).\n   - Nothing is written for lack of a terminal (as before).\n   - `assume_yes` kept the team's text at an overlap.\n   - A declined write stays SUCCESS, with nothing written.\n\nGuarantees:\n- The override file under `.hscaffold/overrides/` is byte-identical after any run.\n- With no three-way override, every existing test of `tests/lifecycle` passes unchanged.\n- Nothing is written, bases included, without the write confirmation or `--yes`.\n\nNames it uses, pinned by other tasks:\n- `hscaffold.module.lifecycle.upgrade.merge.merge.UpgradeMerge(scope_root)` with `merges(raw: Mapping[str, str]) -> List[FileMerge]` and `save_missing_bases(raw) -> List[str]`.\n- `ScopeRender.render_raw(config, chosen=None) -> Dict[str, str]`.\n- `hscaffold.module.lifecycle.preview.merge.MergeScreen(console)` with `display(Sequence[FileMerge])`, `display_overlap(merge, hunk)` and `display_unmerged(merge)`, and its constants:\n  - `TITLE = \"Merged three ways\"`\n  - `MERGED_LINE = \"merged  {path}  line {line}: the engine's change kept with yours\"`\n  - `OVERLAP_LINE = \"overlap  {path}  line {line}: keep your text (recommended), or take the engine's\"`\n  - `UNMERGED_LINE = \"unmerged  {path}  line {line}: the engine's change was not merged\"`\n  - `TEAM_SIDE = \"Your text, line {line}:\"`\n  - `ENGINE_SIDE = \"The engine's text, line {line}:\"`\n- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().resolve(merge, choices: Sequence[OverlapChoice] = ()) -> str`.\n- `hscaffold.model.managed.merge.enums.OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices, default=None)`.\n- `FileMerge` with `path`, `hunks`, `overlaps`, `has_overlap` and `engine_changes`. `MergeHunk` with `start_line`, `team_lines` and `engine_lines`.\n- The three-way override is the file `.hscaffold/overrides/<path>`: its first line is `\"<!-- hscaffold-override: three-way -->\"` for a `.md` target, and the rest is the team's whole file.\n- The base is the file `.hscaffold/bases/<path>`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/lifecycle/upgrade/upgrade/test_merge.py` collects, or fails only on a name pinned in the interface and not written yet.",
    "interface": "Module `hscaffold.module.lifecycle.upgrade.upgrade`, the existing `class Upgrade(LifecycleFlow)`. Its constructor `Upgrade(roots, engine_version, scope=None, dry_run=False, assume_yes=False, toolset=None, console=None, logger=None)` and `upgrade() -> ExitCode` are unchanged.\n\nNew ClassVars:\n- `MERGE_QUESTION: ClassVar[str] = \"Merge the engine's changes into {path}?\"`\n- `OVERLAP_QUESTION: ClassVar[str] = \"Line {line} of {path}: keep your text or take the engine's?\"`\n- `OVERLAP_KEPT: ClassVar[str] = \"Kept your text where the engine's change overlaps it: {path}.\"`\n\nBehaviour of each scope:\n1. `files, overrides = ScopeRender(...).render(config, scope)`, `raw = ScopeRender(...).render_raw(config, scope)` and `merges = UpgradeMerge(root).merges(raw)`.\n2. Two kinds of merge are never offered:\n   - A merge whose path the diff marks DRIFTED.\n   - A merge already taken before. Its text resolved with every overlap on the team's side (`ThreeWayMerge().resolve(merge)`) equals the disk bytes decoded as UTF-8. Its content replaces the render's in `files` before `UpgradeDiff.compare`, so the file shows as unchanged.\n3. `PreviewScreen(COMMAND, console).display(preview)`, then `MergeScreen(console).display(offered merges)`.\n4. With `dry_run`, or with `preview.is_up_to_date` and no offered merge, nothing is written and the scope returns `ExitCode.SUCCESS`.\n5. Without `assume_yes`, the questions come in this order:\n   - The existing per-file REPLACE_QUESTION of drifted files first.\n   - Then, for each offered merge in path order, `ConfirmPrompt(console, MERGE_QUESTION.format(path=merge.path), YES_OPTION, default=False).ask()`.\n   - On YES, for each overlap in order: `MergeScreen.display_overlap(merge, hunk)`, then `ChoicePrompt(console, OVERLAP_QUESTION.format(line=hunk.start_line, path=merge.path), YES_OPTION, [OverlapChoice.TEAM.value, OverlapChoice.ENGINE.value], default=OverlapChoice.TEAM.value).ask()`, whose answer is `\"team\"` or `\"engine\"`.\n   - On NO or UNATTENDED: `MergeScreen.display_unmerged(merge)`, and the file stays the override.\n   - Then the existing WRITE_QUESTION. Its UNATTENDED, NO and YES outcomes are unchanged.\n6. With `assume_yes`, every offered merge is taken with every overlap on the team's side. Each file with an overlap is named with `console.line(LineKind.WARNING, OVERLAP_KEPT.format(path=merge.path))`.\n7. On writing:\n   - The resolved text of each accepted merge (UTF-8 bytes) replaces the render's content in the batch given to `Generation.generate`. It is written even when the preview marks the file unchanged.\n   - Then `UpgradeMerge(root).save_missing_bases(raw)` records the base of each three-way override that has none.\n   - The done sentence is unchanged when no merge is written, and ends with `\" Merged: {n}.\"` when n merges are written.\n8. The exit code is FAILURE in three cases, SUCCESS otherwise:\n   - A drifted file is skipped (as before).\n   - Nothing is written for lack of a terminal (as before).\n   - `assume_yes` kept the team's text at an overlap.\n   - A declined write stays SUCCESS, with nothing written.\n\nGuarantees:\n- The override file under `.hscaffold/overrides/` is byte-identical after any run.\n- With no three-way override, every existing test of `tests/lifecycle` passes unchanged.\n- Nothing is written, bases included, without the write confirmation or `--yes`.\n\nNames it uses, pinned by other tasks:\n- `hscaffold.module.lifecycle.upgrade.merge.merge.UpgradeMerge(scope_root)` with `merges(raw: Mapping[str, str]) -> List[FileMerge]` and `save_missing_bases(raw) -> List[str]`.\n- `ScopeRender.render_raw(config, chosen=None) -> Dict[str, str]`.\n- `hscaffold.module.lifecycle.preview.merge.MergeScreen(console)` with `display(Sequence[FileMerge])`, `display_overlap(merge, hunk)` and `display_unmerged(merge)`, and its constants:\n  - `TITLE = \"Merged three ways\"`\n  - `MERGED_LINE = \"merged  {path}  line {line}: the engine's change kept with yours\"`\n  - `OVERLAP_LINE = \"overlap  {path}  line {line}: keep your text (recommended), or take the engine's\"`\n  - `UNMERGED_LINE = \"unmerged  {path}  line {line}: the engine's change was not merged\"`\n  - `TEAM_SIDE = \"Your text, line {line}:\"`\n  - `ENGINE_SIDE = \"The engine's text, line {line}:\"`\n- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().resolve(merge, choices: Sequence[OverlapChoice] = ()) -> str`.\n- `hscaffold.model.managed.merge.enums.OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices, default=None)`.\n- `FileMerge` with `path`, `hunks`, `overlaps`, `has_overlap` and `engine_changes`. `MergeHunk` with `start_line`, `team_lines` and `engine_lines`.\n- The three-way override is the file `.hscaffold/overrides/<path>`: its first line is `\"<!-- hscaffold-override: three-way -->\"` for a `.md` target, and the rest is the team's whole file.\n- The base is the file `.hscaffold/bases/<path>`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Merge models and the three-way override mode",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/managed/override/enums.py",
      "src/hscaffold/model/managed/merge/__init__.py",
      "src/hscaffold/model/managed/merge/enums.py",
      "src/hscaffold/model/managed/merge/merge.py",
      "src/hscaffold/model/managed/merge/exception/__init__.py",
      "src/hscaffold/model/managed/merge/exception/file_merge_exceptions.py",
      "src/hscaffold/model/managed/merge/hunk/__init__.py",
      "src/hscaffold/model/managed/merge/hunk/hunk.py",
      "src/hscaffold/model/managed/merge/hunk/exception/__init__.py",
      "src/hscaffold/model/managed/merge/hunk/exception/merge_hunk_exceptions.py"
    ],
    "brief": "Write the Pydantic models of the three-way merge in `src/hscaffold/model/managed/merge/`, and add `OverrideMode.THREE_WAY = \"three-way\"`, so that the tests K01 wrote pass.\n\nSpecifications applied:\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): the opt-in `merge: three-way` is Proposed. It is taken as the mode `three-way` of E-F3-02.\n- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md).\n\nRules (AGENT.md \"Pydantic models\", \"Exceptions\" and \"Data and enums\", and the Harness-Scaffold section at its top):\n- Pydantic models only, never dataclasses. No `@classmethod`.\n- Every field has a `Field(description=...)` and a `validate_<field>` with `mode=\"before\"` that raises its own exception. `None` becomes the default. A bool is rejected for `start_line`. Use `extra=\"forbid\"`, `frozen=True` and `validate_default=True`.\n- `model/` imports only `hscaffold.model` and `hscaffold.exception`, and never logs.\n- Grouped exception files with the base first, sorted by name. The `exception/__init__.py` files re-export them in a sorted `__all__`.\n- Enums in `enums.py`, with `@unique`, sorted by name, kebab-case values and members listed under `Attributes:`.\n- Google docstrings everywhere, the two method banners, no `|` unions, `List` from `typing`, British English.\n\nUse `src/hscaffold/model/managed/override/override.py` and its `exception/` as the model to follow. Also add THREE_WAY to the `Attributes:` of `OverrideMode`. `Override.validate_mode` already accepts any member, so leave `override.py` untouched.\n\nThe tests are K01's: `tests/model/managed/merge/` and `tests/model/managed/override/test_enums.py`. Change no test. A test that contradicts the interface is reported in `blocked_by`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.managed.override.enums` (changed, src/hscaffold/model/managed/override/enums.py):\n- `@unique class OverrideMode(StrEnum)`: `EXTEND = \"extend\"`, `REPLACE = \"replace\"`, `THREE_WAY = \"three-way\"` (members in name order; `Attributes:` lists THREE_WAY: the override is the team's whole file, merged three ways with the engine's new render at upgrade). `OverrideFormat` is unchanged.\n\nModule `hscaffold.model.managed.merge.enums` (new, src/hscaffold/model/managed/merge/enums.py), its enums in name order:\n- `@unique class MergeHunkKind(StrEnum)`: `MERGED = \"merged\"` (one side changed, or both made the same change), `OVERLAP = \"overlap\"` (both sides changed the same lines differently).\n- `@unique class OverlapChoice(StrEnum)`: `ENGINE = \"engine\"` (take the engine's text), `TEAM = \"team\"` (keep the team's text, the recommended one).\n\nModule `hscaffold.model.managed.merge.hunk.hunk` (new): `class MergeHunk(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)`:\n- `START_LINE_MIN: ClassVar[int] = 1`\n- `kind: MergeHunkKind`: required, a member or its value.\n- `start_line: int`: required. It is the 1-based line of the base where the hunk starts, or `len(base lines) + 1` for an insertion at the end. It must be an int >= `START_LINE_MIN`, and a bool is refused.\n- `base_lines: List[str] = []`, `team_lines: List[str] = []`, `engine_lines: List[str] = []`: each line keeps its `\"\\n\"`, `None` becomes `[]`, and only a list of strings is accepted.\n- `@property kept_lines -> List[str]`:\n  - MERGED: `team_lines` when they differ from `base_lines`, else `engine_lines`.\n  - OVERLAP: `team_lines`.\n- `@property is_engine_change -> bool`: `engine_lines != base_lines`.\n- Raises exceptions from the package `hscaffold.model.managed.merge.hunk.exception`:\n  - They are in the file `merge_hunk_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.\n  - `SEInvalidMergeHunkException(SEInvalidModelException)` comes first.\n  - Then `SEMergeHunkInvalidBaseLines`, `SEMergeHunkInvalidEngineLines`, `SEMergeHunkInvalidKind`, `SEMergeHunkInvalidStartLine` and `SEMergeHunkInvalidTeamLines`, each a subclass of `SEInvalidMergeHunkException`, raised by the validator of its field.\n\nModule `hscaffold.model.managed.merge.merge` (new): `class FileMerge(BaseModel)` with the same `model_config`:\n- `path: str`: required. It is stripped and a `\\\\` is read as `/`. It must be non-empty and relative, with no drive and no `..` segment.\n- Three texts, where `None` becomes `\"\"` and a non-string is refused:\n  - `base_text: str = \"\"`: the engine's previous render.\n  - `team_text: str = \"\"`: the override's text.\n  - `engine_text: str = \"\"`: the engine's new render.\n- `hunks: List[MergeHunk] = []`: `MergeHunk` items or dicts validated as one. `None` becomes `[]`. They are sorted by `start_line`.\n- `@property merged_hunks -> List[MergeHunk]` (kind MERGED, in order), `@property overlaps -> List[MergeHunk]` (kind OVERLAP, in order), `@property has_overlap -> bool`, `@property engine_changes -> List[MergeHunk]` (the hunks whose `is_engine_change`).\n- Raises exceptions from the package `hscaffold.model.managed.merge.exception`:\n  - They are in the file `file_merge_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.\n  - `SEInvalidFileMergeException(SEInvalidModelException)` comes first.\n  - Then `SEFileMergeInvalidBaseText`, `SEFileMergeInvalidEngineText`, `SEFileMergeInvalidHunks`, `SEFileMergeInvalidPath` and `SEFileMergeInvalidTeamText`.\n\nModel exceptions are built like the existing ones, as in `SEFileMergeInvalidPath(f\"Invalid path: {value!r}.\", \"Must be ...\")`. `SEInvalidModelException` comes from `hscaffold.exception`. The models never log.",
    "done_when": "`uv run pytest tests/model/managed/merge tests/model/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/model/managed tests/model/managed` report nothing.",
    "interface": "Module `hscaffold.model.managed.override.enums` (changed, src/hscaffold/model/managed/override/enums.py):\n- `@unique class OverrideMode(StrEnum)`: `EXTEND = \"extend\"`, `REPLACE = \"replace\"`, `THREE_WAY = \"three-way\"` (members in name order; `Attributes:` lists THREE_WAY: the override is the team's whole file, merged three ways with the engine's new render at upgrade). `OverrideFormat` is unchanged.\n\nModule `hscaffold.model.managed.merge.enums` (new, src/hscaffold/model/managed/merge/enums.py), its enums in name order:\n- `@unique class MergeHunkKind(StrEnum)`: `MERGED = \"merged\"` (one side changed, or both made the same change), `OVERLAP = \"overlap\"` (both sides changed the same lines differently).\n- `@unique class OverlapChoice(StrEnum)`: `ENGINE = \"engine\"` (take the engine's text), `TEAM = \"team\"` (keep the team's text, the recommended one).\n\nModule `hscaffold.model.managed.merge.hunk.hunk` (new): `class MergeHunk(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)`:\n- `START_LINE_MIN: ClassVar[int] = 1`\n- `kind: MergeHunkKind`: required, a member or its value.\n- `start_line: int`: required. It is the 1-based line of the base where the hunk starts, or `len(base lines) + 1` for an insertion at the end. It must be an int >= `START_LINE_MIN`, and a bool is refused.\n- `base_lines: List[str] = []`, `team_lines: List[str] = []`, `engine_lines: List[str] = []`: each line keeps its `\"\\n\"`, `None` becomes `[]`, and only a list of strings is accepted.\n- `@property kept_lines -> List[str]`:\n  - MERGED: `team_lines` when they differ from `base_lines`, else `engine_lines`.\n  - OVERLAP: `team_lines`.\n- `@property is_engine_change -> bool`: `engine_lines != base_lines`.\n- Raises exceptions from the package `hscaffold.model.managed.merge.hunk.exception`:\n  - They are in the file `merge_hunk_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.\n  - `SEInvalidMergeHunkException(SEInvalidModelException)` comes first.\n  - Then `SEMergeHunkInvalidBaseLines`, `SEMergeHunkInvalidEngineLines`, `SEMergeHunkInvalidKind`, `SEMergeHunkInvalidStartLine` and `SEMergeHunkInvalidTeamLines`, each a subclass of `SEInvalidMergeHunkException`, raised by the validator of its field.\n\nModule `hscaffold.model.managed.merge.merge` (new): `class FileMerge(BaseModel)` with the same `model_config`:\n- `path: str`: required. It is stripped and a `\\\\` is read as `/`. It must be non-empty and relative, with no drive and no `..` segment.\n- Three texts, where `None` becomes `\"\"` and a non-string is refused:\n  - `base_text: str = \"\"`: the engine's previous render.\n  - `team_text: str = \"\"`: the override's text.\n  - `engine_text: str = \"\"`: the engine's new render.\n- `hunks: List[MergeHunk] = []`: `MergeHunk` items or dicts validated as one. `None` becomes `[]`. They are sorted by `start_line`.\n- `@property merged_hunks -> List[MergeHunk]` (kind MERGED, in order), `@property overlaps -> List[MergeHunk]` (kind OVERLAP, in order), `@property has_overlap -> bool`, `@property engine_changes -> List[MergeHunk]` (the hunks whose `is_engine_change`).\n- Raises exceptions from the package `hscaffold.model.managed.merge.exception`:\n  - They are in the file `file_merge_exceptions.py`, and `__init__.py` re-exports them in a sorted `__all__`.\n  - `SEInvalidFileMergeException(SEInvalidModelException)` comes first.\n  - Then `SEFileMergeInvalidBaseText`, `SEFileMergeInvalidEngineText`, `SEFileMergeInvalidHunks`, `SEFileMergeInvalidPath` and `SEFileMergeInvalidTeamText`.\n\nModel exceptions are built like the existing ones, as in `SEFileMergeInvalidPath(f\"Invalid path: {value!r}.\", \"Must be ...\")`. `SEInvalidModelException` comes from `hscaffold.exception`. The models never log.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The pure three-way merge, its base folder and its errors",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/managed/three/__init__.py",
      "src/hscaffold/managed/three/way/__init__.py",
      "src/hscaffold/managed/three/way/merge/__init__.py",
      "src/hscaffold/managed/three/way/merge/merge.py",
      "src/hscaffold/managed/three/way/merge/exception/__init__.py",
      "src/hscaffold/managed/three/way/merge/exception/merge_errors.py",
      "src/hscaffold/managed/three/way/merge/base/__init__.py",
      "src/hscaffold/managed/three/way/merge/base/folder.py"
    ],
    "brief": "Build the package `src/hscaffold/managed/three/way/merge/`. It holds three things:\n- `ThreeWayMerge`: the pure line-based merge of the engine's previous render, the team's override and the engine's new render, built on `difflib`.\n- `MergeBaseFolder`: it reads and writes the bases in `.hscaffold/bases/`.\n- The error family `SEMergeError`.\n\nThe tests K02 and K03 wrote must pass.\n\nSpecifications applied:\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1, 2 and 5, and the measure (overrides changed by a merge: 0, overlaps resolved without an answer: 0).\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).\n- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).\n- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md): `managed/` holds the templates, the rendering, the manifest, the overrides and the drift.\n\nFollow `src/hscaffold/managed/override/folder.py`, its path checks and its errors, as the model for `MergeBaseFolder`. Follow `src/hscaffold/managed/override/exception/` for the error package.\n\nRules (AGENT.md):\n- One class per file, the two banners, async after sync.\n- Each class stores its own logger, taken as its last argument.\n- Lazy logs. Log at ERROR before each raise. No content is logged, only paths and counts.\n- Messages follow the `exception-and-log-messages` skill.\n- `encoding`-safe byte reads and writes.\n- No module-level code. Constants are ClassVars.\n- No `|` unions, no `Any`, Google docstrings, British English.\n- Everything must run on Linux, macOS and Windows: use `pathlib` paths and `\\n` normalisation.\n\nChange no test. A test that contradicts the interface is reported in `blocked_by`.\n\nInterface (the tests and the code meet on it): Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums`: `MergeHunkKind` (`MERGED = \"merged\"`, `OVERLAP = \"overlap\"`) and `OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk`, a frozen Pydantic model:\n  - Fields: `kind: MergeHunkKind`; `start_line: int` >= 1, the 1-based line of the base where the hunk starts (`len(base lines) + 1` for an insertion at the end); `base_lines`, `team_lines`, `engine_lines: List[str]`, each line with its `\\n`.\n  - `kept_lines -> List[str]`: MERGED gives `team_lines` when they differ from `base_lines`, else `engine_lines`. OVERLAP gives `team_lines`.\n  - `is_engine_change -> bool`.\n- `hscaffold.model.managed.merge.merge.FileMerge`, a frozen Pydantic model:\n  - Fields: `path: str`; `base_text`, `team_text`, `engine_text: str`; `hunks: List[MergeHunk]`, sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nPackage `hscaffold.managed.three.way.merge.exception`:\n- The file is src/hscaffold/managed/three/way/merge/exception/merge_errors.py. `__init__.py` re-exports the four in a sorted `__all__`.\n- `class SEMergeError(SEError)`: base class for every error raised while merging an overridden file three ways or keeping its base.\n- `class SEMergeBaseUnreadable(SEMergeError)`: a base leaves its folder, cannot be read or is not UTF-8.\n- `class SEMergeBaseUnwritable(SEMergeError)`: a base leaves its folder or cannot be written.\n- `class SEMergeChoicesInvalid(SEMergeError)`: more overlap choices than overlaps.\n- Built like `SEOverrideInvalid`: `SEMergeBaseUnreadable(cause: str, action: str)`, with `error.cause` holding the cause. `SEError` comes from `hscaffold.exception`.\n\nModule `hscaffold.managed.three.way.merge.merge`: `class ThreeWayMerge`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge`:\n  - Normalises `\\r\\n` and `\\r` to `\\n` and strips a leading BOM in the three texts, and stores the normalised texts in `base_text`, `team_text` and `engine_text`.\n  - Compares base to team and base to engine line by line (`difflib.SequenceMatcher` on lines kept with their ends).\n  - A region where only one side changed, or where both made the identical change, is one MERGED hunk.\n  - A region where both sides changed differently and their base ranges overlap or touch (the same insertion point included) is one OVERLAP hunk.\n  - Every region where a side differs from the base is a hunk, sorted by `start_line`.\n  - Pure: no disk access, and the same inputs give an equal `FileMerge`.\n- `def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str`:\n  - Rebuilds the text from `base_text`. Every MERGED hunk is replaced by its `kept_lines`.\n  - The n-th OVERLAP hunk is replaced by `team_lines` when `choices[n]` is TEAM or is missing, and by `engine_lines` when it is ENGINE.\n  - With no hunk it returns `team_text`.\n  - Raises `SEMergeChoicesInvalid` when `len(choices) > len(merge.overlaps)`.\n- `def unmerged(self, merge: FileMerge) -> List[MergeHunk]`: returns `merge.engine_changes`, the engine's changes a declined merge loses.\n- Guarantees:\n  - When no hunk overlaps, `resolve(merge)` holds the team's and the engine's changes.\n  - Team == base gives `resolve(...) == engine`, and engine == base gives `resolve(...) == team`.\n  - No content is logged, only paths and counts.\n\nModule `hscaffold.managed.three.way.merge.base.folder`: `class MergeBaseFolder`\n- `DEFAULT_FOLDER: ClassVar[str] = \".hscaffold/bases\"`. Attributes: `root: Path`, `path: Path` (`root / (folder or DEFAULT_FOLDER)`) and `logger: Logger`.\n- `def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- `def read(self, target: str) -> Optional[str]`:\n  - A `\\\\` in the target is read as `/`. Returns `None` when no base file exists, else the UTF-8 text with a leading BOM stripped.\n  - Raises `SEMergeBaseUnreadable` when the target is absolute, holds a `..` segment, resolves outside the folder, or the file cannot be read or is not UTF-8.\n- `def save(self, target: str, text: str) -> None`:\n  - Writes `text.encode(\"utf-8\")` at `path / target`, creating the parent folders. No BOM is written, and the line ends stay as given.\n  - Raises `SEMergeBaseUnwritable` when the target leaves the folder or the file cannot be written.\n- It never touches `.hscaffold/overrides/`, and logs paths only.",
    "done_when": "`uv run pytest tests/managed/three/way/merge -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/managed tests/managed` report nothing.",
    "interface": "Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums`: `MergeHunkKind` (`MERGED = \"merged\"`, `OVERLAP = \"overlap\"`) and `OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk`, a frozen Pydantic model:\n  - Fields: `kind: MergeHunkKind`; `start_line: int` >= 1, the 1-based line of the base where the hunk starts (`len(base lines) + 1` for an insertion at the end); `base_lines`, `team_lines`, `engine_lines: List[str]`, each line with its `\\n`.\n  - `kept_lines -> List[str]`: MERGED gives `team_lines` when they differ from `base_lines`, else `engine_lines`. OVERLAP gives `team_lines`.\n  - `is_engine_change -> bool`.\n- `hscaffold.model.managed.merge.merge.FileMerge`, a frozen Pydantic model:\n  - Fields: `path: str`; `base_text`, `team_text`, `engine_text: str`; `hunks: List[MergeHunk]`, sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nPackage `hscaffold.managed.three.way.merge.exception`:\n- The file is src/hscaffold/managed/three/way/merge/exception/merge_errors.py. `__init__.py` re-exports the four in a sorted `__all__`.\n- `class SEMergeError(SEError)`: base class for every error raised while merging an overridden file three ways or keeping its base.\n- `class SEMergeBaseUnreadable(SEMergeError)`: a base leaves its folder, cannot be read or is not UTF-8.\n- `class SEMergeBaseUnwritable(SEMergeError)`: a base leaves its folder or cannot be written.\n- `class SEMergeChoicesInvalid(SEMergeError)`: more overlap choices than overlaps.\n- Built like `SEOverrideInvalid`: `SEMergeBaseUnreadable(cause: str, action: str)`, with `error.cause` holding the cause. `SEError` comes from `hscaffold.exception`.\n\nModule `hscaffold.managed.three.way.merge.merge`: `class ThreeWayMerge`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def merge(self, path: str, base: str, team: str, engine: str) -> FileMerge`:\n  - Normalises `\\r\\n` and `\\r` to `\\n` and strips a leading BOM in the three texts, and stores the normalised texts in `base_text`, `team_text` and `engine_text`.\n  - Compares base to team and base to engine line by line (`difflib.SequenceMatcher` on lines kept with their ends).\n  - A region where only one side changed, or where both made the identical change, is one MERGED hunk.\n  - A region where both sides changed differently and their base ranges overlap or touch (the same insertion point included) is one OVERLAP hunk.\n  - Every region where a side differs from the base is a hunk, sorted by `start_line`.\n  - Pure: no disk access, and the same inputs give an equal `FileMerge`.\n- `def resolve(self, merge: FileMerge, choices: Sequence[OverlapChoice] = ()) -> str`:\n  - Rebuilds the text from `base_text`. Every MERGED hunk is replaced by its `kept_lines`.\n  - The n-th OVERLAP hunk is replaced by `team_lines` when `choices[n]` is TEAM or is missing, and by `engine_lines` when it is ENGINE.\n  - With no hunk it returns `team_text`.\n  - Raises `SEMergeChoicesInvalid` when `len(choices) > len(merge.overlaps)`.\n- `def unmerged(self, merge: FileMerge) -> List[MergeHunk]`: returns `merge.engine_changes`, the engine's changes a declined merge loses.\n- Guarantees:\n  - When no hunk overlaps, `resolve(merge)` holds the team's and the engine's changes.\n  - Team == base gives `resolve(...) == engine`, and engine == base gives `resolve(...) == team`.\n  - No content is logged, only paths and counts.\n\nModule `hscaffold.managed.three.way.merge.base.folder`: `class MergeBaseFolder`\n- `DEFAULT_FOLDER: ClassVar[str] = \".hscaffold/bases\"`. Attributes: `root: Path`, `path: Path` (`root / (folder or DEFAULT_FOLDER)`) and `logger: Logger`.\n- `def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n- `def read(self, target: str) -> Optional[str]`:\n  - A `\\\\` in the target is read as `/`. Returns `None` when no base file exists, else the UTF-8 text with a leading BOM stripped.\n  - Raises `SEMergeBaseUnreadable` when the target is absolute, holds a `..` segment, resolves outside the folder, or the file cannot be read or is not UTF-8.\n- `def save(self, target: str, text: str) -> None`:\n  - Writes `text.encode(\"utf-8\")` at `path / target`, creating the parent folders. No BOM is written, and the line ends stay as given.\n  - Raises `SEMergeBaseUnwritable` when the target leaves the folder or the file cannot be written.\n- It never touches `.hscaffold/overrides/`, and logs paths only.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "Parse the three-way override header",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08"
    ],
    "files": [
      "src/hscaffold/managed/override/merge/merge.py"
    ],
    "brief": "Teach `OverrideMerge` the opt-in header `hscaffold-override: three-way`. `parse` returns an override of mode THREE_WAY, and `merge_override` renders it as a REPLACE override, so that the managed file stays the override until the person confirms a merge. The tests K04 wrote must pass, and every existing test of `tests/managed/override/` must pass unchanged.\n\nSpecifications applied:\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 and 6.\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).\n- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).\n- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nShare the comment wrapping between `header` and `three_way_header` through a private helper. Add the THREE_WAY case to the `match override.mode` of `merge_override`. Update the class docstring's `Attributes:` with the new ClassVar.\n\nRules: AGENT.md (banners, docstrings, lazy logs, `match`/`case` on enums, no `|` unions, British English). Change no test.\n\nInterface (the tests and the code meet on it): Model, changed by the models task: `hscaffold.model.managed.override.enums.OverrideMode` gains `THREE_WAY = \"three-way\"` beside `EXTEND = \"extend\"` and `REPLACE = \"replace\"`. `hscaffold.model.managed.override.override.Override(path, mode, content)` is otherwise unchanged.\n\nModule `hscaffold.managed.override.merge.merge`, the existing `class OverrideMerge`, changed:\n- `THREE_WAY_TEXT: ClassVar[str] = \"hscaffold-override: three-way\"`\n- `def three_way_header(self, path: str) -> str`: wrapped in a comment as `header()` does:\n  - `\"<!-- hscaffold-override: three-way -->\"` for `.md`, `.markdown`, `.html` and `.xml`.\n  - `\"// hscaffold-override: three-way\"` for `.json`, `.jsonc`, `.js` and `.ts`.\n  - `\"# hscaffold-override: three-way\"` otherwise.\n  - No line end.\n- `def parse(self, path: str, text: str) -> Override`: unchanged for every other text.\n  - After the BOM is stripped and the line ends are normalised to `\\n`, a first line whose `rstrip()` equals `three_way_header(path)` gives `Override(path=path, mode=OverrideMode.THREE_WAY, content=<the text after the first line, \"\" when none>)`.\n  - Raises `SEOverrideInvalid` as before.\n- `def merge_override(self, generated: str, override: Override) -> str`: a THREE_WAY override returns `override.content` exactly as REPLACE does.\n  - JSON and YAML content is checked, and `SEOverrideInvalid` is raised when it is invalid.\n  - The managed file stays the override until the person confirms a merge.\n- Unchanged: `HEADER_TEXT = \"hscaffold-override: extend\"`, `header(path)` and `target_format(path)`.\n- `SEOverrideInvalid` comes from `hscaffold.managed.override.exception`.",
    "done_when": "`uv run pytest tests/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/managed/override` report nothing.",
    "interface": "Model, changed by the models task: `hscaffold.model.managed.override.enums.OverrideMode` gains `THREE_WAY = \"three-way\"` beside `EXTEND = \"extend\"` and `REPLACE = \"replace\"`. `hscaffold.model.managed.override.override.Override(path, mode, content)` is otherwise unchanged.\n\nModule `hscaffold.managed.override.merge.merge`, the existing `class OverrideMerge`, changed:\n- `THREE_WAY_TEXT: ClassVar[str] = \"hscaffold-override: three-way\"`\n- `def three_way_header(self, path: str) -> str`: wrapped in a comment as `header()` does:\n  - `\"<!-- hscaffold-override: three-way -->\"` for `.md`, `.markdown`, `.html` and `.xml`.\n  - `\"// hscaffold-override: three-way\"` for `.json`, `.jsonc`, `.js` and `.ts`.\n  - `\"# hscaffold-override: three-way\"` otherwise.\n  - No line end.\n- `def parse(self, path: str, text: str) -> Override`: unchanged for every other text.\n  - After the BOM is stripped and the line ends are normalised to `\\n`, a first line whose `rstrip()` equals `three_way_header(path)` gives `Override(path=path, mode=OverrideMode.THREE_WAY, content=<the text after the first line, \"\" when none>)`.\n  - Raises `SEOverrideInvalid` as before.\n- `def merge_override(self, generated: str, override: Override) -> str`: a THREE_WAY override returns `override.content` exactly as REPLACE does.\n  - JSON and YAML content is checked, and `SEOverrideInvalid` is raised when it is invalid.\n  - The managed file stays the override until the person confirms a merge.\n- Unchanged: `HEADER_TEXT = \"hscaffold-override: extend\"`, `header(path)` and `target_format(path)`.\n- `SEOverrideInvalid` comes from `hscaffold.managed.override.exception`.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The merge block of the upgrade preview",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/preview/merge.py"
    ],
    "brief": "Write `MergeScreen` in `src/hscaffold/module/lifecycle/preview/merge.py`. It is the \"Merged three ways\" block of the upgrade preview: each merged file with its merged and its overlapping hunks, both sides of an overlap with the team's text first, and the engine's changes a declined merge leaves out. The tests K05 wrote must pass.\n\nSpecifications applied:\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 2 and 3.\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).\n- REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md).\n- UC-F3-01 A8 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).\n- The mock-up of S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).\n\nFollow `src/hscaffold/module/lifecycle/preview/screen.py` (`PreviewScreen`): print only through the console, and leave `PreviewScreen` unchanged.\n\nRules: AGENT.md (one class per file, banners, docstrings with every attribute, lazy logs at DEBUG and INFO, no content in logs, no `|` unions, British English). Change no test.\n\nInterface (the tests and the code meet on it): Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums.MergeHunkKind`: `MERGED = \"merged\"`, `OVERLAP = \"overlap\"`.\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk(kind: MergeHunkKind, start_line: int, base_lines: List[str] = [], team_lines: List[str] = [], engine_lines: List[str] = [])`:\n  - A frozen model. `start_line` is the 1-based line in the base, and each line keeps its `\\n`.\n  - Properties: `kept_lines -> List[str]` and `is_engine_change -> bool` (`engine_lines != base_lines`).\n- `hscaffold.model.managed.merge.merge.FileMerge(path: str, base_text: str = \"\", team_text: str = \"\", engine_text: str = \"\", hunks: List[MergeHunk] = [])`:\n  - A frozen model, with its hunks sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nModule `hscaffold.module.lifecycle.preview.merge`: `class MergeScreen(TerminalView[Sequence[FileMerge]])`, with `TerminalView` from `hscaffold.terminal.view.view`:\n- `TITLE: ClassVar[str] = \"Merged three ways\"`\n- `MERGED_LINE: ClassVar[str] = \"merged  {path}  line {line}: the engine's change kept with yours\"`\n- `OVERLAP_LINE: ClassVar[str] = \"overlap  {path}  line {line}: keep your text (recommended), or take the engine's\"`\n- `UNMERGED_LINE: ClassVar[str] = \"unmerged  {path}  line {line}: the engine's change was not merged\"`\n- `TEAM_SIDE: ClassVar[str] = \"Your text, line {line}:\"`\n- `ENGINE_SIDE: ClassVar[str] = \"The engine's text, line {line}:\"`\n- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`: `super().__init__(console)`, and it stores its own logger.\n- `def display(self, shown: Sequence[FileMerge]) -> None`:\n  - Prints nothing for an empty sequence.\n  - Otherwise prints `console.text(TITLE)`. Then, for each `FileMerge` in order and each of its hunks in `start_line` order, it prints:\n    - `console.line(LineKind.RUNNING, MERGED_LINE.format(path=merge.path, line=hunk.start_line))` for a MERGED hunk whose `is_engine_change` is True. A team-only hunk is the override and is not printed.\n    - `console.line(LineKind.WARNING, OVERLAP_LINE.format(...))` for an OVERLAP hunk.\n- `def display_overlap(self, merge: FileMerge, hunk: MergeHunk) -> None`:\n  - Prints `console.text(TEAM_SIDE.format(line=hunk.start_line))`, then each of `hunk.team_lines` with its `\\n` stripped through `console.text`.\n  - Then prints `console.text(ENGINE_SIDE.format(line=hunk.start_line))` and each of `hunk.engine_lines` the same way.\n- `def display_unmerged(self, merge: FileMerge) -> None`: prints `console.line(LineKind.INFORMATION, UNMERGED_LINE.format(path=merge.path, line=hunk.start_line))` for each hunk of `merge.engine_changes`.\n- Logs counts and paths, never the content of a line.\n\n`LineKind` comes from `hscaffold.terminal.theme.enums`, and `TerminalConsole` from `hscaffold.terminal.console.console`.",
    "done_when": "`uv run pytest tests/lifecycle/preview -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/module/lifecycle/preview tests/lifecycle/preview` report nothing.",
    "interface": "Models used, built by the models task (read only here):\n- `hscaffold.model.managed.merge.enums.MergeHunkKind`: `MERGED = \"merged\"`, `OVERLAP = \"overlap\"`.\n- `hscaffold.model.managed.merge.hunk.hunk.MergeHunk(kind: MergeHunkKind, start_line: int, base_lines: List[str] = [], team_lines: List[str] = [], engine_lines: List[str] = [])`:\n  - A frozen model. `start_line` is the 1-based line in the base, and each line keeps its `\\n`.\n  - Properties: `kept_lines -> List[str]` and `is_engine_change -> bool` (`engine_lines != base_lines`).\n- `hscaffold.model.managed.merge.merge.FileMerge(path: str, base_text: str = \"\", team_text: str = \"\", engine_text: str = \"\", hunks: List[MergeHunk] = [])`:\n  - A frozen model, with its hunks sorted by `start_line`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap -> bool`, `engine_changes`.\n\nModule `hscaffold.module.lifecycle.preview.merge`: `class MergeScreen(TerminalView[Sequence[FileMerge]])`, with `TerminalView` from `hscaffold.terminal.view.view`:\n- `TITLE: ClassVar[str] = \"Merged three ways\"`\n- `MERGED_LINE: ClassVar[str] = \"merged  {path}  line {line}: the engine's change kept with yours\"`\n- `OVERLAP_LINE: ClassVar[str] = \"overlap  {path}  line {line}: keep your text (recommended), or take the engine's\"`\n- `UNMERGED_LINE: ClassVar[str] = \"unmerged  {path}  line {line}: the engine's change was not merged\"`\n- `TEAM_SIDE: ClassVar[str] = \"Your text, line {line}:\"`\n- `ENGINE_SIDE: ClassVar[str] = \"The engine's text, line {line}:\"`\n- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`: `super().__init__(console)`, and it stores its own logger.\n- `def display(self, shown: Sequence[FileMerge]) -> None`:\n  - Prints nothing for an empty sequence.\n  - Otherwise prints `console.text(TITLE)`. Then, for each `FileMerge` in order and each of its hunks in `start_line` order, it prints:\n    - `console.line(LineKind.RUNNING, MERGED_LINE.format(path=merge.path, line=hunk.start_line))` for a MERGED hunk whose `is_engine_change` is True. A team-only hunk is the override and is not printed.\n    - `console.line(LineKind.WARNING, OVERLAP_LINE.format(...))` for an OVERLAP hunk.\n- `def display_overlap(self, merge: FileMerge, hunk: MergeHunk) -> None`:\n  - Prints `console.text(TEAM_SIDE.format(line=hunk.start_line))`, then each of `hunk.team_lines` with its `\\n` stripped through `console.text`.\n  - Then prints `console.text(ENGINE_SIDE.format(line=hunk.start_line))` and each of `hunk.engine_lines` the same way.\n- `def display_unmerged(self, merge: FileMerge) -> None`: prints `console.line(LineKind.INFORMATION, UNMERGED_LINE.format(path=merge.path, line=hunk.start_line))` for each hunk of `merge.engine_changes`.\n- Logs counts and paths, never the content of a line.\n\n`LineKind` comes from `hscaffold.terminal.theme.enums`, and `TerminalConsole` from `hscaffold.terminal.console.console`.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "README of model/managed/ with the merge models",
    "agent": "doc-writer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/model/managed/README.md",
      "src/hscaffold/model/managed/.graphify/graph.svg",
      "src/hscaffold/model/managed/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/model/managed/README.md` for the new models of `merge/` and the new override mode `three-way`, then redraw its graph (TKT-29).\n\nThe models to describe:\n- `FileMerge` and `MergeHunk`, with the exceptions of each.\n- The enums `MergeHunkKind` and `OverlapChoice`.\n- `OverrideMode.THREE_WAY`.\n\nAdd them to the layout table and the Mermaid diagram.\n\nSpecifications to link:\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)\n- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)\n\nWrite them as relative links from the README.\n\nUse the `readme` skill for the shape. Redraw with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/managed`. Write plain British English. Do not touch the container README `src/hscaffold/model/README.md`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/managed` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The upgrade's merge step and the raw render",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/upgrade/merge/__init__.py",
      "src/hscaffold/module/lifecycle/upgrade/merge/merge.py",
      "src/hscaffold/module/lifecycle/upgrade/scope_render.py"
    ],
    "brief": "Write two things:\n- `UpgradeMerge` in `src/hscaffold/module/lifecycle/upgrade/merge/merge.py`: it finds the three-way overrides of a scope, merges each with its base and the engine's new render, and records the bases that are missing.\n- `ScopeRender.render_raw`: the render of a scope before any override is merged.\n\nThe tests K06 wrote must pass, and every existing test of `tests/lifecycle/upgrade/` must pass unchanged.\n\nSpecifications applied:\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1, 5 and 6, and the measure.\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).\n- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).\n- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).\n- REQ-T07-03 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nIn `scope_render.py`, `render` and `render_raw` share the rendering loop through a private helper. Keep `render`'s result byte for byte.\n\nRules: AGENT.md:\n- Each class stores its own logger, last argument.\n- `src/` never passes a logger when it creates a class.\n- WARNING for a skipped override or base, ERROR before a raise.\n- No content logged.\n- `match`/`case` on `OverrideMode`.\n- Banners, docstrings, no `|` unions, British English.\n\nChange no test.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.scope_render`, the existing `class ScopeRender`, with one new public method:\n- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`:\n  - Returns the rendered text of every managed file of the scope, keyed by its path, before any override is merged. The paths are the same as those of `render()`.\n  - It writes nothing.\n- `render(config, chosen) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]` keeps its signature and its result.\n\nModule `hscaffold.module.lifecycle.upgrade.merge.merge`: `class UpgradeMerge`\n- Attributes: `scope_root: Path`, `overrides: OverrideFolder`, `bases: MergeBaseFolder`, `merge: ThreeWayMerge` and `logger: Logger`.\n- `def __init__(self, scope_root: Path, overrides: Optional[OverrideFolder] = None, bases: Optional[MergeBaseFolder] = None, merge: Optional[ThreeWayMerge] = None, logger: Optional[Logger] = None) -> None`: the defaults are `OverrideFolder(scope_root)`, `MergeBaseFolder(scope_root)` and `ThreeWayMerge()`.\n- `def merges(self, raw: Mapping[str, str]) -> List[FileMerge]`:\n  - For each path of `raw`, sorted, it reads the override with `overrides.read(path)`.\n  - It keeps the path only when the override's mode is `OverrideMode.THREE_WAY`, `bases.read(path)` returns a base, and that base, line ends normalised to `\\n`, differs from `raw[path]` normalised the same way.\n  - For a kept path it returns `merge.merge(path, base, override.content, raw[path])`.\n  - `SEOverrideInvalid` or `SEMergeBaseUnreadable` skips the path with a WARNING log, and the file stays the override.\n  - It only reads.\n- `def save_missing_bases(self, raw: Mapping[str, str]) -> List[str]`:\n  - For each path of `raw`, sorted, whose override is THREE_WAY and has no base yet, it calls `bases.save(path, raw[path])`.\n  - Returns the saved paths, sorted.\n  - It never rewrites an existing base, and never writes the overrides folder.\n  - Raises `SEMergeBaseUnwritable`.\n\nNames it uses, pinned by other tasks:\n- `hscaffold.managed.override.folder.OverrideFolder(root).read(target) -> Optional[Override]` raises `SEOverrideInvalid`, from `hscaffold.managed.override.exception`. Its folder is `.hscaffold/overrides`.\n- A three-way override file's first line is the header:\n  - `\"<!-- hscaffold-override: three-way -->\"` for a `.md` target.\n  - `\"// hscaffold-override: three-way\"` for `.json` and `.js`.\n  - `\"# hscaffold-override: three-way\"` otherwise.\n  - The rest of the file is the team's whole file, which `Override.content` holds.\n- `hscaffold.model.managed.override.enums.OverrideMode.THREE_WAY = \"three-way\"`.\n- `hscaffold.managed.three.way.merge.base.folder.MergeBaseFolder(root)`:\n  - `DEFAULT_FOLDER = \".hscaffold/bases\"`.\n  - `read(target) -> Optional[str]` raises `SEMergeBaseUnreadable`, and `save(target, text) -> None` raises `SEMergeBaseUnwritable`. Both come from `hscaffold.managed.three.way.merge.exception`.\n- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().merge(path, base, team, engine) -> FileMerge`.\n- `hscaffold.model.managed.merge.merge.FileMerge`:\n  - Fields: `path`, `base_text`, `team_text`, `engine_text` and `hunks`. The texts are normalised to `\\n`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap` and `engine_changes`. UpgradeMerge lives in its own folder, upgrade/merge/merge.py, so that it does not sit beside UpgradeDiff (one-class-per-entity); diff.py and UpgradeDiff are not changed by this ticket.",
    "done_when": "`uv run pytest tests/lifecycle/upgrade -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/module/lifecycle/upgrade tests/lifecycle/upgrade` report nothing.",
    "interface": "Module `hscaffold.module.lifecycle.upgrade.scope_render`, the existing `class ScopeRender`, with one new public method:\n- `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> Dict[str, str]`:\n  - Returns the rendered text of every managed file of the scope, keyed by its path, before any override is merged. The paths are the same as those of `render()`.\n  - It writes nothing.\n- `render(config, chosen) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]` keeps its signature and its result.\n\nModule `hscaffold.module.lifecycle.upgrade.merge.merge`: `class UpgradeMerge`\n- Attributes: `scope_root: Path`, `overrides: OverrideFolder`, `bases: MergeBaseFolder`, `merge: ThreeWayMerge` and `logger: Logger`.\n- `def __init__(self, scope_root: Path, overrides: Optional[OverrideFolder] = None, bases: Optional[MergeBaseFolder] = None, merge: Optional[ThreeWayMerge] = None, logger: Optional[Logger] = None) -> None`: the defaults are `OverrideFolder(scope_root)`, `MergeBaseFolder(scope_root)` and `ThreeWayMerge()`.\n- `def merges(self, raw: Mapping[str, str]) -> List[FileMerge]`:\n  - For each path of `raw`, sorted, it reads the override with `overrides.read(path)`.\n  - It keeps the path only when the override's mode is `OverrideMode.THREE_WAY`, `bases.read(path)` returns a base, and that base, line ends normalised to `\\n`, differs from `raw[path]` normalised the same way.\n  - For a kept path it returns `merge.merge(path, base, override.content, raw[path])`.\n  - `SEOverrideInvalid` or `SEMergeBaseUnreadable` skips the path with a WARNING log, and the file stays the override.\n  - It only reads.\n- `def save_missing_bases(self, raw: Mapping[str, str]) -> List[str]`:\n  - For each path of `raw`, sorted, whose override is THREE_WAY and has no base yet, it calls `bases.save(path, raw[path])`.\n  - Returns the saved paths, sorted.\n  - It never rewrites an existing base, and never writes the overrides folder.\n  - Raises `SEMergeBaseUnwritable`.\n\nNames it uses, pinned by other tasks:\n- `hscaffold.managed.override.folder.OverrideFolder(root).read(target) -> Optional[Override]` raises `SEOverrideInvalid`, from `hscaffold.managed.override.exception`. Its folder is `.hscaffold/overrides`.\n- A three-way override file's first line is the header:\n  - `\"<!-- hscaffold-override: three-way -->\"` for a `.md` target.\n  - `\"// hscaffold-override: three-way\"` for `.json` and `.js`.\n  - `\"# hscaffold-override: three-way\"` otherwise.\n  - The rest of the file is the team's whole file, which `Override.content` holds.\n- `hscaffold.model.managed.override.enums.OverrideMode.THREE_WAY = \"three-way\"`.\n- `hscaffold.managed.three.way.merge.base.folder.MergeBaseFolder(root)`:\n  - `DEFAULT_FOLDER = \".hscaffold/bases\"`.\n  - `read(target) -> Optional[str]` raises `SEMergeBaseUnreadable`, and `save(target, text) -> None` raises `SEMergeBaseUnwritable`. Both come from `hscaffold.managed.three.way.merge.exception`.\n- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().merge(path, base, team, engine) -> FileMerge`.\n- `hscaffold.model.managed.merge.merge.FileMerge`:\n  - Fields: `path`, `base_text`, `team_text`, `engine_text` and `hunks`. The texts are normalised to `\\n`.\n  - Properties: `merged_hunks`, `overlaps`, `has_overlap` and `engine_changes`.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "README of managed/ with the three-way merge",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/managed/README.md",
      "src/hscaffold/managed/.graphify/graph.svg",
      "src/hscaffold/managed/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/managed/README.md` for the new package `three/way/merge/` and for the three-way override header of `override/merge/`, then redraw its graph (TKT-29).\n\nWhat the README must cover:\n- The three-way merge of an overridden managed file.\n- What the base is and where it is kept (`.hscaffold/bases/<path>`).\n- How an override opts in: the first line `<!-- hscaffold-override: three-way -->` for Markdown, `// ...` for JSON and JS, `# ...` otherwise.\n- That an overlap is never resolved silently.\n- That the override file is never written.\n\nAdd the new folders to the layout table and the Mermaid diagram.\n\nSpecifications to link:\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)\n- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)\n- E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)\n- Repository layout (docs/specs/03-technical/repository-layout.md)\n\nWrite them as relative links from the README.\n\nUse the `readme` skill (`.claude/skills/readme/`) for the shape. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed`. Write plain British English, with no em dash. Do not touch the container READMEs (`src/hscaffold/README.md`).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "The upgrade flow merges three-way overrides",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/upgrade/upgrade.py"
    ],
    "brief": "Wire the three-way merge into `Upgrade._upgrade_scope` and `_apply`. The flow must:\n- Show the merge block after the preview.\n- Ask per file, then per overlap, with the team's text first and recommended.\n- With `--yes`, keep the team's text at an overlap, name the file and exit 1.\n- On decline or with no terminal, list the unmerged engine changes and write nothing without approval.\n- Record missing bases only with a confirmed write.\n- Never write the override file.\n\nThe tests K07 wrote must pass, and every existing test of `tests/lifecycle/` must pass unchanged.\n\nSpecifications applied:\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): its examples table. With `--yes`, the BR-F3-10 row is taken.\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): criteria 1 to 6.\n- BR-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n- UC-F3-01 A8 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).\n- UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md).\n- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md): the manifest hash is that of the written merged text, through `Generation`.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nKeep the method small: split it into private helpers under \"Internal Helpers Methods\" (offered merges, questions, resolution). Update the class docstring's `Attributes:` with the new ClassVars.\n\nRules: AGENT.md:\n- `match`/`case` on `ConfirmAnswer`.\n- Lazy logs, no content logged.\n- No logger passed when creating `UpgradeMerge`, `MergeScreen`, `ThreeWayMerge` or prompts.\n- Banners, docstrings with `Raises:` (add `SEMergeBaseUnwritable` where `_apply` may raise it).\n- No `|` unions, British English.\n\nChange no test.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.upgrade.upgrade`, the existing `class Upgrade(LifecycleFlow)`. Its constructor `Upgrade(roots, engine_version, scope=None, dry_run=False, assume_yes=False, toolset=None, console=None, logger=None)` and `upgrade() -> ExitCode` are unchanged.\n\nNew ClassVars:\n- `MERGE_QUESTION: ClassVar[str] = \"Merge the engine's changes into {path}?\"`\n- `OVERLAP_QUESTION: ClassVar[str] = \"Line {line} of {path}: keep your text or take the engine's?\"`\n- `OVERLAP_KEPT: ClassVar[str] = \"Kept your text where the engine's change overlaps it: {path}.\"`\n\nBehaviour of each scope:\n1. `files, overrides = ScopeRender(...).render(config, scope)`, `raw = ScopeRender(...).render_raw(config, scope)` and `merges = UpgradeMerge(root).merges(raw)`.\n2. Two kinds of merge are never offered:\n   - A merge whose path the diff marks DRIFTED.\n   - A merge already taken before. Its text resolved with every overlap on the team's side (`ThreeWayMerge().resolve(merge)`) equals the disk bytes decoded as UTF-8. Its content replaces the render's in `files` before `UpgradeDiff.compare`, so the file shows as unchanged.\n3. `PreviewScreen(COMMAND, console).display(preview)`, then `MergeScreen(console).display(offered merges)`.\n4. With `dry_run`, or with `preview.is_up_to_date` and no offered merge, nothing is written and the scope returns `ExitCode.SUCCESS`.\n5. Without `assume_yes`, the questions come in this order:\n   - The existing per-file REPLACE_QUESTION of drifted files first.\n   - Then, for each offered merge in path order, `ConfirmPrompt(console, MERGE_QUESTION.format(path=merge.path), YES_OPTION, default=False).ask()`.\n   - On YES, for each overlap in order: `MergeScreen.display_overlap(merge, hunk)`, then `ChoicePrompt(console, OVERLAP_QUESTION.format(line=hunk.start_line, path=merge.path), YES_OPTION, [OverlapChoice.TEAM.value, OverlapChoice.ENGINE.value], default=OverlapChoice.TEAM.value).ask()`, whose answer is `\"team\"` or `\"engine\"`.\n   - On NO or UNATTENDED: `MergeScreen.display_unmerged(merge)`, and the file stays the override.\n   - Then the existing WRITE_QUESTION. Its UNATTENDED, NO and YES outcomes are unchanged.\n6. With `assume_yes`, every offered merge is taken with every overlap on the team's side. Each file with an overlap is named with `console.line(LineKind.WARNING, OVERLAP_KEPT.format(path=merge.path))`.\n7. On writing:\n   - The resolved text of each accepted merge (UTF-8 bytes) replaces the render's content in the batch given to `Generation.generate`. It is written even when the preview marks the file unchanged.\n   - Then `UpgradeMerge(root).save_missing_bases(raw)` records the base of each three-way override that has none.\n   - The done sentence is unchanged when no merge is written, and ends with `\" Merged: {n}.\"` when n merges are written.\n8. The exit code is FAILURE in three cases, SUCCESS otherwise:\n   - A drifted file is skipped (as before).\n   - Nothing is written for lack of a terminal (as before).\n   - `assume_yes` kept the team's text at an overlap.\n   - A declined write stays SUCCESS, with nothing written.\n\nGuarantees:\n- The override file under `.hscaffold/overrides/` is byte-identical after any run.\n- With no three-way override, every existing test of `tests/lifecycle` passes unchanged.\n- Nothing is written, bases included, without the write confirmation or `--yes`.\n\nNames it uses, pinned by other tasks:\n- `hscaffold.module.lifecycle.upgrade.merge.merge.UpgradeMerge(scope_root)` with `merges(raw: Mapping[str, str]) -> List[FileMerge]` and `save_missing_bases(raw) -> List[str]`.\n- `ScopeRender.render_raw(config, chosen=None) -> Dict[str, str]`.\n- `hscaffold.module.lifecycle.preview.merge.MergeScreen(console)` with `display(Sequence[FileMerge])`, `display_overlap(merge, hunk)` and `display_unmerged(merge)`, and its constants:\n  - `TITLE = \"Merged three ways\"`\n  - `MERGED_LINE = \"merged  {path}  line {line}: the engine's change kept with yours\"`\n  - `OVERLAP_LINE = \"overlap  {path}  line {line}: keep your text (recommended), or take the engine's\"`\n  - `UNMERGED_LINE = \"unmerged  {path}  line {line}: the engine's change was not merged\"`\n  - `TEAM_SIDE = \"Your text, line {line}:\"`\n  - `ENGINE_SIDE = \"The engine's text, line {line}:\"`\n- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().resolve(merge, choices: Sequence[OverlapChoice] = ()) -> str`.\n- `hscaffold.model.managed.merge.enums.OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices, default=None)`.\n- `FileMerge` with `path`, `hunks`, `overlaps`, `has_overlap` and `engine_changes`. `MergeHunk` with `start_line`, `team_lines` and `engine_lines`.\n- The three-way override is the file `.hscaffold/overrides/<path>`: its first line is `\"<!-- hscaffold-override: three-way -->\"` for a `.md` target, and the rest is the team's whole file.\n- The base is the file `.hscaffold/bases/<path>`.",
    "done_when": "`uv run pytest tests/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/module/lifecycle tests/lifecycle` report nothing.",
    "interface": "Module `hscaffold.module.lifecycle.upgrade.upgrade`, the existing `class Upgrade(LifecycleFlow)`. Its constructor `Upgrade(roots, engine_version, scope=None, dry_run=False, assume_yes=False, toolset=None, console=None, logger=None)` and `upgrade() -> ExitCode` are unchanged.\n\nNew ClassVars:\n- `MERGE_QUESTION: ClassVar[str] = \"Merge the engine's changes into {path}?\"`\n- `OVERLAP_QUESTION: ClassVar[str] = \"Line {line} of {path}: keep your text or take the engine's?\"`\n- `OVERLAP_KEPT: ClassVar[str] = \"Kept your text where the engine's change overlaps it: {path}.\"`\n\nBehaviour of each scope:\n1. `files, overrides = ScopeRender(...).render(config, scope)`, `raw = ScopeRender(...).render_raw(config, scope)` and `merges = UpgradeMerge(root).merges(raw)`.\n2. Two kinds of merge are never offered:\n   - A merge whose path the diff marks DRIFTED.\n   - A merge already taken before. Its text resolved with every overlap on the team's side (`ThreeWayMerge().resolve(merge)`) equals the disk bytes decoded as UTF-8. Its content replaces the render's in `files` before `UpgradeDiff.compare`, so the file shows as unchanged.\n3. `PreviewScreen(COMMAND, console).display(preview)`, then `MergeScreen(console).display(offered merges)`.\n4. With `dry_run`, or with `preview.is_up_to_date` and no offered merge, nothing is written and the scope returns `ExitCode.SUCCESS`.\n5. Without `assume_yes`, the questions come in this order:\n   - The existing per-file REPLACE_QUESTION of drifted files first.\n   - Then, for each offered merge in path order, `ConfirmPrompt(console, MERGE_QUESTION.format(path=merge.path), YES_OPTION, default=False).ask()`.\n   - On YES, for each overlap in order: `MergeScreen.display_overlap(merge, hunk)`, then `ChoicePrompt(console, OVERLAP_QUESTION.format(line=hunk.start_line, path=merge.path), YES_OPTION, [OverlapChoice.TEAM.value, OverlapChoice.ENGINE.value], default=OverlapChoice.TEAM.value).ask()`, whose answer is `\"team\"` or `\"engine\"`.\n   - On NO or UNATTENDED: `MergeScreen.display_unmerged(merge)`, and the file stays the override.\n   - Then the existing WRITE_QUESTION. Its UNATTENDED, NO and YES outcomes are unchanged.\n6. With `assume_yes`, every offered merge is taken with every overlap on the team's side. Each file with an overlap is named with `console.line(LineKind.WARNING, OVERLAP_KEPT.format(path=merge.path))`.\n7. On writing:\n   - The resolved text of each accepted merge (UTF-8 bytes) replaces the render's content in the batch given to `Generation.generate`. It is written even when the preview marks the file unchanged.\n   - Then `UpgradeMerge(root).save_missing_bases(raw)` records the base of each three-way override that has none.\n   - The done sentence is unchanged when no merge is written, and ends with `\" Merged: {n}.\"` when n merges are written.\n8. The exit code is FAILURE in three cases, SUCCESS otherwise:\n   - A drifted file is skipped (as before).\n   - Nothing is written for lack of a terminal (as before).\n   - `assume_yes` kept the team's text at an overlap.\n   - A declined write stays SUCCESS, with nothing written.\n\nGuarantees:\n- The override file under `.hscaffold/overrides/` is byte-identical after any run.\n- With no three-way override, every existing test of `tests/lifecycle` passes unchanged.\n- Nothing is written, bases included, without the write confirmation or `--yes`.\n\nNames it uses, pinned by other tasks:\n- `hscaffold.module.lifecycle.upgrade.merge.merge.UpgradeMerge(scope_root)` with `merges(raw: Mapping[str, str]) -> List[FileMerge]` and `save_missing_bases(raw) -> List[str]`.\n- `ScopeRender.render_raw(config, chosen=None) -> Dict[str, str]`.\n- `hscaffold.module.lifecycle.preview.merge.MergeScreen(console)` with `display(Sequence[FileMerge])`, `display_overlap(merge, hunk)` and `display_unmerged(merge)`, and its constants:\n  - `TITLE = \"Merged three ways\"`\n  - `MERGED_LINE = \"merged  {path}  line {line}: the engine's change kept with yours\"`\n  - `OVERLAP_LINE = \"overlap  {path}  line {line}: keep your text (recommended), or take the engine's\"`\n  - `UNMERGED_LINE = \"unmerged  {path}  line {line}: the engine's change was not merged\"`\n  - `TEAM_SIDE = \"Your text, line {line}:\"`\n  - `ENGINE_SIDE = \"The engine's text, line {line}:\"`\n- `hscaffold.managed.three.way.merge.merge.ThreeWayMerge().resolve(merge, choices: Sequence[OverlapChoice] = ()) -> str`.\n- `hscaffold.model.managed.merge.enums.OverlapChoice` (`ENGINE = \"engine\"`, `TEAM = \"team\"`).\n- `hscaffold.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices, default=None)`.\n- `FileMerge` with `path`, `hunks`, `overlaps`, `has_overlap` and `engine_changes`. `MergeHunk` with `start_line`, `team_lines` and `engine_lines`.\n- The three-way override is the file `.hscaffold/overrides/<path>`: its first line is `\"<!-- hscaffold-override: three-way -->\"` for a `.md` target, and the rest is the team's whole file.\n- The base is the file `.hscaffold/bases/<path>`.",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "README of module/lifecycle/ with the merge at upgrade",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/lifecycle/.graphify/graph.svg",
      "src/hscaffold/module/lifecycle/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/module/lifecycle/README.md` for the three-way merge at upgrade, then redraw its graph (TKT-29).\n\nWhat the README must cover:\n- `UpgradeMerge` and `ScopeRender.render_raw`.\n- The \"Merged three ways\" block of `MergeScreen` in the preview.\n- The questions: per file, then per overlap, with \"team\" recommended.\n- `--yes`: the team's text is kept at an overlap, the file is named, and the exit code is 1.\n- Decline and no terminal: the unmerged changes are listed and nothing is written.\n- The base recorded with the first confirmed write.\n- A plain override behaves as before.\n\nUpdate the Mermaid diagram of the upgrade flow.\n\nSpecifications to link:\n- BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)\n- REQ-T07-07 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)\n- UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)\n- REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)\n\nWrite them as relative links from the README.\n\nUse the `readme` skill for the shape. Redraw with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/lifecycle`. Write plain British English. Do not touch the container README `src/hscaffold/module/README.md`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
