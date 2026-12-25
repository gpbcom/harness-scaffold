# 🎫 T9.13: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

The relayed user message ("Yes") asked nothing of the reviewer, so nothing was done for it.

## 🆕 What changed

- A builder (`plugin.py`, `MarketplacePlugin`) writes one plugin for Claude Code and one for Codex into `build/marketplaces/<tool>/`. Each plugin holds the engine's T6.13 command skills, an `hscaffold-install` skill, a manifest at the version of `pyproject.toml`, and (for Claude Code) a marketplace catalogue. The layout of each tool is in `tools.json`.
- The install skill installs nothing without a yes. It stops if `hscaffold` is already installed, shows the pinned `uv tool install` or `pipx install harness-scaffold==<version>` command, runs it only after a yes in the chat, and installs nothing when neither tool is on the path.
- A checker (`check.py`, `PluginCheck`) judges each built plugin against the documented format, one problem per fault. It then runs the tool's own check, `claude plugin validate`, only when that program is on PATH, with no shell and with a timeout.
- Five frozen Pydantic models (`ToolLayout`, `PluginSkill`, `PluginManifest`, `CatalogueEntry`, `MarketplaceCatalogue`) type every document, so no public method returns a raw dictionary.
- The build reads and validates every input before it removes an earlier build, and the same inputs give the same bytes.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The manifests pass each marketplace's own validator, where the tool has one | `test_build.py::test_the_plugin_passes_the_own_check_of_claude_code_where_it_is_installed` (skipped without `claude`), `test_the_check_passes_the_plugin_of_each_tool`, `test_check.py::test_the_own_check_follows_the_exit_code_of_the_validator`; `tests-evidences/pytest.txt` | ✅ Pass (Codex has no known validator) |
| 2. One plugin for Claude Code and one for Codex, each built from the engine's skills | `test_build.py::test_the_build_makes_exactly_one_plugin_for_claude_code_and_one_for_codex`, `test_each_plugin_holds_every_command_skill_of_the_engine_and_the_install_skill` | ✅ Pass (formats Proposed) |
| 3. Clean machine: `hscaffold --version` works and the skills are there | `test_build.py::test_the_install_skill_names_the_exact_version_and_asks_before_installing`, `test_each_plugin_holds_every_command_skill...` | ✅ Pass at plugin level only, as the approved plan records; real install waits for publication |
| 4. Installs through a package manager the person has, only after confirmation | `test_build.py::test_the_install_skill_names_the_exact_version_and_asks_before_installing`, `test_plugin.py::test_the_install_skill_holds_its_commands_and_its_confirmation` | ✅ Pass |
| 5. The plugin's version is the engine's | `test_build.py::test_each_plugin_carries_the_version_of_the_engine`, `test_check.py::test_a_wrong_version_or_a_bad_name_is_reported_once` | ✅ Pass |
| 6. No change for someone who does not use the plugin; existing tests pass | `tests-evidences/pytest.txt` (43191 passed, 59 skipped), `test_build.py::test_building_and_checking_writes_nothing_in_the_repository`; no `src/` behaviour changed outside the new models | ✅ Pass |

## 🔦 Look at first

- **The install skill's wording:** `packaging/marketplaces/install.md.template`. The text of this file decides whether an agent installs anything without a yes. Read steps 1 to 5 and the final paragraph.
- **The destructive write:** `packaging/marketplaces/plugin.py` `write()` validates first, then runs `rmtree(folder / tool)`. The tool name comes from `tools.json` without validation (follow-up).
- **The external process:** `packaging/marketplaces/check.py` `own_check()`. The command comes from `tools.json`, shell operators are refused in `ToolLayout.validate_validator`, the command runs with no shell and with `TIMEOUT_S`, and the output is logged at WARNING.
- **Lint coverage of the scripts:** `checks.py` ran ruff only on the ticket's `src/` and `tests/` files, so `packaging/marketplaces/*.py` is linted only by CI's `ruff check .`. Expect CI to be the first lint of the two scripts.
- No identity, permission or company-data path is touched, and no secret is in code or logs.

## 🧐 Assumptions accepted

- **Marketplace formats (Proposed):** accepted. The plan approved the layouts, and `tools.json` alone holds them. Codex still needs confirming against its documentation (follow-up).
- **Confirmation before the install, uv before pipx, nothing installed without either, and an existing install left alone:** accepted. This is the most conservative reading (D47, TKT-8).
- **Publication and checksums left to T9.07 and T9.06:** accepted. This matches the roadmap and the out-of-scope list.
- **Criterion 3 checked at plugin level:** accepted. The approved plan records it, and an end-to-end test is a follow-up.
- **K01, K02, K03, K07 (test-writers):** accepted. They cover the collect-order of the imports, the model paths, one problem per fault, and leaving cases the brief does not settle unasserted.
- **K08 (models):** accepted. They cover the two-sentence messages, refusing 'https://' alone, entry faults raising the entry's own exceptions, and the stripped owner name.
- **K04 '$' refusal:** accepted for now. It is brittle for future command skills (follow-up).
- **K05 'passed (own check: failed)' with exit 1:** accepted.
- **K06 Proposed markers in the README:** accepted.

## 🔜 Follow-ups

- `packaging/README.md` does not mention the marketplace channel yet: not in its Delivers table, Structure tree, models table, Testing section or Status note (TKT-29).
- Limit the '$' check of `_checked` to the filled install template.
- Confirm the Codex manifest and catalogue against the Codex documentation, and the Claude Code submission warnings (README in the plugin folder, author), before publication.
- Add an end-to-end install test (local marketplace, then local wheel, then `hscaffold --version`) once publication lands.
- Refuse a tool name in `tools.json` that is not kebab-case before `rmtree`.
- Move the repeated kebab-case and non-blank validators into a shared base.
- Rename the `catalogue` identifiers to `catalog` (AGENT.md naming).
