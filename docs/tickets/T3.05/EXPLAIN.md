# 🎫 T3.05: Specifications folder from the templates

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold spec init` creates the specifications folder (`docs/specs` by default): a root readme, one readme per section and `_templates/` with one template per kind of page.
- The templates are shipped by the engine and listed in a `templates.yaml`, each recorded as a managed file in the manifest.
- A template of the project's overrides folder replaces the shipped one of the same kind, and the preview marks it "override". An override that loses a required section is refused.
- A second run changes nothing, a file edited by hand is reported as drift and replaced only on confirmation (with a backup), and a module that is off, a foreign file or a bad `harness.yaml` stop the run before any write.

## 🏗️ How it works

1. **Command wiring:** the `spec` group is added to the Typer application by [`src/hscaffold/commands/hscaffold.py:107`](../../../src/hscaffold/commands/hscaffold.py#L107), through `SpecCommand.add_to` in [`src/hscaffold/commands/specs/spec.py:42`](../../../src/hscaffold/commands/specs/spec.py#L42), which registers `init` in the group.
2. **The command holds no logic:** `SpecInitCommand.init` takes `--folder` and `--yes`, builds a `SpecFolder` and leaves with its exit code, in [`src/hscaffold/commands/specs/spec_init.py:63-78`](../../../src/hscaffold/commands/specs/spec_init.py#L63-L78).
3. **Config and module switch:** `SpecFolder.init` loads `harness.yaml` and raises `SESpecModuleOff` naming `modules.specs` when it is false, in [`src/hscaffold/modules/specs/folders/folder.py:315-321`](../../../src/hscaffold/modules/specs/folders/folder.py#L315-L321).
4. **Folder check:** the folder is normalised and refused when empty, absolute or holding `.` or `..`, in [`folder.py:113-142`](../../../src/hscaffold/modules/specs/folders/folder.py#L113-L142).
5. **Templates read:** `SpecTemplateSet` reads `templates.yaml`, validates each entry as a `SpecTemplate` and checks for duplicate ids, duplicate targets and missing files, in [`template_set.py:110-145`](../../../src/hscaffold/modules/specs/templates/template_set.py#L110-L145). The entries are listed in [`templates.yaml`](../../../src/hscaffold/modules/specs/templates/templates.yaml) and validated by [`spec_template.py`](../../../src/hscaffold/models/specs/spec_templates/spec_template.py).
6. **Render and merge overrides:** `render` renders each template with the project's configuration, merges the overrides, and for an overridden page runs the section check, in [`folder.py:257-298`](../../../src/hscaffold/modules/specs/folders/folder.py#L257-L298). The check refuses an override with no `## ` section or without a `required-sections` entry, in [`template_section_check.py:58-83`](../../../src/hscaffold/modules/specs/templates/sections/template_section_check.py#L58-L83).
7. **Foreign files:** `check` stops before writing when the folder holds a file that is neither managed nor Markdown, and names it, in [`folder.py:240-255`](../../../src/hscaffold/modules/specs/folders/folder.py#L240-L255).
8. **Preview:** the manifest is restricted to the rendered paths ([`folder.py:163-178`](../../../src/hscaffold/modules/specs/folders/folder.py#L163-L178)), compared by `UpgradeDiff`, and the files an override supplied get the reason "override" ([`folder.py:144-161`](../../../src/hscaffold/modules/specs/folders/folder.py#L144-L161)). The preview is shown, and an up-to-date folder returns at once with nothing written ([`folder.py:328-333`](../../../src/hscaffold/modules/specs/folders/folder.py#L328-L333)).
9. **Confirm:** each drifted file asks for its own confirmation ([`folder.py:180-199`](../../../src/hscaffold/modules/specs/folders/folder.py#L180-L199)), then the write is confirmed or `--yes` skips every question ([`folder.py:201-210`](../../../src/hscaffold/modules/specs/folders/folder.py#L201-L210)). A decline writes nothing ([`folder.py:335-338`](../../../src/hscaffold/modules/specs/folders/folder.py#L335-L338)).
10. **Backup and write:** replaced files are saved first, then the batch is written through `Generation`, which records the manifest, and the exit code is 1 when a drifted file was left unwritten, in [`folder.py:341-353`](../../../src/hscaffold/modules/specs/folders/folder.py#L341-L353).
11. **Errors:** every refusal is a subclass of `SESpecError`, in [`spec_errors.py`](../../../src/hscaffold/modules/specs/exceptions/spec_errors.py), turned into an exit code by the shared error report.

```mermaid
flowchart TD
    A[spec init] --> B{modules.specs on?}
    B -- no --> X[refuse, exit 1]
    B -- yes --> C[normalise folder]
    C --> D[read templates.yaml]
    D --> E[render and merge overrides]
    E --> F{override keeps required sections?}
    F -- no --> X
    F -- yes --> G{foreign file?}
    G -- yes --> X
    G -- no --> H[preview against manifest]
    H --> I{up to date?}
    I -- yes --> Z[exit 0]
    I -- no --> J[confirm]
    J -- declined --> Z
    J -- yes --> K[backup replaced, write, record manifest]
    K --> Z
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Modified | [25-27](../../../src/hscaffold/commands/README.md#L25), [71](../../../src/hscaffold/commands/README.md#L71), [118-120](../../../src/hscaffold/commands/README.md#L118), [185-196](../../../src/hscaffold/commands/README.md#L185), [293-296](../../../src/hscaffold/commands/README.md#L293), [317-318](../../../src/hscaffold/commands/README.md#L317), [322-325](../../../src/hscaffold/commands/README.md#L322), [357-358](../../../src/hscaffold/commands/README.md#L357) | +31 | −2 |
| [`src/hscaffold/commands/hscaffold.py`](../../../src/hscaffold/commands/hscaffold.py) | Modified | [16](../../../src/hscaffold/commands/hscaffold.py#L16), [87](../../../src/hscaffold/commands/hscaffold.py#L87), [107](../../../src/hscaffold/commands/hscaffold.py#L107) | +3 | −1 |
| [`src/hscaffold/commands/specs/__init__.py`](../../../src/hscaffold/commands/specs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/commands/specs/spec.py`](../../../src/hscaffold/commands/specs/spec.py) | Added | [1-51](../../../src/hscaffold/commands/specs/spec.py#L1) | +51 | −0 |
| [`src/hscaffold/commands/specs/spec_init.py`](../../../src/hscaffold/commands/specs/spec_init.py) | Added | [1-78](../../../src/hscaffold/commands/specs/spec_init.py#L1) | +78 | −0 |
| [`src/hscaffold/models/specs/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/specs/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +55 | −0 |
| [`src/hscaffold/models/specs/.graphify/graph.svg`](../../../src/hscaffold/models/specs/.graphify/graph.svg) | Added | 🔄 generated | +1275 | −0 |
| [`src/hscaffold/models/specs/README.md`](../../../src/hscaffold/models/specs/README.md) | Added | [1-143](../../../src/hscaffold/models/specs/README.md#L1) | +143 | −0 |
| [`src/hscaffold/models/specs/__init__.py`](../../../src/hscaffold/models/specs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/specs/spec_templates/__init__.py`](../../../src/hscaffold/models/specs/spec_templates/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/specs/spec_templates/enums.py`](../../../src/hscaffold/models/specs/spec_templates/enums.py) | Added | [1-17](../../../src/hscaffold/models/specs/spec_templates/enums.py#L1) | +17 | −0 |
| [`src/hscaffold/models/specs/spec_templates/exceptions/__init__.py`](../../../src/hscaffold/models/specs/spec_templates/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/specs/spec_templates/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/specs/spec_templates/exceptions/spec_template_exceptions.py`](../../../src/hscaffold/models/specs/spec_templates/exceptions/spec_template_exceptions.py) | Added | [1-31](../../../src/hscaffold/models/specs/spec_templates/exceptions/spec_template_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/models/specs/spec_templates/spec_template.py`](../../../src/hscaffold/models/specs/spec_templates/spec_template.py) | Added | [1-219](../../../src/hscaffold/models/specs/spec_templates/spec_template.py#L1) | +219 | −0 |
| [`src/hscaffold/modules/specs/README.md`](../../../src/hscaffold/modules/specs/README.md) | Modified | [1-3](../../../src/hscaffold/modules/specs/README.md#L1), [5-10](../../../src/hscaffold/modules/specs/README.md#L5), [12-234](../../../src/hscaffold/modules/specs/README.md#L12) | +232 | −3 |
| [`src/hscaffold/modules/specs/exceptions/__init__.py`](../../../src/hscaffold/modules/specs/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/modules/specs/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/modules/specs/exceptions/spec_errors.py`](../../../src/hscaffold/modules/specs/exceptions/spec_errors.py) | Added | [1-78](../../../src/hscaffold/modules/specs/exceptions/spec_errors.py#L1) | +78 | −0 |
| [`src/hscaffold/modules/specs/folders/__init__.py`](../../../src/hscaffold/modules/specs/folders/__init__.py) | Added | [1](../../../src/hscaffold/modules/specs/folders/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/specs/folders/folder.py`](../../../src/hscaffold/modules/specs/folders/folder.py) | Added | [1-353](../../../src/hscaffold/modules/specs/folders/folder.py#L1) | +353 | −0 |
| [`src/hscaffold/modules/specs/templates/__init__.py`](../../../src/hscaffold/modules/specs/templates/__init__.py) | Added | [1](../../../src/hscaffold/modules/specs/templates/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/business-rule.md`](../../../src/hscaffold/modules/specs/templates/pages/business-rule.md) | Added | [1-34](../../../src/hscaffold/modules/specs/templates/pages/business-rule.md#L1) | +34 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/decision.md`](../../../src/hscaffold/modules/specs/templates/pages/decision.md) | Added | [1-30](../../../src/hscaffold/modules/specs/templates/pages/decision.md#L1) | +30 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/entity.md`](../../../src/hscaffold/modules/specs/templates/pages/entity.md) | Added | [1-38](../../../src/hscaffold/modules/specs/templates/pages/entity.md#L1) | +38 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/flow.md`](../../../src/hscaffold/modules/specs/templates/pages/flow.md) | Added | [1-34](../../../src/hscaffold/modules/specs/templates/pages/flow.md#L1) | +34 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/interface.md`](../../../src/hscaffold/modules/specs/templates/pages/interface.md) | Added | [1-38](../../../src/hscaffold/modules/specs/templates/pages/interface.md#L1) | +38 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/persona.md`](../../../src/hscaffold/modules/specs/templates/pages/persona.md) | Added | [1-46](../../../src/hscaffold/modules/specs/templates/pages/persona.md#L1) | +46 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/question.md`](../../../src/hscaffold/modules/specs/templates/pages/question.md) | Added | [1-26](../../../src/hscaffold/modules/specs/templates/pages/question.md#L1) | +26 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/requirement.md`](../../../src/hscaffold/modules/specs/templates/pages/requirement.md) | Added | [1-38](../../../src/hscaffold/modules/specs/templates/pages/requirement.md#L1) | +38 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/screen.md`](../../../src/hscaffold/modules/specs/templates/pages/screen.md) | Added | [1-54](../../../src/hscaffold/modules/specs/templates/pages/screen.md#L1) | +54 | −0 |
| [`src/hscaffold/modules/specs/templates/pages/use-case.md`](../../../src/hscaffold/modules/specs/templates/pages/use-case.md) | Added | [1-98](../../../src/hscaffold/modules/specs/templates/pages/use-case.md#L1) | +98 | −0 |
| [`src/hscaffold/modules/specs/templates/readmes/decisions.md`](../../../src/hscaffold/modules/specs/templates/readmes/decisions.md) | Added | [1-11](../../../src/hscaffold/modules/specs/templates/readmes/decisions.md#L1) | +11 | −0 |
| [`src/hscaffold/modules/specs/templates/readmes/functional.md`](../../../src/hscaffold/modules/specs/templates/readmes/functional.md) | Added | [1-11](../../../src/hscaffold/modules/specs/templates/readmes/functional.md#L1) | +11 | −0 |
| [`src/hscaffold/modules/specs/templates/readmes/questions.md`](../../../src/hscaffold/modules/specs/templates/readmes/questions.md) | Added | [1-11](../../../src/hscaffold/modules/specs/templates/readmes/questions.md#L1) | +11 | −0 |
| [`src/hscaffold/modules/specs/templates/readmes/root.md`](../../../src/hscaffold/modules/specs/templates/readmes/root.md) | Added | [1-22](../../../src/hscaffold/modules/specs/templates/readmes/root.md#L1) | +22 | −0 |
| [`src/hscaffold/modules/specs/templates/readmes/technical.md`](../../../src/hscaffold/modules/specs/templates/readmes/technical.md) | Added | [1-11](../../../src/hscaffold/modules/specs/templates/readmes/technical.md#L1) | +11 | −0 |
| [`src/hscaffold/modules/specs/templates/readmes/templates.md`](../../../src/hscaffold/modules/specs/templates/readmes/templates.md) | Added | [1-22](../../../src/hscaffold/modules/specs/templates/readmes/templates.md#L1) | +22 | −0 |
| [`src/hscaffold/modules/specs/templates/readmes/users.md`](../../../src/hscaffold/modules/specs/templates/readmes/users.md) | Added | [1-11](../../../src/hscaffold/modules/specs/templates/readmes/users.md#L1) | +11 | −0 |
| [`src/hscaffold/modules/specs/templates/readmes/vision.md`](../../../src/hscaffold/modules/specs/templates/readmes/vision.md) | Added | [1-11](../../../src/hscaffold/modules/specs/templates/readmes/vision.md#L1) | +11 | −0 |
| [`src/hscaffold/modules/specs/templates/sections/__init__.py`](../../../src/hscaffold/modules/specs/templates/sections/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/specs/templates/sections/template_section_check.py`](../../../src/hscaffold/modules/specs/templates/sections/template_section_check.py) | Added | [1-83](../../../src/hscaffold/modules/specs/templates/sections/template_section_check.py#L1) | +83 | −0 |
| [`src/hscaffold/modules/specs/templates/template_set.py`](../../../src/hscaffold/modules/specs/templates/template_set.py) | Added | [1-160](../../../src/hscaffold/modules/specs/templates/template_set.py#L1) | +160 | −0 |
| [`src/hscaffold/modules/specs/templates/templates.yaml`](../../../src/hscaffold/modules/specs/templates/templates.yaml) | Added | [1-93](../../../src/hscaffold/modules/specs/templates/templates.yaml#L1) | +93 | −0 |
| [`tests/commands/specs/test_spec.py`](../../../tests/commands/specs/test_spec.py) | Added | [1-42](../../../tests/commands/specs/test_spec.py#L1) | +42 | −0 |
| [`tests/commands/specs/test_spec_init.py`](../../../tests/commands/specs/test_spec_init.py) | Added | [1-118](../../../tests/commands/specs/test_spec_init.py#L1) | +118 | −0 |
| [`tests/models/specs/spec_templates/test_enums.py`](../../../tests/models/specs/spec_templates/test_enums.py) | Added | [1-32](../../../tests/models/specs/spec_templates/test_enums.py#L1) | +32 | −0 |
| [`tests/models/specs/spec_templates/test_spec_template.py`](../../../tests/models/specs/spec_templates/test_spec_template.py) | Added | [1-125](../../../tests/models/specs/spec_templates/test_spec_template.py#L1) | +125 | −0 |
| [`tests/modules/specs/folders/folder/test_folder_init.py`](../../../tests/modules/specs/folders/folder/test_folder_init.py) | Added | [1-318](../../../tests/modules/specs/folders/folder/test_folder_init.py#L1) | +318 | −0 |
| [`tests/modules/specs/folders/folder/test_folder_render.py`](../../../tests/modules/specs/folders/folder/test_folder_render.py) | Added | [1-190](../../../tests/modules/specs/folders/folder/test_folder_render.py#L1) | +190 | −0 |
| [`tests/modules/specs/folders/folder/test_folder_scan.py`](../../../tests/modules/specs/folders/folder/test_folder_scan.py) | Added | [1-94](../../../tests/modules/specs/folders/folder/test_folder_scan.py#L1) | +94 | −0 |
| [`tests/modules/specs/templates/sections/test_template_section_check.py`](../../../tests/modules/specs/templates/sections/test_template_section_check.py) | Added | [1-72](../../../tests/modules/specs/templates/sections/test_template_section_check.py#L1) | +72 | −0 |
| [`tests/modules/specs/templates/test_template_set.py`](../../../tests/modules/specs/templates/test_template_set.py) | Added | [1-196](../../../tests/modules/specs/templates/test_template_set.py#L1) | +196 | −0 |
| **51 files** | | | **+4679** | **−6** |
<!-- /changes -->

- [`src/hscaffold/commands/hscaffold.py`](../../../src/hscaffold/commands/hscaffold.py), lines [`16`](../../../src/hscaffold/commands/hscaffold.py#L16) and [`107`](../../../src/hscaffold/commands/hscaffold.py#L107): imports and registers the `spec` group.
- [`src/hscaffold/commands/specs/`](../../../src/hscaffold/commands/specs/spec.py): `SpecCommand` ([`spec.py`](../../../src/hscaffold/commands/specs/spec.py)) and `SpecInitCommand` ([`spec_init.py`](../../../src/hscaffold/commands/specs/spec_init.py)), command classes that call the flow.
- [`src/hscaffold/modules/specs/folders/folder.py`](../../../src/hscaffold/modules/specs/folders/folder.py): the `SpecFolder` flow described above.
- [`src/hscaffold/modules/specs/templates/`](../../../src/hscaffold/modules/specs/templates/template_set.py): the template set reader, the section check, `templates.yaml` and the ten page templates and eight README templates it lists.
- [`src/hscaffold/modules/specs/exceptions/`](../../../src/hscaffold/modules/specs/exceptions/spec_errors.py): the six `SESpec...` errors and their re-export.
- [`src/hscaffold/models/specs/`](../../../src/hscaffold/models/specs/spec_templates/spec_template.py): the `SpecTemplate` model, `SpecTemplateKind` ([`enums.py`](../../../src/hscaffold/models/specs/spec_templates/enums.py)) and its field exceptions ([`spec_template_exceptions.py`](../../../src/hscaffold/models/specs/spec_templates/exceptions/spec_template_exceptions.py)), with a [`README.md`](../../../src/hscaffold/models/specs/README.md) and graph.
- [`src/hscaffold/modules/specs/README.md`](../../../src/hscaffold/modules/specs/README.md) and [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md): document the flow, the command, its options and exit codes 0, 1 and 2.
- `tests/`: [`test_spec.py`](../../../tests/commands/specs/test_spec.py) and [`test_spec_init.py`](../../../tests/commands/specs/test_spec_init.py) for the command; [`test_folder_scan.py`](../../../tests/modules/specs/folders/folder/test_folder_scan.py), [`test_folder_render.py`](../../../tests/modules/specs/folders/folder/test_folder_render.py) and [`test_folder_init.py`](../../../tests/modules/specs/folders/folder/test_folder_init.py) for the flow; [`test_template_set.py`](../../../tests/modules/specs/templates/test_template_set.py) and [`test_template_section_check.py`](../../../tests/modules/specs/templates/sections/test_template_section_check.py); [`test_spec_template.py`](../../../tests/models/specs/spec_templates/test_spec_template.py) and [`test_enums.py`](../../../tests/models/specs/spec_templates/test_enums.py) for the model.

## 🧪 How to test it

```bash
uv run pytest tests/commands/specs tests/modules/specs tests/models/specs -n 2
uv run mypy src tests --exclude '^tests/(harness|ci)/'
```

The first runs the command, the flow, the template set and the model tests. The second checks the types.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): every check passed.
- [pytest](tests-evidences/pytest.txt): 9102 passed, 13 skipped (per the review).
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): the ticket's changes merge onto `origin/develop` and keep the layout limits.
- [Ticket references](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): clean.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | The new item 13 (the spec group) sits between items 8 and 9, so the list reads 8, 13, 9, 10, 11, 12. Move it after item 12, and optionally rewrap the long line under Usage. |
| [`src/hscaffold/models/specs/README.md`](../../../src/hscaffold/models/specs/README.md) | The Status note says reading `templates.yaml` is left to later tickets, but `SpecTemplateSet` already reads it. Name that reader and leave only page writing (`spec new`, T3.06) to later tickets. |
| [`tests/commands/specs/test_spec_init.py`](../../../tests/commands/specs/test_spec_init.py) | `ENVIRONMENT` and `GUARDED` are module-level constants: make them class constants, as [`tests/commands/test_lifecycle.py`](../../../tests/commands/test_lifecycle.py) does. Add a command-level case for an invalid `harness.yaml` (exit 2, output names the file). |
| [`src/hscaffold/modules/specs/folders/folder.py`](../../../src/hscaffold/modules/specs/folders/folder.py) | `_normalised_folder` accepts an empty middle segment such as `a//b`, which then fails in `ManagedFile` path validation instead of `SESpecFolderInvalid`, so the exit code may not be 2. Refuse `''` among the segments and add an `a//b` case to `test_folder_init.py`. |
| [`src/hscaffold/modules/specs/README.md`](../../../src/hscaffold/modules/specs/README.md) | The Testing section runs `uv run --package hscaffold`, but the distribution is `harness-scaffold`: use `uv run pytest tests/modules/specs -n 2`. The lifecycle README has the same slip. Also re-wrap the second line of the Status note to the usual width. |
