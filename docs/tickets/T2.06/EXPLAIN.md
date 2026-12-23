# 🎫 T2.06: Summary and `harness.yaml` written

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Builds the summary of what the setup will write (answers, files grouped by pack, AI tool and harness) and finds the files that two sources both claim.
- Shows it on the terminal and asks "Write these files?" with `n` as the default. No answers writes nothing, `e` returns the step to change, `y` saves `harness.yaml`.
- Saves `harness.yaml` through a temporary file that is renamed onto the target, with no credential and with the default toolchain left out.
- The configuration model now takes a `languages` entry as a bare id or as `{id, toolchain}`, and refuses a toolchain its pack does not declare.
- Nothing calls the summary yet: `hscaffold init` still stops after the modules step, and T2.13 wires it in.

## 🏗️ How it works

1. **Languages model:** `LanguageConfig` holds an `id` and an optional `toolchain`, and serialises to the bare id when there is no toolchain, in [`src/hscaffold/models/config/languages/language_config.py:78`](../../../src/hscaffold/models/config/languages/language_config.py#L78). `check_toolchain` refuses an undeclared one, naming the pack's toolchains ([`:95`](../../../src/hscaffold/models/config/languages/language_config.py#L95)), and `without_default_toolchain` drops the pack's default ([`:111`](../../../src/hscaffold/models/config/languages/language_config.py#L111)).
2. **Configuration root:** `HarnessConfig.languages` turns a bare id into an `{id}` mapping ([`harness_config.py:45`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L45)), a model validator refuses a repeated id ([`:126`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L126)), and `check_toolchains` and `without_default_toolchains` apply the entry methods to every language ([`:159`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L159), [`:172`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L172)).
3. **Summary models:** `SetupSummary` holds the folder, the answers, the groups, the clashes, the skipped choices and the warnings ([`summary.py:23`](../../../src/hscaffold/models/setup/summaries/summary.py#L23)), with `file_count`, `folders` and `is_clashing` ([`:177-195`](../../../src/hscaffold/models/setup/summaries/summary.py#L177-L195)). Each `SummaryFileGroup` lists the relative paths of one source ([`summary_file_group.py:20`](../../../src/hscaffold/models/setup/summaries/file_groups/summary_file_group.py#L20)) and each `SummaryClash` names a path, its two sources and the steps that chose them ([`summary_clash.py:19`](../../../src/hscaffold/models/setup/summaries/clashes/summary_clash.py#L19)). The choices, group kinds and steps are enums in [`enums.py`](../../../src/hscaffold/models/setup/summaries/enums.py).
4. **Build:** `SummaryBuilder.pack_group` and `ai_tool_group` list the files of a pack and of an adapter ([`summary_builder.py:148`](../../../src/hscaffold/modules/setup/summaries/summary_builder.py#L148), [`:164`](../../../src/hscaffold/modules/setup/summaries/summary_builder.py#L164)); `build` adds the `harness.yaml` group last, finds the clashes and returns the summary ([`:183`](../../../src/hscaffold/modules/setup/summaries/summary_builder.py#L183)). `_clashes` collects each path's claimants and keeps those with two sources ([`:100`](../../../src/hscaffold/modules/setup/summaries/summary_builder.py#L100)). Nothing is written.
5. **Show:** `SummaryScreen.display` prints the header, the answers table, the file count, one line per group and the notices ([`summary_screen.py:91`](../../../src/hscaffold/modules/setup/summaries/screens/summary_screen.py#L91)). Skipped choices, warnings and clashes are lines from the terminal kit ([`:71`](../../../src/hscaffold/modules/setup/summaries/screens/summary_screen.py#L71)).
6. **Confirm:** `SummaryConfirmation.confirm` checks the toolchains before showing anything ([`confirmation.py:73`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L73), [`:143`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L143)), shows the summary, and on a clash returns edit with the first step of the clash without asking ([`:166`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L166)). Otherwise it asks ([`:114`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L114)): no prints "Nothing was written." and writes nothing, edit asks the step ([`:128`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L128)), yes calls `_save`.
7. **Save:** `_save` writes `harness.yaml` in the summary's folder with the default toolchains removed, and logs the failure before re-raising ([`confirmation.py:89`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L89)).
8. **Atomic write:** `HarnessConfigFile.write` now calls `_replace`, which writes a temporary file beside the target and renames it with `os.replace`, removing it on an `OSError` ([`harness_config_file.py:134`](../../../src/hscaffold/config/harness_config_file.py#L134), [`:262`](../../../src/hscaffold/config/harness_config_file.py#L262)).

```mermaid
flowchart TD
    A[SummaryBuilder.build] --> B[SummaryConfirmation.confirm]
    B --> C{Toolchains declared?}
    C -- no --> X[Refused, nothing shown]
    C -- yes --> D[SummaryScreen.display]
    D --> E{Clash?}
    E -- yes --> F[Return edit, step of the clash]
    E -- no --> G{y / n / e}
    G -- n --> H[Nothing was written.]
    G -- e --> I[Ask the step, return edit]
    G -- y --> J[HarnessConfigFile.write via temporary file]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/config/README.md`](../../../src/hscaffold/config/README.md) | Modified | [77-83](../../../src/hscaffold/config/README.md#L77), [100-111](../../../src/hscaffold/config/README.md#L100), [114-121](../../../src/hscaffold/config/README.md#L114) | +27 | −8 |
| [`src/hscaffold/config/harness_config_file.py`](../../../src/hscaffold/config/harness_config_file.py) | Modified | [4](../../../src/hscaffold/config/harness_config_file.py#L4), [7](../../../src/hscaffold/config/harness_config_file.py#L7), [134-165](../../../src/hscaffold/config/harness_config_file.py#L134), [274](../../../src/hscaffold/config/harness_config_file.py#L274) | +35 | −8 |
| [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) | Modified | [18-20](../../../src/hscaffold/models/config/README.md#L18), [46](../../../src/hscaffold/models/config/README.md#L46), [62](../../../src/hscaffold/models/config/README.md#L62), [83-87](../../../src/hscaffold/models/config/README.md#L83), [96](../../../src/hscaffold/models/config/README.md#L96), [109](../../../src/hscaffold/models/config/README.md#L109), [136-138](../../../src/hscaffold/models/config/README.md#L136), [144-150](../../../src/hscaffold/models/config/README.md#L144), [162](../../../src/hscaffold/models/config/README.md#L162), [164](../../../src/hscaffold/models/config/README.md#L164), [190-200](../../../src/hscaffold/models/config/README.md#L190), [231-233](../../../src/hscaffold/models/config/README.md#L231) | +38 | −3 |
| [`src/hscaffold/models/config/harness_config/harness_config.py`](../../../src/hscaffold/models/config/harness_config/harness_config.py) | Modified | [4](../../../src/hscaffold/models/config/harness_config/harness_config.py#L4), [17](../../../src/hscaffold/models/config/harness_config/harness_config.py#L17), [29](../../../src/hscaffold/models/config/harness_config/harness_config.py#L29), [39](../../../src/hscaffold/models/config/harness_config/harness_config.py#L39), [47](../../../src/hscaffold/models/config/harness_config/harness_config.py#L47), [53](../../../src/hscaffold/models/config/harness_config/harness_config.py#L53), [56-57](../../../src/hscaffold/models/config/harness_config/harness_config.py#L56), [62](../../../src/hscaffold/models/config/harness_config/harness_config.py#L62), [64-68](../../../src/hscaffold/models/config/harness_config/harness_config.py#L64), [70](../../../src/hscaffold/models/config/harness_config/harness_config.py#L70), [125-185](../../../src/hscaffold/models/config/harness_config/harness_config.py#L125) | +76 | −15 |
| [`src/hscaffold/models/config/languages/__init__.py`](../../../src/hscaffold/models/config/languages/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/languages/exceptions/__init__.py`](../../../src/hscaffold/models/config/languages/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/config/languages/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/config/languages/exceptions/language_config_exceptions.py`](../../../src/hscaffold/models/config/languages/exceptions/language_config_exceptions.py) | Added | [1-20](../../../src/hscaffold/models/config/languages/exceptions/language_config_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/models/config/languages/language_config.py`](../../../src/hscaffold/models/config/languages/language_config.py) | Added | [1-122](../../../src/hscaffold/models/config/languages/language_config.py#L1) | +122 | −0 |
| [`src/hscaffold/models/setup/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/setup/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +99 | −0 |
| [`src/hscaffold/models/setup/.graphify/graph.svg`](../../../src/hscaffold/models/setup/.graphify/graph.svg) | Added | 🔄 generated | +4862 | −0 |
| [`src/hscaffold/models/setup/README.md`](../../../src/hscaffold/models/setup/README.md) | Added | [1-206](../../../src/hscaffold/models/setup/README.md#L1) | +206 | −0 |
| [`src/hscaffold/models/setup/summaries/__init__.py`](../../../src/hscaffold/models/setup/summaries/__init__.py) | Added | [1](../../../src/hscaffold/models/setup/summaries/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/setup/summaries/clashes/__init__.py`](../../../src/hscaffold/models/setup/summaries/clashes/__init__.py) | Added | [1](../../../src/hscaffold/models/setup/summaries/clashes/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/setup/summaries/clashes/exceptions/__init__.py`](../../../src/hscaffold/models/setup/summaries/clashes/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/setup/summaries/clashes/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/setup/summaries/clashes/exceptions/summary_clash_exceptions.py`](../../../src/hscaffold/models/setup/summaries/clashes/exceptions/summary_clash_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/setup/summaries/clashes/exceptions/summary_clash_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/setup/summaries/clashes/summary_clash.py`](../../../src/hscaffold/models/setup/summaries/clashes/summary_clash.py) | Added | [1-104](../../../src/hscaffold/models/setup/summaries/clashes/summary_clash.py#L1) | +104 | −0 |
| [`src/hscaffold/models/setup/summaries/enums.py`](../../../src/hscaffold/models/setup/summaries/enums.py) | Added | [1-57](../../../src/hscaffold/models/setup/summaries/enums.py#L1) | +57 | −0 |
| [`src/hscaffold/models/setup/summaries/exceptions/__init__.py`](../../../src/hscaffold/models/setup/summaries/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/setup/summaries/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/setup/summaries/exceptions/setup_summary_exceptions.py`](../../../src/hscaffold/models/setup/summaries/exceptions/setup_summary_exceptions.py) | Added | [1-31](../../../src/hscaffold/models/setup/summaries/exceptions/setup_summary_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/models/setup/summaries/file_groups/__init__.py`](../../../src/hscaffold/models/setup/summaries/file_groups/__init__.py) | Added | [1](../../../src/hscaffold/models/setup/summaries/file_groups/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/setup/summaries/file_groups/exceptions/__init__.py`](../../../src/hscaffold/models/setup/summaries/file_groups/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/setup/summaries/file_groups/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/setup/summaries/file_groups/exceptions/summary_file_group_exceptions.py`](../../../src/hscaffold/models/setup/summaries/file_groups/exceptions/summary_file_group_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/setup/summaries/file_groups/exceptions/summary_file_group_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/setup/summaries/file_groups/summary_file_group.py`](../../../src/hscaffold/models/setup/summaries/file_groups/summary_file_group.py) | Added | [1-124](../../../src/hscaffold/models/setup/summaries/file_groups/summary_file_group.py#L1) | +124 | −0 |
| [`src/hscaffold/models/setup/summaries/summary.py`](../../../src/hscaffold/models/setup/summaries/summary.py) | Added | [1-201](../../../src/hscaffold/models/setup/summaries/summary.py#L1) | +201 | −0 |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | Modified | [14-18](../../../src/hscaffold/modules/setup/README.md#L14), [22-28](../../../src/hscaffold/modules/setup/README.md#L22), [44-46](../../../src/hscaffold/modules/setup/README.md#L44), [52-55](../../../src/hscaffold/modules/setup/README.md#L52), [64](../../../src/hscaffold/modules/setup/README.md#L64), [67-68](../../../src/hscaffold/modules/setup/README.md#L67), [75-86](../../../src/hscaffold/modules/setup/README.md#L75), [105-106](../../../src/hscaffold/modules/setup/README.md#L105), [119-136](../../../src/hscaffold/modules/setup/README.md#L119), [152](../../../src/hscaffold/modules/setup/README.md#L152), [163-181](../../../src/hscaffold/modules/setup/README.md#L163), [236-237](../../../src/hscaffold/modules/setup/README.md#L236), [252](../../../src/hscaffold/modules/setup/README.md#L252), [264-265](../../../src/hscaffold/modules/setup/README.md#L264), [281-284](../../../src/hscaffold/modules/setup/README.md#L281), [293](../../../src/hscaffold/modules/setup/README.md#L293), [removed after 90](../../../src/hscaffold/modules/setup/README.md#L90) | +84 | −36 |
| [`src/hscaffold/modules/setup/confirmations/__init__.py`](../../../src/hscaffold/modules/setup/confirmations/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/confirmations/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/confirmations/confirmation.py`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py) | Added | [1-176](../../../src/hscaffold/modules/setup/confirmations/confirmation.py#L1) | +176 | −0 |
| [`src/hscaffold/modules/setup/summaries/__init__.py`](../../../src/hscaffold/modules/setup/summaries/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/summaries/screens/__init__.py`](../../../src/hscaffold/modules/setup/summaries/screens/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/summaries/screens/summary_screen.py`](../../../src/hscaffold/modules/setup/summaries/screens/summary_screen.py) | Added | [1-104](../../../src/hscaffold/modules/setup/summaries/screens/summary_screen.py#L1) | +104 | −0 |
| [`src/hscaffold/modules/setup/summaries/summary_builder.py`](../../../src/hscaffold/modules/setup/summaries/summary_builder.py) | Added | [1-220](../../../src/hscaffold/modules/setup/summaries/summary_builder.py#L1) | +220 | −0 |
| [`tests/config/test_harness_config_file.py`](../../../tests/config/test_harness_config_file.py) | Modified | [20](../../../tests/config/test_harness_config_file.py#L20), [272](../../../tests/config/test_harness_config_file.py#L272), [307-357](../../../tests/config/test_harness_config_file.py#L307) | +53 | −0 |
| [`tests/models/config/harness_config/test_harness_config.py`](../../../tests/models/config/harness_config/test_harness_config.py) | Modified | [22](../../../tests/models/config/harness_config/test_harness_config.py#L22), [84](../../../tests/models/config/harness_config/test_harness_config.py#L84), [107-110](../../../tests/models/config/harness_config/test_harness_config.py#L107), [164-235](../../../tests/models/config/harness_config/test_harness_config.py#L164) | +78 | −2 |
| [`tests/models/config/languages/test_language_config.py`](../../../tests/models/config/languages/test_language_config.py) | Added | [1-135](../../../tests/models/config/languages/test_language_config.py#L1) | +135 | −0 |
| [`tests/models/setup/summaries/clashes/test_summary_clash.py`](../../../tests/models/setup/summaries/clashes/test_summary_clash.py) | Added | [1-90](../../../tests/models/setup/summaries/clashes/test_summary_clash.py#L1) | +90 | −0 |
| [`tests/models/setup/summaries/file_groups/test_summary_file_group.py`](../../../tests/models/setup/summaries/file_groups/test_summary_file_group.py) | Added | [1-93](../../../tests/models/setup/summaries/file_groups/test_summary_file_group.py#L1) | +93 | −0 |
| [`tests/models/setup/summaries/test_enums.py`](../../../tests/models/setup/summaries/test_enums.py) | Added | [1-43](../../../tests/models/setup/summaries/test_enums.py#L1) | +43 | −0 |
| [`tests/models/setup/summaries/test_summary.py`](../../../tests/models/setup/summaries/test_summary.py) | Added | [1-148](../../../tests/models/setup/summaries/test_summary.py#L1) | +148 | −0 |
| [`tests/setup/confirmations/test_confirmation.py`](../../../tests/setup/confirmations/test_confirmation.py) | Added | [1-204](../../../tests/setup/confirmations/test_confirmation.py#L1) | +204 | −0 |
| [`tests/setup/summaries/screens/test_summary_screen.py`](../../../tests/setup/summaries/screens/test_summary_screen.py) | Added | [1-139](../../../tests/setup/summaries/screens/test_summary_screen.py#L1) | +139 | −0 |
| [`tests/setup/summaries/stand_in_pack.py`](../../../tests/setup/summaries/stand_in_pack.py) | Added | [1-69](../../../tests/setup/summaries/stand_in_pack.py#L1) | +69 | −0 |
| [`tests/setup/summaries/test_summary_builder.py`](../../../tests/setup/summaries/test_summary_builder.py) | Added | [1-201](../../../tests/setup/summaries/test_summary_builder.py#L1) | +201 | −0 |
| **42 files** | | | **+7953** | **−72** |
<!-- /changes -->

- [`src/hscaffold/models/config/languages/`](../../../src/hscaffold/models/config/languages/language_config.py) (new): `LanguageConfig` and its exceptions, the `{id, toolchain}` entry of E-F1-01 and D39.
- [`src/hscaffold/models/config/harness_config/harness_config.py`](../../../src/hscaffold/models/config/harness_config/harness_config.py), lines [`26-47`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L26-L47) and [`125-185`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L125-L185): `languages` becomes `List[LanguageConfig]`, plus the id check, `language_ids` and the toolchain methods.
- [`src/hscaffold/models/setup/summaries/`](../../../src/hscaffold/models/setup/summaries/summary.py) (new): the summary, its file groups, its clashes, their enums and exceptions.
- [`src/hscaffold/modules/setup/summaries/`](../../../src/hscaffold/modules/setup/summaries/summary_builder.py) (new): the builder and the screen.
- [`src/hscaffold/modules/setup/confirmations/confirmation.py`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py) (new): the question and its three answers.
- [`src/hscaffold/config/harness_config_file.py`](../../../src/hscaffold/config/harness_config_file.py), lines [`134-164`](../../../src/hscaffold/config/harness_config_file.py#L134-L164) and [`271-275`](../../../src/hscaffold/config/harness_config_file.py#L271-L275): the write goes through a temporary file, so a failed write leaves no partial file (AC 6).
- READMEs: [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) (status note, two flowcharts, usage), [`src/hscaffold/models/setup/README.md`](../../../src/hscaffold/models/setup/README.md) (new), [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) and [`src/hscaffold/config/README.md`](../../../src/hscaffold/config/README.md), with the graphs of [`src/hscaffold/models/setup/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/setup/.graphify/GRAPH_REPORT.md) and [`graph.svg`](../../../src/hscaffold/models/setup/.graphify/graph.svg) (TKT-29).
- Tests: [`tests/models/config/languages/test_language_config.py`](../../../tests/models/config/languages/test_language_config.py), [`tests/models/config/harness_config/test_harness_config.py`](../../../tests/models/config/harness_config/test_harness_config.py), [`tests/config/test_harness_config_file.py`](../../../tests/config/test_harness_config_file.py), [`tests/models/setup/summaries/test_enums.py`](../../../tests/models/setup/summaries/test_enums.py), [`test_summary.py`](../../../tests/models/setup/summaries/test_summary.py), [`test_summary_clash.py`](../../../tests/models/setup/summaries/clashes/test_summary_clash.py), [`test_summary_file_group.py`](../../../tests/models/setup/summaries/file_groups/test_summary_file_group.py), [`tests/setup/summaries/test_summary_builder.py`](../../../tests/setup/summaries/test_summary_builder.py), [`stand_in_pack.py`](../../../tests/setup/summaries/stand_in_pack.py), [`test_summary_screen.py`](../../../tests/setup/summaries/screens/test_summary_screen.py) and [`tests/setup/confirmations/test_confirmation.py`](../../../tests/setup/confirmations/test_confirmation.py).

## 🧪 How to test it

```bash
uv run pytest tests/models/config tests/models/setup tests/config tests/setup -n 2
uv run ruff check src tests
uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 6024 passed, 13 skipped.
- [mypy](tests-evidences/mypy.txt): passes.
- [ruff check](tests-evidences/ruff-check.txt): passes.
- [ruff format](tests-evidences/ruff-format.txt), [ticket refs](tests-evidences/ticket-refs.txt), [merge onto develop](tests-evidences/onto-develop.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- T2.13 is the ticket that wires the summary and the confirmation into `hscaffold init`, as its roadmap row in [`03-p2-language-packs-and-init.md`](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md) says.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) | K13: the "How it works" list holds two lines for the same item, "6. The models never log" and "4. The models never log". Remove the old "4." line. |
| [`src/hscaffold/models/setup/README.md`](../../../src/hscaffold/models/setup/README.md) | K14: the Status note says the code that builds and shows the summary comes later, but it is in `modules/setup/summaries/`: link it. Add `check_results/`, `language_choices/` and `wizard_answers/` to the Overview table. |
| [`summary.py`](../../../src/hscaffold/models/setup/summaries/summary.py), [`summary_clash.py`](../../../src/hscaffold/models/setup/summaries/clashes/summary_clash.py), [`summary_file_group.py`](../../../src/hscaffold/models/setup/summaries/file_groups/summary_file_group.py) | K08: the `@field_validator`s sit under the "Publicly Exposed Methods" banner. Move them above it, as `HarnessConfig` does. |
| [`confirmation.py`](../../../src/hscaffold/modules/setup/confirmations/confirmation.py), [`test_confirmation.py`](../../../tests/setup/confirmations/test_confirmation.py) | K12: use `match`/`case` on `SummaryChoice`. On a clash, ask `ask_step()` limited to the clash's steps instead of returning the first without asking (S-F1-03), and update the clash test. |
| [`harness_config_file.py`](../../../src/hscaffold/config/harness_config_file.py), [`test_harness_config_file.py`](../../../tests/config/test_harness_config_file.py) | K09: `_replace` (1) loses the umask mode because `mkstemp` makes 0600, (2) has no `flush` and `os.fsync` before `os.replace`, (3) removes the temporary file only on `OSError`, not on `KeyboardInterrupt`. Use a `finally`. |
| [`summary_screen.py`](../../../src/hscaffold/modules/setup/summaries/screens/summary_screen.py), [`test_summary_screen.py`](../../../tests/setup/summaries/screens/test_summary_screen.py) | K11/K05: warning and clash lines say "warning" and "failed", while S-F1-03 asks for `[warn]` and `[fail]`: align or record the gap. `test_displaying_writes_no_file` never gives `tmp_path` to the screen, so it proves nothing. Move the module-level constant and helper functions into the class or a `helpers.py`. |
| [`language_config.py`](../../../src/hscaffold/models/config/languages/language_config.py) | K07: `serialize_entry` uses `mode="wrap"` but never calls `handler`. Use `mode="plain"`, or document `handler` as `SerializerFunctionWrapHandler`. |
| [`wizard.py`](../../../src/hscaffold/modules/setup/wizards/wizard.py), [`init.py`](../../../src/hscaffold/commands/init/init.py) | T2.13: AC 2's exit code and AC 5's return to the step are proven only at the boundary of `SummaryConfirmation`. T2.13's tests must cover the loop and the exit codes. |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | K15: remove "The steps of the wizard (T2.05)" from the Status note's list of work to come, as T2.05 is merged. Rewrap lines 15, 24 and 45 past 120 characters. |
