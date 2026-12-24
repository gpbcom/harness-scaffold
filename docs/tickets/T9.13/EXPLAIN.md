# 🎫 T9.13: A plugin in the AI coding tools' marketplaces

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A release can build one plugin for Claude Code and one for Codex, each holding the engine's command skills and an install skill, at the engine's version.
- A person who calls the install skill is shown the exact `uv` or `pipx` command and nothing is installed until they say yes. An engine that is already installed is left alone.
- Each built plugin is checked against its documented format, and by the tool's own plugin check where one is known and installed.
- Nothing is published: no plugin is submitted to a marketplace, and no workflow changed.

## 🏗️ How it works

1. **Read the inputs' places:** `main()` takes the project file, the skills folder and the output folder from environment variables, or uses the defaults, in [`packaging/marketplaces/plugin.py:362-366`](../../../packaging/marketplaces/plugin.py#L362-L366).
2. **Read the version:** `version_of()` reads `[project].version` of the project file and refuses a blank one, in [`packaging/marketplaces/plugin.py:322`](../../../packaging/marketplaces/plugin.py#L322).
3. **List the tools:** `tools()` gives the keys of the layouts file, in [`packaging/marketplaces/plugin.py:292`](../../../packaging/marketplaces/plugin.py#L292). The two entries are in [`packaging/marketplaces/tools.json:1-4`](../../../packaging/marketplaces/tools.json#L1-L4).
4. **Read a layout:** `layout()` turns a tool's entry into a `ToolLayout`, in [`packaging/marketplaces/plugin.py:178`](../../../packaging/marketplaces/plugin.py#L178). The model refuses a path that is absolute or holds `..`, and a validator command with a shell operator, in [`src/hscaffold/model/core/packaging/marketplace/layout/layout.py:30`](../../../src/hscaffold/model/core/packaging/marketplace/layout/layout.py#L30) and [`src/hscaffold/model/core/packaging/marketplace/layout/layout.py:104-124`](../../../src/hscaffold/model/core/packaging/marketplace/layout/layout.py#L104-L124).
5. **Fill the skills:** `skills()` first fills the install skill, then each command skill template, replacing the project-name placeholder with "the current project", in [`packaging/marketplaces/plugin.py:197-223`](../../../packaging/marketplaces/plugin.py#L197-L223). Each one must have front matter with a name and a description, match its expected name and keep no double brace or `$`, in [`packaging/marketplaces/plugin.py:127-138`](../../../packaging/marketplaces/plugin.py#L127-L138).
6. **Build the documents:** the manifest and the catalogue are Pydantic models, in [`packaging/marketplaces/plugin.py:225`](../../../packaging/marketplaces/plugin.py#L225) and [`packaging/marketplaces/plugin.py:243`](../../../packaging/marketplaces/plugin.py#L243).
7. **Write the plugin:** `write()` reads and validates everything, removes `<folder>/<tool>/`, then writes JSON with sorted keys and one `SKILL.md` per skill, in [`packaging/marketplaces/plugin.py:275-289`](../../../packaging/marketplaces/plugin.py#L275-L289). The catalogue is written only when the layout names one.
8. **Load the builder from the check:** `check.py` loads `plugin.py` by path to read the version, the tools and the layouts, in [`packaging/marketplaces/check.py:287`](../../../packaging/marketplaces/check.py#L287) and [`packaging/marketplaces/check.py:307`](../../../packaging/marketplaces/check.py#L307).
9. **Check the format:** `problems()` checks the manifest, the skills and the catalogue, and returns one sentence per fault, in [`packaging/marketplaces/check.py:227`](../../../packaging/marketplaces/check.py#L227).
10. **Run the tool's own check:** only for a plugin without problems, `own_check()` finds the validator's program on `PATH` and runs it with no shell and a 120 second timeout, in [`packaging/marketplaces/check.py:248`](../../../packaging/marketplaces/check.py#L248), [`packaging/marketplaces/check.py:255-267`](../../../packaging/marketplaces/check.py#L255-L267) and [`packaging/marketplaces/check.py:51`](../../../packaging/marketplaces/check.py#L51).
11. **Install, at the person's end:** the install skill stops if `hscaffold --version` answers, otherwise picks `uv` then `pipx`, shows the command, waits for a yes and runs `hscaffold --version` afterwards, in [`packaging/marketplaces/install.md.template:8-36`](../../../packaging/marketplaces/install.md.template#L8-L36). With neither tool it installs nothing, in [`packaging/marketplaces/install.md.template:38-41`](../../../packaging/marketplaces/install.md.template#L38-L41).

```mermaid
flowchart LR
    project[(project version)] --> builder[MarketplacePlugin]
    skills[(command skills)] --> builder
    data[(layouts and install template)] --> builder
    builder --> build[(build/marketplaces/tool)]
    build --> check[PluginCheck]
    check --> own[the tool's own check, when on PATH]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`packaging/marketplaces/README.md`](../../../packaging/marketplaces/README.md) | Added | [1-172](../../../packaging/marketplaces/README.md#L1) | +172 | −0 |
| [`packaging/marketplaces/check.py`](../../../packaging/marketplaces/check.py) | Added | [1-342](../../../packaging/marketplaces/check.py#L1) | +342 | −0 |
| [`packaging/marketplaces/install.md.template`](../../../packaging/marketplaces/install.md.template) | Added | [1-41](../../../packaging/marketplaces/install.md.template#L1) | +41 | −0 |
| [`packaging/marketplaces/plugin.py`](../../../packaging/marketplaces/plugin.py) | Added | [1-382](../../../packaging/marketplaces/plugin.py#L1) | +382 | −0 |
| [`packaging/marketplaces/tools.json`](../../../packaging/marketplaces/tools.json) | Added | [1-4](../../../packaging/marketplaces/tools.json#L1) | +4 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/__init__.py) | Added | [1](../../../src/hscaffold/model/core/packaging/marketplace/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/catalogue/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/__init__.py) | Added | [1](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py`](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py) | Added | [1-100](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py#L1) | +100 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/catalogue/exception/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/catalogue/exception/marketplace_catalogue_exceptions.py`](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/exception/marketplace_catalogue_exceptions.py) | Added | [1-20](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/exception/marketplace_catalogue_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/entry/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/entry/__init__.py) | Added | [1](../../../src/hscaffold/model/core/packaging/marketplace/entry/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/entry/entry.py`](../../../src/hscaffold/model/core/packaging/marketplace/entry/entry.py) | Added | [1-125](../../../src/hscaffold/model/core/packaging/marketplace/entry/entry.py#L1) | +125 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/entry/exception/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/entry/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/core/packaging/marketplace/entry/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/entry/exception/catalogue_entry_exceptions.py`](../../../src/hscaffold/model/core/packaging/marketplace/entry/exception/catalogue_entry_exceptions.py) | Added | [1-24](../../../src/hscaffold/model/core/packaging/marketplace/entry/exception/catalogue_entry_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/layout/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/layout/__init__.py) | Added | [1](../../../src/hscaffold/model/core/packaging/marketplace/layout/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/layout/exception/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/layout/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/core/packaging/marketplace/layout/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/layout/exception/tool_layout_exceptions.py`](../../../src/hscaffold/model/core/packaging/marketplace/layout/exception/tool_layout_exceptions.py) | Added | [1-24](../../../src/hscaffold/model/core/packaging/marketplace/layout/exception/tool_layout_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/layout/layout.py`](../../../src/hscaffold/model/core/packaging/marketplace/layout/layout.py) | Added | [1-124](../../../src/hscaffold/model/core/packaging/marketplace/layout/layout.py#L1) | +124 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/manifest/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/manifest/__init__.py) | Added | [1](../../../src/hscaffold/model/core/packaging/marketplace/manifest/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/manifest/exception/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/manifest/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/core/packaging/marketplace/manifest/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/manifest/exception/plugin_manifest_exceptions.py`](../../../src/hscaffold/model/core/packaging/marketplace/manifest/exception/plugin_manifest_exceptions.py) | Added | [1-32](../../../src/hscaffold/model/core/packaging/marketplace/manifest/exception/plugin_manifest_exceptions.py#L1) | +32 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py`](../../../src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py) | Added | [1-175](../../../src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py#L1) | +175 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/skill/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/skill/__init__.py) | Added | [1](../../../src/hscaffold/model/core/packaging/marketplace/skill/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/skill/exception/__init__.py`](../../../src/hscaffold/model/core/packaging/marketplace/skill/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/core/packaging/marketplace/skill/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/skill/exception/plugin_skill_exceptions.py`](../../../src/hscaffold/model/core/packaging/marketplace/skill/exception/plugin_skill_exceptions.py) | Added | [1-16](../../../src/hscaffold/model/core/packaging/marketplace/skill/exception/plugin_skill_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/model/core/packaging/marketplace/skill/skill.py`](../../../src/hscaffold/model/core/packaging/marketplace/skill/skill.py) | Added | [1-73](../../../src/hscaffold/model/core/packaging/marketplace/skill/skill.py#L1) | +73 | −0 |
| [`tests/model/core/packaging/marketplace/catalogue/test_catalogue.py`](../../../tests/model/core/packaging/marketplace/catalogue/test_catalogue.py) | Added | [1-110](../../../tests/model/core/packaging/marketplace/catalogue/test_catalogue.py#L1) | +110 | −0 |
| [`tests/model/core/packaging/marketplace/entry/test_entry.py`](../../../tests/model/core/packaging/marketplace/entry/test_entry.py) | Added | [1-86](../../../tests/model/core/packaging/marketplace/entry/test_entry.py#L1) | +86 | −0 |
| [`tests/model/core/packaging/marketplace/layout/test_layout.py`](../../../tests/model/core/packaging/marketplace/layout/test_layout.py) | Added | [1-102](../../../tests/model/core/packaging/marketplace/layout/test_layout.py#L1) | +102 | −0 |
| [`tests/model/core/packaging/marketplace/manifest/test_manifest.py`](../../../tests/model/core/packaging/marketplace/manifest/test_manifest.py) | Added | [1-98](../../../tests/model/core/packaging/marketplace/manifest/test_manifest.py#L1) | +98 | −0 |
| [`tests/model/core/packaging/marketplace/skill/test_skill.py`](../../../tests/model/core/packaging/marketplace/skill/test_skill.py) | Added | [1-78](../../../tests/model/core/packaging/marketplace/skill/test_skill.py#L1) | +78 | −0 |
| [`tests/packaging/marketplace/test_build.py`](../../../tests/packaging/marketplace/test_build.py) | Added | [1-159](../../../tests/packaging/marketplace/test_build.py#L1) | +159 | −0 |
| [`tests/packaging/marketplace/test_check.py`](../../../tests/packaging/marketplace/test_check.py) | Added | [1-291](../../../tests/packaging/marketplace/test_check.py#L1) | +291 | −0 |
| [`tests/packaging/marketplace/test_plugin.py`](../../../tests/packaging/marketplace/test_plugin.py) | Added | [1-409](../../../tests/packaging/marketplace/test_plugin.py#L1) | +409 | −0 |
| **34 files** | | | **+3076** | **−0** |
<!-- /changes -->

- [`packaging/marketplaces/README.md`](../../../packaging/marketplaces/README.md): the page of the new folder, with the status and what waits for later tickets ([`packaging/marketplaces/README.md:18-23`](../../../packaging/marketplaces/README.md#L18-L23)), how it works and the environment variables ([`packaging/marketplaces/README.md:72-120`](../../../packaging/marketplaces/README.md#L72-L120)).
- [`packaging/marketplaces/check.py`](../../../packaging/marketplaces/check.py): `PluginCheck`, the format check ([`packaging/marketplaces/check.py:227`](../../../packaging/marketplaces/check.py#L227)), the tool's own check ([`packaging/marketplaces/check.py:248`](../../../packaging/marketplaces/check.py#L248)) and the command ([`packaging/marketplaces/check.py:287`](../../../packaging/marketplaces/check.py#L287)).
- [`packaging/marketplaces/install.md.template`](../../../packaging/marketplaces/install.md.template), lines [`1-41`](../../../packaging/marketplaces/install.md.template#L1-L41): the text of the `hscaffold-install` skill, which decides whether anything is installed.
- [`packaging/marketplaces/plugin.py`](../../../packaging/marketplaces/plugin.py): `MarketplacePlugin`, the builder ([`packaging/marketplaces/plugin.py:258`](../../../packaging/marketplaces/plugin.py#L258)) and its command ([`packaging/marketplaces/plugin.py:353`](../../../packaging/marketplaces/plugin.py#L353)).
- [`packaging/marketplaces/tools.json`](../../../packaging/marketplaces/tools.json), lines [`2-3`](../../../packaging/marketplaces/tools.json#L2-L3): the layout of each tool, the one place to correct a marketplace format.
- [`src/hscaffold/model/core/packaging/marketplace/layout/layout.py`](../../../src/hscaffold/model/core/packaging/marketplace/layout/layout.py), [`src/hscaffold/model/core/packaging/marketplace/skill/skill.py`](../../../src/hscaffold/model/core/packaging/marketplace/skill/skill.py), [`src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py`](../../../src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py), [`src/hscaffold/model/core/packaging/marketplace/entry/entry.py`](../../../src/hscaffold/model/core/packaging/marketplace/entry/entry.py) and [`src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py`](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py): the five frozen models that refuse unknown keys, each with its exceptions in an `exception/` folder beside it, such as [`src/hscaffold/model/core/packaging/marketplace/layout/exception/tool_layout_exceptions.py`](../../../src/hscaffold/model/core/packaging/marketplace/layout/exception/tool_layout_exceptions.py).
- [`tests/model/core/packaging/marketplace/`](../../../tests/model/core/packaging/marketplace/): one test class per model.
- [`tests/packaging/marketplace/test_plugin.py`](../../../tests/packaging/marketplace/test_plugin.py), [`tests/packaging/marketplace/test_check.py`](../../../tests/packaging/marketplace/test_check.py) and [`tests/packaging/marketplace/test_build.py`](../../../tests/packaging/marketplace/test_build.py): the builder on stand-in skills, the check with a stand-in `claude` program, and the build from the repository's real skills.

## 🧪 How to test it

The tests of the ticket, then a real build and check from the repository root (the build writes `build/marketplaces/`, and the check prints one line per tool):

```bash
uv run pytest tests/packaging/marketplace tests/model/core/packaging/marketplace -n 2
uv run --locked --no-dev python packaging/marketplaces/plugin.py
uv run --locked --no-dev python packaging/marketplaces/check.py
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 43191 passed, 59 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 6977 source files (`src` and `tests`).
- [ruff check](tests-evidences/ruff-check.txt): run on the ticket's `src/` and `tests/` files only, so the two scripts are first linted by CI.
- [ruff format](tests-evidences/ruff-format.txt): 29 files already formatted.
- [onto develop](tests-evidences/onto-develop.txt): checked on a commit that holds `origin/develop` 74d8a2a6a8c6.
- [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit with T5.26.
- [plan check](tests-evidences/plan-view.txt): no problem printed.
- [ticket references](tests-evidences/ticket-refs.txt): no problem printed.
- [verdict](tests-evidences/verdict.json): passed.

## 🧐 Assumptions accepted

- The marketplace formats are Proposed; the plan names the Claude Code and Codex layouts, approved by the person, and [`packaging/marketplaces/tools.json`](../../../packaging/marketplaces/tools.json) alone holds them, so a correction stays local.
- The confirmation before the install is kept as the most conservative reading (D47, TKT-8).
- Publishing and checksumming the plugin are left to T9.07 and T9.06, consistent with the roadmap's scope and out-of-scope list.
- "The skills of the project" are the T6.13 command skill templates, with the project-name placeholder filled as "the current project".
- The engine is the PyPI package installed with `uv` or `pipx`; with neither, nothing is installed and the other D17 channels are named.
- Criterion 3 is checked at the plugin level (skills present, install skill ends with `hscaffold --version`); the real clean-machine install waits for publication.
- K01 and K02: the test files import the models at the top and could not collect before K08; the import-placement rule wins.
- K01: models are imported from full module paths, and exceptions from their exception package.
- K01: unknown or missing keys in the layouts file raise `pydantic.ValidationError`, a bad value the field's own `SEToolLayoutInvalid<Field>`.
- K02: the tests were updated to the approved interface; each fault counts as exactly one problem; the wording is not pinned.
- K03: the existing [`tests/packaging/marketplace/test_build.py`](../../../tests/packaging/marketplace/test_build.py) matched the brief and was left unchanged.
- K07: `None` for a required field raises the field's own exception; unsettled cases are left unasserted.
- K08: two-argument messages ("Invalid <field>: {value!r}.", "Must be ...") per SEException; "https://" alone is refused; a backslash is not treated as a separator (the layouts file is trusted data); entry faults raise the entry's own exception; the owner name is stripped.
- K04: an already installed `hscaffold`, of any version, is reported and left unchanged (D47); `uv` is preferred over `pipx`; the other D17 channels are named with the releases address only.
- K04: the `$` refusal in every skill is accepted for now, with a follow-up to narrow it.
- K04: the Codex manifest keys and the `claude plugin validate` submission warnings are not verified against the tools' documentation; accepted as Proposed, with a follow-up to confirm before publication.
- K05: a plugin with no format problem but a failing own check prints "passed (own check: failed)" and `main` returns 1; the own check runs only for a plugin without problems; an unloadable input returns 1 with one sentence.
- K06: the Codex layout and marketplace formats are marked Proposed in the README; the layout values are documented as written.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`packaging/README.md`](../../../packaging/README.md) | The parent README does not mention the new channel. Add REQ-T10-08 to its Delivers table, `marketplaces/` (builder, check, layouts, install template) to its Structure tree, the five marketplace models to its "models of the scripts" table, and [`tests/packaging/marketplace`](../../../tests/packaging/marketplace/) to Testing. Say in its Status note that the marketplace plugins are built and that their publication waits for T9.07. The plan left this README to the run because T7.05 held it. |
| [`packaging/marketplaces/plugin.py`](../../../packaging/marketplaces/plugin.py), [`tests/packaging/marketplace/test_plugin.py`](../../../tests/packaging/marketplace/test_plugin.py) | `_checked` refuses any `$` in every skill, command skills included. A future command skill that shows a shell variable (`$HOME`, `$env:PATH`) would stop the release build. Limit the `$` check to the filled install template, keep the double-brace check for every skill, and add a test with a command skill that holds `$`. |
| [`packaging/marketplaces/tools.json`](../../../packaging/marketplaces/tools.json), [`packaging/marketplaces/plugin.py`](../../../packaging/marketplaces/plugin.py), [`src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py`](../../../src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py), [`tests/packaging/marketplace/test_plugin.py`](../../../tests/packaging/marketplace/test_plugin.py), [`tests/model/core/packaging/marketplace/manifest/test_manifest.py`](../../../tests/model/core/packaging/marketplace/manifest/test_manifest.py) | Check the Codex layout against the Codex plugin documentation before T9.07 publishes anything. The manifest may need a `skills` key, and Codex may have a marketplace catalogue of its own. Also check the warnings `claude plugin validate` printed (no README in the plugin folder, no author, no marketplace description). Today the manifest model allows only the six keys. |
| [`tests/packaging/marketplace/test_build.py`](../../../tests/packaging/marketplace/test_build.py) | Criterion 3 is covered only up to the built plugin. When publication lands, add an end-to-end test that adds the built marketplace to Claude Code (`claude plugin marketplace add <folder>`), installs the plugin, installs the engine from a local wheel with `uv tool install` and runs `hscaffold --version`, skipped where `claude` is absent. |
| [`packaging/marketplaces/plugin.py`](../../../packaging/marketplaces/plugin.py), [`tests/packaging/marketplace/test_plugin.py`](../../../tests/packaging/marketplace/test_plugin.py) | `write()` uses each top-level key of the layouts file as a path segment and then runs `shutil.rmtree`. A key such as `..` would remove a folder outside the build. The file is trusted repository data, so the risk is low. Still, refuse a tool name that is not kebab-case in `tools()` or `layout()`, and test it. |
| [`src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py`](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py), [`src/hscaffold/model/core/packaging/marketplace/entry/entry.py`](../../../src/hscaffold/model/core/packaging/marketplace/entry/entry.py), [`src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py`](../../../src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py), [`src/hscaffold/model/core/packaging/marketplace/skill/skill.py`](../../../src/hscaffold/model/core/packaging/marketplace/skill/skill.py) | Four models repeat the kebab-case pattern with its name validator, and several repeat the non-blank string validator. Once a shared place in `model/core` is free to change, move them into a common base or helper. |
| [`src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py`](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py), [`src/hscaffold/model/core/packaging/marketplace/layout/layout.py`](../../../src/hscaffold/model/core/packaging/marketplace/layout/layout.py), [`packaging/marketplaces/plugin.py`](../../../packaging/marketplaces/plugin.py), [`packaging/marketplaces/check.py`](../../../packaging/marketplaces/check.py), [`packaging/marketplaces/tools.json`](../../../packaging/marketplaces/tools.json) | The identifiers use the British spelling: `MarketplaceCatalogue`, the `catalogue` field and method, the `catalogue/` folder and the `catalogue` key. AGENT.md asks for `catalog` in identifiers. The codebase already mixes the two, so this can wait for a naming pass. |
