## 🎫 T3.02: Review note (round 2, fixes confirmed)

**Verdict:** ✅ Approved · **Branch:** `feature/tickets` (uncommitted, ticket T3.02)

The blocking finding from round 1 is fixed: each tool's code now stays in its own adapter.

## 🆕 What changed

- **Each adapter gives its own rules layout.** The base adapter has a new `AiToolAdapter.rule_layout()` that returns `None` by default. The four first-party adapters override it and return their own layout.
- **`RuleRender` no longer knows any tool.** It takes the layouts that the setup and upgrade render steps collect from the adapters they loaded. Tests can still inject layouts directly.
- **A circular import is avoided.** The layout files no longer import their adapters, so their tool ID and file path are written as text. Contract tests check that these still match each adapter.
- **The test stand-in adapter returns the Claude Code layout.** It lives in `tests/lifecycle/echo.py`, which the person gave to task K22 in an approved plan change (Events table, 2026-12-14 15:09).

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Rules appear in the instruction file of all four chosen tools, each listed in the manifest | tests-evidences/pytest.txt (11146 passed), tests/setup/generation/step/render/rule/test_rules.py, tests/lifecycle/upgrade/rule/test_rules.py | ✅ Pass |
| 2. Nothing is rendered for a tool that is not chosen | tests/module/rule/render/test_render.py, tests-evidences/pytest.txt | ✅ Pass |
| 3. A TypeScript-only project gets no Python rule or Python convention test; no module holds code for one tool | tests/pack/typescript/rule/test_catalog.py; no tool name left in module/rule/ | ✅ Pass |
| 4. A file with two classes fails the Python pack's test, naming the file and "one class per file" | tests/pack/python/rule/test_suite.py | ✅ Pass |
| 5. Each Python pack convention test fails on its broken fixture | tests/pack/python/rule/test_suite.py | ✅ Pass |
| 6. A size limit shortens the render and a report names what was cut | tests/module/rule/render/test_render.py (LimitedLayout) | ✅ Pass |

ruff check, ruff format, mypy (1847 files) and pytest all pass on the ticket's changes merged onto `origin/develop` 9bde000c1741 (tests-evidences/verdict.json).

## 🔦 Look at first

- **How `RuleRender` picks layouts:** it uses the injected layouts if there are any, otherwise the ones it is offered. See `src/hscaffold/module/rule/render/render.py` (`layout()` and `renderings()`).
- **How layouts are collected:**
  - `src/hscaffold/module/setup/generation/step/render/render.py`, `harness()`.
  - `src/hscaffold/module/lifecycle/upgrade/scope_render.py`, `render()`.
- **New dependency from the adapter base to `module/`:** `src/hscaffold/adapter/ai/tool.py` now imports `hscaffold.module.rule.render.layout.layout.RuleLayout`, the engine interface that the layouts already used. The `layer-imports` and `pack-adapter-imports` checks pass.
- **Identity, permissions, company data isolation:** this change touches none of them.

## 🧐 Assumptions accepted

- **`Toolset.adapters(config, scope, scope)` loads every configured tool:** accepted. `RuleRender` still filters by the tools chosen in the configuration and by the files present, so criterion 2 still holds.
- **A tool with no layout gets a WARNING and nothing rendered:** accepted. Both callers in `src/` always pass the adapters' layouts.

## 🔜 Follow-ups

- The Claude Code, Cursor and Gemini layout docstrings should explain why their tool ID and path are written as text, as the Codex one does. Another option is one shared constant that both the adapter and its layout import.
- The setup step loads every configured adapter again for each adapter it renders. Collect the layouts once per render instead.
- Add a setup-step test with a stand-in adapter whose `rule_layout()` returns a stand-in layout, to show that a new tool needs no change to `RuleRender`.
- `src/hscaffold/adapter/ai/README.md` should mention the new `rule_layout()` hook.
