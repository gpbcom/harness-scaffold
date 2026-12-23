# 🎫 T1.03: Overrides folder merged at generation

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A file placed in the overrides folder at the same relative path as a generated file replaces the generated text, or extends it when its first line is the extend header.
- An override that leaves the folder, is not UTF-8 or gives an invalid structured result is skipped, and the error names the file and the problem.
- An override whose target is no longer generated is kept and listed as an orphan, and an override file is never written.
- A deleted override gives the plain generated text again, and the same input gives the same output.

## 🏗️ How it works

1. **Model an override:** `Override` holds a relative path, a mode (replace or extend) and a text, and rejects absolute, drive and `..` paths, in [`src/hscaffold/models/managed/overrides/override.py:15`](../../../src/hscaffold/models/managed/overrides/override.py#L15). Its enums `OverrideFormat` and `OverrideMode` are in [`enums.py:8`](../../../src/hscaffold/models/managed/overrides/enums.py#L8) and [`enums.py:23`](../../../src/hscaffold/models/managed/overrides/enums.py#L23).
2. **Locate the file:** `OverrideFolder._locate` refuses an absolute path or a `..` segment, then checks that the resolved file stays under the resolved folder, in [`src/hscaffold/managed/overrides/override_folder.py:81`](../../../src/hscaffold/managed/overrides/override_folder.py#L81). A refusal is an `SEOverrideInvalid`, defined in [`override_errors.py:10`](../../../src/hscaffold/managed/overrides/exceptions/override_errors.py#L10).
3. **Read the bytes:** `OverrideFolder.read` returns `None` when no file exists, decodes the raw bytes as strict UTF-8 and maps decoding and system errors to `SEOverrideInvalid`, in [`override_folder.py:129`](../../../src/hscaffold/managed/overrides/override_folder.py#L129).
4. **Parse the text:** `OverrideMerge.parse` strips one leading byte order mark, normalises line ends to LF, and reads the header on line 1 to choose extend, otherwise replace, in [`src/hscaffold/managed/overrides/merges/override_merge.py:265`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L265). The header depends on the target type through [`header`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L248), and the target format on its suffix through [`target_format`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L231).
5. **Merge:** `merge_override` matches the mode, then the format, in [`override_merge.py:293`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L293). Replace goes to [`_replace`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L208). Extend goes to [`_merge_json`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L162), [`_merge_yaml`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L178) or [`_merge_text`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L194). The structured ones parse both sides and combine them with the recursive [`_deep_merge`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L139), which builds new dicts and lists.
6. **Merge a whole generation:** `merge_all` walks the rendered paths in sorted order, keeps the rendered text when there is no override, merges when there is one, and records a refused override as skipped with its cause, then lists the orphans, in [`override_folder.py:177`](../../../src/hscaffold/managed/overrides/override_folder.py#L177). `orphans` is at [`override_folder.py:163`](../../../src/hscaffold/managed/overrides/override_folder.py#L163).
7. **Report:** the result is an `OverrideReport` (merged texts, applied, skipped, orphans), validated in [`override_report.py:19`](../../../src/hscaffold/models/managed/overrides/override_report.py#L19), whose cross-field check is at [`override_report.py:135`](../../../src/hscaffold/models/managed/overrides/override_report.py#L135). `merge_all` returns the texts to write: nothing is written to the override file, and wiring it into plan and apply is a later ticket.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Modified | [20-24](../../../src/hscaffold/managed/README.md#L20), [51](../../../src/hscaffold/managed/README.md#L51), [65-69](../../../src/hscaffold/managed/README.md#L65), [96-108](../../../src/hscaffold/managed/README.md#L96), [225-267](../../../src/hscaffold/managed/README.md#L225), [270](../../../src/hscaffold/managed/README.md#L270), [273-275](../../../src/hscaffold/managed/README.md#L273), [322-330](../../../src/hscaffold/managed/README.md#L322), [364-366](../../../src/hscaffold/managed/README.md#L364) | +83 | −6 |
| [`src/hscaffold/managed/overrides/__init__.py`](../../../src/hscaffold/managed/overrides/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/managed/overrides/exceptions/__init__.py`](../../../src/hscaffold/managed/overrides/exceptions/__init__.py) | Added | [1-5](../../../src/hscaffold/managed/overrides/exceptions/__init__.py#L1) | +5 | −0 |
| [`src/hscaffold/managed/overrides/exceptions/override_errors.py`](../../../src/hscaffold/managed/overrides/exceptions/override_errors.py) | Added | [1-11](../../../src/hscaffold/managed/overrides/exceptions/override_errors.py#L1) | +11 | −0 |
| [`src/hscaffold/managed/overrides/merges/__init__.py`](../../../src/hscaffold/managed/overrides/merges/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/managed/overrides/merges/override_merge.py`](../../../src/hscaffold/managed/overrides/merges/override_merge.py) | Added | [1-318](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L1) | +318 | −0 |
| [`src/hscaffold/managed/overrides/override_folder.py`](../../../src/hscaffold/managed/overrides/override_folder.py) | Added | [1-204](../../../src/hscaffold/managed/overrides/override_folder.py#L1) | +204 | −0 |
| [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) | Modified | [20-24](../../../src/hscaffold/models/managed/README.md#L20), [49](../../../src/hscaffold/models/managed/README.md#L49), [51-52](../../../src/hscaffold/models/managed/README.md#L51), [62-64](../../../src/hscaffold/models/managed/README.md#L62), [79-82](../../../src/hscaffold/models/managed/README.md#L79), [112-128](../../../src/hscaffold/models/managed/README.md#L112), [132-133](../../../src/hscaffold/models/managed/README.md#L132), [225-255](../../../src/hscaffold/models/managed/README.md#L225), [287-294](../../../src/hscaffold/models/managed/README.md#L287) | +73 | −7 |
| [`src/hscaffold/models/managed/overrides/__init__.py`](../../../src/hscaffold/models/managed/overrides/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/managed/overrides/enums.py`](../../../src/hscaffold/models/managed/overrides/enums.py) | Added | [1-32](../../../src/hscaffold/models/managed/overrides/enums.py#L1) | +32 | −0 |
| [`src/hscaffold/models/managed/overrides/exceptions/__init__.py`](../../../src/hscaffold/models/managed/overrides/exceptions/__init__.py) | Added | [1-27](../../../src/hscaffold/models/managed/overrides/exceptions/__init__.py#L1) | +27 | −0 |
| [`src/hscaffold/models/managed/overrides/exceptions/override_exceptions.py`](../../../src/hscaffold/models/managed/overrides/exceptions/override_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/managed/overrides/exceptions/override_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/managed/overrides/exceptions/override_report_exceptions.py`](../../../src/hscaffold/models/managed/overrides/exceptions/override_report_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/managed/overrides/exceptions/override_report_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/managed/overrides/override.py`](../../../src/hscaffold/models/managed/overrides/override.py) | Added | [1-95](../../../src/hscaffold/models/managed/overrides/override.py#L1) | +95 | −0 |
| [`src/hscaffold/models/managed/overrides/override_report.py`](../../../src/hscaffold/models/managed/overrides/override_report.py) | Added | [1-150](../../../src/hscaffold/models/managed/overrides/override_report.py#L1) | +150 | −0 |
| [`tests/managed/overrides/exceptions/test_override_errors.py`](../../../tests/managed/overrides/exceptions/test_override_errors.py) | Added | [1-47](../../../tests/managed/overrides/exceptions/test_override_errors.py#L1) | +47 | −0 |
| [`tests/managed/overrides/merges/override_merge/conftest.py`](../../../tests/managed/overrides/merges/override_merge/conftest.py) | Added | [1-12](../../../tests/managed/overrides/merges/override_merge/conftest.py#L1) | +12 | −0 |
| [`tests/managed/overrides/merges/override_merge/test_override_merge_parse.py`](../../../tests/managed/overrides/merges/override_merge/test_override_merge_parse.py) | Added | [1-126](../../../tests/managed/overrides/merges/override_merge/test_override_merge_parse.py#L1) | +126 | −0 |
| [`tests/managed/overrides/merges/override_merge/test_override_merge_structured.py`](../../../tests/managed/overrides/merges/override_merge/test_override_merge_structured.py) | Added | [1-144](../../../tests/managed/overrides/merges/override_merge/test_override_merge_structured.py#L1) | +144 | −0 |
| [`tests/managed/overrides/merges/override_merge/test_override_merge_text.py`](../../../tests/managed/overrides/merges/override_merge/test_override_merge_text.py) | Added | [1-57](../../../tests/managed/overrides/merges/override_merge/test_override_merge_text.py#L1) | +57 | −0 |
| [`tests/managed/overrides/override_folder/conftest.py`](../../../tests/managed/overrides/override_folder/conftest.py) | Added | [1-20](../../../tests/managed/overrides/override_folder/conftest.py#L1) | +20 | −0 |
| [`tests/managed/overrides/override_folder/helpers.py`](../../../tests/managed/overrides/override_folder/helpers.py) | Added | [1-27](../../../tests/managed/overrides/override_folder/helpers.py#L1) | +27 | −0 |
| [`tests/managed/overrides/override_folder/test_override_folder_generation.py`](../../../tests/managed/overrides/override_folder/test_override_folder_generation.py) | Added | [1-101](../../../tests/managed/overrides/override_folder/test_override_folder_generation.py#L1) | +101 | −0 |
| [`tests/managed/overrides/override_folder/test_override_folder_read.py`](../../../tests/managed/overrides/override_folder/test_override_folder_read.py) | Added | [1-117](../../../tests/managed/overrides/override_folder/test_override_folder_read.py#L1) | +117 | −0 |
| [`tests/models/managed/overrides/test_enums.py`](../../../tests/models/managed/overrides/test_enums.py) | Added | [1-56](../../../tests/models/managed/overrides/test_enums.py#L1) | +56 | −0 |
| [`tests/models/managed/overrides/test_override.py`](../../../tests/models/managed/overrides/test_override.py) | Added | [1-124](../../../tests/models/managed/overrides/test_override.py#L1) | +124 | −0 |
| [`tests/models/managed/overrides/test_override_report.py`](../../../tests/models/managed/overrides/test_override_report.py) | Added | [1-145](../../../tests/models/managed/overrides/test_override_report.py#L1) | +145 | −0 |
| **27 files** | | | **+2016** | **−13** |
<!-- /changes -->

- [`src/hscaffold/models/managed/overrides/`](../../../src/hscaffold/models/managed/overrides/override.py): the `Override` and `OverrideReport` models, their two enums and their exceptions, one entity per file.
- [`src/hscaffold/managed/overrides/exceptions/override_errors.py`](../../../src/hscaffold/managed/overrides/exceptions/override_errors.py), lines [`6-10`](../../../src/hscaffold/managed/overrides/exceptions/override_errors.py#L6-L10): the error family `SEOverrideError` and `SEOverrideInvalid`.
- [`src/hscaffold/managed/overrides/merges/override_merge.py`](../../../src/hscaffold/managed/overrides/merges/override_merge.py): the merge of one override into one generated text, lines [`265-291`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L265-L291) for parsing (BOM fix at [`278`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L278)) and [`293-318`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L293-L318) for the merge.
- [`src/hscaffold/managed/overrides/override_folder.py`](../../../src/hscaffold/managed/overrides/override_folder.py): locating, reading, orphan listing and `merge_all`.
- [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) and [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md): extended in place with the overrides section, a flowchart and the new entities (TKT-29).
- [`tests/models/managed/overrides/`](../../../tests/models/managed/overrides/test_override.py), [`tests/managed/overrides/`](../../../tests/managed/overrides/override_folder/test_override_folder_read.py): tests of the models, the exceptions, the merge (parse, structured, text) and the folder (read, generation), including the byte-identical override and the BOM cases.

## 🧪 How to test it

```bash
uv run pytest tests/models/managed/overrides tests/managed/overrides -n 2
uv run pytest tests/conventions -n 2
uv run ruff check src tests
uv run mypy src tests
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 2241 passed, 10 skipped.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): clean on 401 files.
- [Onto develop](tests-evidences/onto-develop.txt): the same checks on top of origin/develop.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- K06: `OverrideFolder.read` decodes the raw bytes as strict UTF-8 rather than going through `TextFile`, so that `OverrideMerge.parse` does the BOM and line-end normalisation in one place. Accepted now that `parse` removes the BOM, which REQ-T07-05 asks for.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Lines 99-106 say each generated file is merged and the others are still generated. Generation (T1.02) does not call `merge_all` yet: say that `merge_all` returns the texts and a later plan/apply ticket calls it. Remove the blank line after the `SEOverrideError` bullet (around line 272) that splits the Errors list. |
| [`src/hscaffold/managed/overrides/override_folder.py`](../../../src/hscaffold/managed/overrides/override_folder.py#L95) and [`test_override_folder_read.py`](../../../tests/managed/overrides/override_folder/test_override_folder_read.py) | Line 95: `PurePosixPath(target.replace(':', '/', 1)).is_absolute()` turns `C:/x` into `C//x`, so it only catches a leading colon. Containment still holds (resolve check, drive refusal in `Override`), so it is no safety gap, but the code does not do what K06 states. Use the drive-letter test of `Override.validate_path` or drop the clause, and test `C:/x`. |
| [`src/hscaffold/managed/generations/generation.py`](../../../src/hscaffold/managed/generations/generation.py) | When a later ticket wires `merge_all` into `Generation`, refuse a `ManagedFile` path under the overrides folder. Nothing stops a batch from writing into `.hscaffold/overrides/` today. |
| [`src/hscaffold/managed/overrides/merges/override_merge.py`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L78) | `_load_json` and `_load_yaml` say "The override of X is not valid JSON/YAML" even when the generated side of an extend is broken. Pass the side so the cause names the real problem. |
| [`src/hscaffold/managed/overrides/merges/override_merge.py`](../../../src/hscaffold/managed/overrides/merges/override_merge.py#L278) | Line 278 holds a literal invisible U+FEFF. Write it as an escape, as the tests do, and add a `Notes:` bullet to `parse()` saying one leading BOM is removed and CRLF/CR become LF. |
| [`tests/managed/overrides/override_folder/test_override_folder_generation.py`](../../../tests/managed/overrides/override_folder/test_override_folder_generation.py) | Add a full generation test with a BOM-prefixed JSON replace override. |
