# 🎫 T3.29: Three-way merge of an overridden managed file at upgrade

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- An override that opts in with the header `hscaffold-override: three-way` is merged with the engine's new render at upgrade, so both changes survive where they do not overlap.
- An overlap is never resolved silently: the person is asked, and `--yes` keeps the team's text, names the file and exits with `1`.
- The preview lists each merged file with its merged and overlapping hunks.
- A file with no override, or an override that does not opt in, upgrades as before. The override file itself is never written.

## 🏗️ How it works

1. **Opt in:** an override whose first line is the three-way header gets the new mode `THREE_WAY`, defined in [`src/hscaffold/model/managed/override/enums.py:34`](../../../src/hscaffold/model/managed/override/enums.py#L34). `OverrideMerge` writes the header with [`three_way_header`](../../../src/hscaffold/managed/override/merge/merge.py#L279) and recognises it at [`merge.py:310-312`](../../../src/hscaffold/managed/override/merge/merge.py#L310-L312). At generation such an override still wins whole, like a replace one ([`merge.py:337`](../../../src/hscaffold/managed/override/merge/merge.py#L337)).
2. **Render the raw files:** [`ScopeRender._raw`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py#L100) renders the scope before any override is merged. [`render_raw`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py#L137) returns those texts and [`render`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py#L154) keeps its output.
3. **Find the merges:** [`UpgradeMerge.merges`](../../../src/hscaffold/module/lifecycle/upgrade/merge/merge.py#L119) keeps only three-way overrides ([`_three_way`](../../../src/hscaffold/module/lifecycle/upgrade/merge/merge.py#L92)), skips an invalid `.json` override ([`_parsable`](../../../src/hscaffold/module/lifecycle/upgrade/merge/merge.py#L73)), reads the base from `.hscaffold/bases/`, and skips a path whose base equals the new render.
4. **Read and write bases:** [`MergeBaseFolder.read`](../../../src/hscaffold/managed/three/way/merge/base/folder.py#L136) and [`save`](../../../src/hscaffold/managed/three/way/merge/base/folder.py#L170) refuse a path that leaves the folder. [`UpgradeMerge.save_missing_bases`](../../../src/hscaffold/module/lifecycle/upgrade/merge/merge.py#L148) saves a base once and never rewrites it.
5. **Merge:** [`ThreeWayMerge.merge`](../../../src/hscaffold/managed/three/way/merge/merge.py#L200) compares the base with the team text and with the engine text, line by line, and groups the changes into `MergeHunk` values of kind merged or overlap inside a `FileMerge` ([`merge.py`](../../../src/hscaffold/model/managed/merge/merge.py), [`hunk.py`](../../../src/hscaffold/model/managed/merge/hunk/hunk.py)).
6. **Resolve:** [`resolve`](../../../src/hscaffold/managed/three/way/merge/merge.py#L229) rebuilds the text from the base, the merged hunks and one `OverlapChoice` per overlap (the team's when missing). [`unmerged`](../../../src/hscaffold/managed/three/way/merge/merge.py#L268) lists the engine changes a declined merge loses.
7. **Decide what to offer:** [`Upgrade._offered`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L183) drops a drifted file, and treats a merge as already taken when it has no overlap and its resolution equals the text on disk ([`_on_disk`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L167)). The rest is offered.
8. **Show:** [`MergeScreen`](../../../src/hscaffold/module/lifecycle/preview/merge.py#L16) displays the merges ([`display`](../../../src/hscaffold/module/lifecycle/preview/merge.py#L69)), each overlap ([`display_overlap`](../../../src/hscaffold/module/lifecycle/preview/merge.py#L90)) and the unmerged changes ([`display_unmerged`](../../../src/hscaffold/module/lifecycle/preview/merge.py#L103)).
9. **Ask and write:** [`_upgrade_scope`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L344) asks per file and per overlap ([`_resolved`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L253), [`_choices`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L231)). With `--yes`, [`_team_side`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L274) keeps the team's text at every overlap and the run exits `1`. Without a terminal nothing is written. [`_apply`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L292) writes the merged text and saves the missing bases.

```mermaid
flowchart TD
    raw[ScopeRender raw] --> um[UpgradeMerge.merges]
    um --> off{Upgrade._offered}
    off -->|taken or drifted| skip[left out]
    off -->|offered| ask[ask per file and overlap]
    ask -->|yes| write[_apply writes merged text]
    ask -->|no or no terminal| none[nothing written, unmerged listed]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Modified | [35-37](../../../src/hscaffold/managed/README.md#L35), [67-68](../../../src/hscaffold/managed/README.md#L67), [89-90](../../../src/hscaffold/managed/README.md#L89), [389-441](../../../src/hscaffold/managed/README.md#L389), [577-580](../../../src/hscaffold/managed/README.md#L577), [593](../../../src/hscaffold/managed/README.md#L593), [671-681](../../../src/hscaffold/managed/README.md#L671) | +76 | −1 |
| [`src/hscaffold/managed/override/merge/merge.py`](../../../src/hscaffold/managed/override/merge/merge.py) | Modified | [25](../../../src/hscaffold/managed/override/merge/merge.py#L25), [38](../../../src/hscaffold/managed/override/merge/merge.py#L38), [210-227](../../../src/hscaffold/managed/override/merge/merge.py#L210), [277-288](../../../src/hscaffold/managed/override/merge/merge.py#L277), [298](../../../src/hscaffold/managed/override/merge/merge.py#L298), [310-312](../../../src/hscaffold/managed/override/merge/merge.py#L310), [337](../../../src/hscaffold/managed/override/merge/merge.py#L337) | +37 | −9 |
| [`src/hscaffold/managed/three/__init__.py`](../../../src/hscaffold/managed/three/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/managed/three/way/__init__.py`](../../../src/hscaffold/managed/three/way/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/managed/three/way/merge/__init__.py`](../../../src/hscaffold/managed/three/way/merge/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/managed/three/way/merge/base/__init__.py`](../../../src/hscaffold/managed/three/way/merge/base/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/managed/three/way/merge/base/folder.py`](../../../src/hscaffold/managed/three/way/merge/base/folder.py) | Added | [1-191](../../../src/hscaffold/managed/three/way/merge/base/folder.py#L1) | +191 | −0 |
| [`src/hscaffold/managed/three/way/merge/exception/__init__.py`](../../../src/hscaffold/managed/three/way/merge/exception/__init__.py) | Added | [1-10](../../../src/hscaffold/managed/three/way/merge/exception/__init__.py#L1) | +10 | −0 |
| [`src/hscaffold/managed/three/way/merge/exception/merge_errors.py`](../../../src/hscaffold/managed/three/way/merge/exception/merge_errors.py) | Added | [1-19](../../../src/hscaffold/managed/three/way/merge/exception/merge_errors.py#L1) | +19 | −0 |
| [`src/hscaffold/managed/three/way/merge/merge.py`](../../../src/hscaffold/managed/three/way/merge/merge.py) | Added | [1-279](../../../src/hscaffold/managed/three/way/merge/merge.py#L1) | +279 | −0 |
| [`src/hscaffold/model/managed/README.md`](../../../src/hscaffold/model/managed/README.md) | Modified | [29-31](../../../src/hscaffold/model/managed/README.md#L29), [56](../../../src/hscaffold/model/managed/README.md#L56), [63-64](../../../src/hscaffold/model/managed/README.md#L63), [76-77](../../../src/hscaffold/model/managed/README.md#L76), [101](../../../src/hscaffold/model/managed/README.md#L101), [111-116](../../../src/hscaffold/model/managed/README.md#L111), [186-213](../../../src/hscaffold/model/managed/README.md#L186), [342](../../../src/hscaffold/model/managed/README.md#L342), [345-346](../../../src/hscaffold/model/managed/README.md#L345), [367-414](../../../src/hscaffold/model/managed/README.md#L367), [566-572](../../../src/hscaffold/model/managed/README.md#L566) | +101 | −6 |
| [`src/hscaffold/model/managed/merge/__init__.py`](../../../src/hscaffold/model/managed/merge/__init__.py) | Added | [1](../../../src/hscaffold/model/managed/merge/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/managed/merge/enums.py`](../../../src/hscaffold/model/managed/merge/enums.py) | Added | [1-30](../../../src/hscaffold/model/managed/merge/enums.py#L1) | +30 | −0 |
| [`src/hscaffold/model/managed/merge/exception/__init__.py`](../../../src/hscaffold/model/managed/merge/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/managed/merge/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/managed/merge/exception/file_merge_exceptions.py`](../../../src/hscaffold/model/managed/merge/exception/file_merge_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/managed/merge/exception/file_merge_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/managed/merge/hunk/__init__.py`](../../../src/hscaffold/model/managed/merge/hunk/__init__.py) | Added | [1](../../../src/hscaffold/model/managed/merge/hunk/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/managed/merge/hunk/exception/__init__.py`](../../../src/hscaffold/model/managed/merge/hunk/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/managed/merge/hunk/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/managed/merge/hunk/exception/merge_hunk_exceptions.py`](../../../src/hscaffold/model/managed/merge/hunk/exception/merge_hunk_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/managed/merge/hunk/exception/merge_hunk_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/managed/merge/hunk/hunk.py`](../../../src/hscaffold/model/managed/merge/hunk/hunk.py) | Added | [1-160](../../../src/hscaffold/model/managed/merge/hunk/hunk.py#L1) | +160 | −0 |
| [`src/hscaffold/model/managed/merge/merge.py`](../../../src/hscaffold/model/managed/merge/merge.py) | Added | [1-189](../../../src/hscaffold/model/managed/merge/merge.py#L1) | +189 | −0 |
| [`src/hscaffold/model/managed/override/enums.py`](../../../src/hscaffold/model/managed/override/enums.py) | Modified | [29](../../../src/hscaffold/model/managed/override/enums.py#L29), [34](../../../src/hscaffold/model/managed/override/enums.py#L34) | +2 | −0 |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Modified | [15-16](../../../src/hscaffold/module/lifecycle/README.md#L15), [21-23](../../../src/hscaffold/module/lifecycle/README.md#L21), [53](../../../src/hscaffold/module/lifecycle/README.md#L53), [58](../../../src/hscaffold/module/lifecycle/README.md#L58), [69](../../../src/hscaffold/module/lifecycle/README.md#L69), [73-82](../../../src/hscaffold/module/lifecycle/README.md#L73), [98-99](../../../src/hscaffold/module/lifecycle/README.md#L98), [101-104](../../../src/hscaffold/module/lifecycle/README.md#L101), [106-111](../../../src/hscaffold/module/lifecycle/README.md#L106), [120-128](../../../src/hscaffold/module/lifecycle/README.md#L120), [133-149](../../../src/hscaffold/module/lifecycle/README.md#L133), [152-159](../../../src/hscaffold/module/lifecycle/README.md#L152), [219-220](../../../src/hscaffold/module/lifecycle/README.md#L219), [228-229](../../../src/hscaffold/module/lifecycle/README.md#L228), [243](../../../src/hscaffold/module/lifecycle/README.md#L243), [245-250](../../../src/hscaffold/module/lifecycle/README.md#L245), [275-276](../../../src/hscaffold/module/lifecycle/README.md#L275), [290-291](../../../src/hscaffold/module/lifecycle/README.md#L290), [removed after 255](../../../src/hscaffold/module/lifecycle/README.md#L255) | +79 | −38 |
| [`src/hscaffold/module/lifecycle/preview/merge.py`](../../../src/hscaffold/module/lifecycle/preview/merge.py) | Added | [1-111](../../../src/hscaffold/module/lifecycle/preview/merge.py#L1) | +111 | −0 |
| [`src/hscaffold/module/lifecycle/upgrade/merge/__init__.py`](../../../src/hscaffold/module/lifecycle/upgrade/merge/__init__.py) | Added | [1](../../../src/hscaffold/module/lifecycle/upgrade/merge/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/lifecycle/upgrade/merge/merge.py`](../../../src/hscaffold/module/lifecycle/upgrade/merge/merge.py) | Added | [1-171](../../../src/hscaffold/module/lifecycle/upgrade/merge/merge.py#L1) | +171 | −0 |
| [`src/hscaffold/module/lifecycle/upgrade/scope_render.py`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py) | Modified | [100-103](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py#L100), [110-111](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py#L110), [131-167](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py#L131) | +43 | −10 |
| [`src/hscaffold/module/lifecycle/upgrade/upgrade.py`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py) | Modified | [6](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L6), [13](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L13), [22-24](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L22), [27](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L27), [31](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L31), [34](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L34), [50-52](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L50), [66-67](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L66), [78-80](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L78), [167-291](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L167), [300-301](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L300), [312-313](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L312), [321](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L321), [331](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L331), [336](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L336), [339-342](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L339), [352-353](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L352), [359](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L359), [363-365](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L363), [367](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L367) … and 5 more | +168 | −9 |
| [`tests/lifecycle/preview/test_merge.py`](../../../tests/lifecycle/preview/test_merge.py) | Added | [1-109](../../../tests/lifecycle/preview/test_merge.py#L1) | +109 | −0 |
| [`tests/lifecycle/upgrade/merge/test_merge.py`](../../../tests/lifecycle/upgrade/merge/test_merge.py) | Added | [1-129](../../../tests/lifecycle/upgrade/merge/test_merge.py#L1) | +129 | −0 |
| [`tests/lifecycle/upgrade/test_scope_render.py`](../../../tests/lifecycle/upgrade/test_scope_render.py) | Modified | [108-122](../../../tests/lifecycle/upgrade/test_scope_render.py#L108) | +15 | −0 |
| [`tests/lifecycle/upgrade/upgrade/test_merge.py`](../../../tests/lifecycle/upgrade/upgrade/test_merge.py) | Added | [1-249](../../../tests/lifecycle/upgrade/upgrade/test_merge.py#L1) | +249 | −0 |
| [`tests/managed/override/merge/override/merge/test_three_way.py`](../../../tests/managed/override/merge/override/merge/test_three_way.py) | Added | [1-83](../../../tests/managed/override/merge/override/merge/test_three_way.py#L1) | +83 | −0 |
| [`tests/managed/three/way/merge/base/test_folder.py`](../../../tests/managed/three/way/merge/base/test_folder.py) | Added | [1-99](../../../tests/managed/three/way/merge/base/test_folder.py#L1) | +99 | −0 |
| [`tests/managed/three/way/merge/exception/test_merge_errors.py`](../../../tests/managed/three/way/merge/exception/test_merge_errors.py) | Added | [1-55](../../../tests/managed/three/way/merge/exception/test_merge_errors.py#L1) | +55 | −0 |
| [`tests/managed/three/way/merge/test_merge.py`](../../../tests/managed/three/way/merge/test_merge.py) | Added | [1-218](../../../tests/managed/three/way/merge/test_merge.py#L1) | +218 | −0 |
| [`tests/model/managed/merge/hunk/test_hunk.py`](../../../tests/model/managed/merge/hunk/test_hunk.py) | Added | [1-160](../../../tests/model/managed/merge/hunk/test_hunk.py#L1) | +160 | −0 |
| [`tests/model/managed/merge/test_enums.py`](../../../tests/model/managed/merge/test_enums.py) | Added | [1-55](../../../tests/model/managed/merge/test_enums.py#L1) | +55 | −0 |
| [`tests/model/managed/merge/test_merge.py`](../../../tests/model/managed/merge/test_merge.py) | Added | [1-182](../../../tests/model/managed/merge/test_merge.py#L1) | +182 | −0 |
| [`tests/model/managed/override/test_enums.py`](../../../tests/model/managed/override/test_enums.py) | Modified | [23](../../../tests/model/managed/override/test_enums.py#L23), [33](../../../tests/model/managed/override/test_enums.py#L33), [54](../../../tests/model/managed/override/test_enums.py#L54) | +3 | −1 |
| **39 files** | | | **+3118** | **−74** |
<!-- /changes -->

- [`src/hscaffold/managed/three/way/merge/`](../../../src/hscaffold/managed/three/way/merge/merge.py): the pure merge, its base folder ([`folder.py`](../../../src/hscaffold/managed/three/way/merge/base/folder.py)) and the `SEMergeError` family ([`merge_errors.py`](../../../src/hscaffold/managed/three/way/merge/exception/merge_errors.py)).
- [`src/hscaffold/model/managed/merge/`](../../../src/hscaffold/model/managed/merge/merge.py): the models `FileMerge` and `MergeHunk`, and the enums [`MergeHunkKind` and `OverlapChoice`](../../../src/hscaffold/model/managed/merge/enums.py).
- [`src/hscaffold/managed/override/merge/merge.py`](../../../src/hscaffold/managed/override/merge/merge.py) and [`src/hscaffold/model/managed/override/enums.py`](../../../src/hscaffold/model/managed/override/enums.py): the three-way header and mode.
- [`src/hscaffold/module/lifecycle/upgrade/merge/merge.py`](../../../src/hscaffold/module/lifecycle/upgrade/merge/merge.py), [`upgrade.py`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py), [`scope_render.py`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py) and [`preview/merge.py`](../../../src/hscaffold/module/lifecycle/preview/merge.py): the upgrade uses the merge and the preview shows it.
- The three READMEs ([managed](../../../src/hscaffold/managed/README.md), [model/managed](../../../src/hscaffold/model/managed/README.md), [lifecycle](../../../src/hscaffold/module/lifecycle/README.md)): the mechanism, its flow and the note that generation does not merge three ways yet.
- Tests: [`tests/managed/three/way/merge/test_merge.py`](../../../tests/managed/three/way/merge/test_merge.py), [`tests/lifecycle/upgrade/upgrade/test_merge.py`](../../../tests/lifecycle/upgrade/upgrade/test_merge.py), [`tests/lifecycle/upgrade/merge/test_merge.py`](../../../tests/lifecycle/upgrade/merge/test_merge.py), [`tests/lifecycle/preview/test_merge.py`](../../../tests/lifecycle/preview/test_merge.py), [`tests/model/managed/merge/test_merge.py`](../../../tests/model/managed/merge/test_merge.py) and the others of the table.

## 🧪 How to test it

```bash
uv run pytest tests/managed/three tests/lifecycle tests/model/managed/merge -n 2
uv run ruff check src/hscaffold tests
uv run mypy src/hscaffold
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 11857 passed, 16 skipped.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Verdict](tests-evidences/verdict.json): passed, on the ticket's changes merged onto `origin/develop` ([onto-develop](tests-evidences/onto-develop.txt)).
- [ticket-refs](tests-evidences/ticket-refs.txt) and [plan-view](tests-evidences/plan-view.txt): print nothing.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`upgrade.py`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py), [`test_merge.py`](../../../tests/lifecycle/upgrade/upgrade/test_merge.py) | Nothing records the person's answer at an overlap, so it is offered again on every run. If the person picked `engine`, a later declined merge followed by a confirmed write, or a later `--yes`, puts the override text back. With `--yes` the run is named and exits 1, so it is never silent. Record the resolution (move the base forward or store the choice) and add a second-run test for an overlap. |
| [`upgrade.py`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py), [`scope_render.py`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py) | `_upgrade_scope` calls `render` then `render_raw`, so every template is rendered twice. Return the texts and the merged files from a single `_raw` pass. |
| [`folder.py`](../../../src/hscaffold/managed/three/way/merge/base/folder.py) | `_readable` and `_writable` are the same code apart from the exception type and message. Merge them into one helper taking the exception class. |
| [`test_merge.py`](../../../tests/lifecycle/upgrade/upgrade/test_merge.py) | The no-terminal test does not assert that the unmerged engine changes are listed (AC6): assert `UNMERGED_LINE` in the output. Rename the class (for example `TestUpgradeThreeWay`), as `TestUpgradeMerge` is also the class of [`tests/lifecycle/upgrade/merge/test_merge.py`](../../../tests/lifecycle/upgrade/merge/test_merge.py). `BOTH_BODY` and `TEAM_KEPT_BODY` hold the same text. |
| [`README.md`](../../../src/hscaffold/model/managed/README.md) | "The merge itself is run by the tickets that use these models": T3.29 already runs it in `hscaffold upgrade`. Say so. |
| [`uninstall.py`](../../../src/hscaffold/module/lifecycle/uninstall/uninstall.py), [`doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py) | `.hscaffold/bases/` is unknown to uninstall and doctor. Record a ticket so uninstall removes it and doctor reports an unreadable base. |
| [`README.md`](../../../src/hscaffold/managed/README.md) | The IMPORTANT note says `OverrideMerge` runs "in `Generation` and init". It runs through `OverrideFolder`, which the render steps call: [`render.py`](../../../src/hscaffold/module/setup/generation/step/render/render.py) for init and [`scope_render.py`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py) for upgrade. Name the render steps. |
| [`README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Step 4 says a drifted file "is skipped" as if `UpgradeMerge` did it. The skip is in `Upgrade._offered`. Say which class, and make the Mermaid labels clearer ("yes, no overlap" could read "taken: no overlap, resolution on disk"). |
