# 🎫 T1.09: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T1.09`

## 🆕 What changed

- `CursorAdapter` implements I-T05-01 for Cursor / Grok Build at the project scope only. It lists 13 files: `AGENTS.md`, 8 files under `.cursor/` for the editor and 4 under `.grok/` for the `grok` command line. The guard hooks set `failClosed`, and `.grok/config.toml` denies the six git writes.
- Q9 is open, so a headless run is the `grok` executable alone, with the prompt on stdin. No argument is written and no version is read. A missing executable is reported by `check_available` and refused by `headless_command`, and every file is still listed.
- Three lacks are declared, each with its replacement: structured output, model tiers (every tier maps to `default`) and tool limits. No capability is left as a silent gap.
- `CursorOutputReader` reads stdout as plain text. When the text is one JSON object, it becomes the result. It never logs or quotes stdout or stderr.
- The templates and `templates.yaml` sit in the adapter's own `templates/` folder. Tests keep them equal to the `TEMPLATES` table and render each one through the real `TemplateRenderer` and `Generation` into a manifest.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The contract tests every adapter runs pass | `tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_contract.py` (all 10 `AiAdapterContract` checks); `tests-evidences/pytest.txt` | ✅ Pass |
| 2. `cursor` at project scope: `AGENTS.md`, `.cursor/`, `.grok/` written and in the manifest | `test_templates_generation.py::test_the_13_files_are_written_and_listed_in_the_manifest`, `test_cursor_adapter_files.py::test_the_thirteen_files_are_listed_in_order` | ✅ Pass |
| 3. No CLI agent: reported unavailable, every surface still written | `test_cursor_adapter_headless.py::test_a_missing_executable_is_reported_and_raises_nothing`, `::test_a_missing_executable_refuses_a_headless_command_and_logs_an_error`, `::test_a_missing_executable_still_lists_every_file` | ✅ Pass (checked at the adapter level; the doctor's wording is T1.10's) |
| 4. CLI agent installed: the adapter builds its command line (Proposed, Q9) | `test_cursor_adapter_headless.py::test_the_command_is_the_executable_alone_with_the_prompt_on_stdin` | ✅ Pass |
| 5. Global scope: none declared beyond the project, refused with the supported scope named | `test_cursor_adapter_scopes.py::test_the_global_scope_is_refused_naming_both_scopes_and_logged`, `test_cursor_adapter_files.py::test_the_global_scope_is_refused_and_nothing_is_written` | ✅ Pass |
| 6. No adapter imports another adapter | `tests/conventions` rule `pack-adapter-imports`, in `tests-evidences/pytest.txt` (3116 passed) | ✅ Pass |
| 7. Registry finds the adapter | Moved to T1.11 by the owner on 2026-12-06 | ➖ Not in this ticket |

## 🔦 Look at first

- **Safety of the generated guards:** `src/hscaffold/adapters/ai/cursor/templates/cursor/hooks.json`, `templates/grok/hooks/hscaffold.json` and `templates/grok/config.toml`. `guard-git` is fail-closed on `beforeShellExecution`, and the deny list equals `FORBIDDEN_ACTIONS`. The hook schemas and paths are Proposed (REQ-T13-09) and must be checked against the tools' documentation.
- **The headless command while Q9 is open:** `src/hscaffold/adapters/ai/cursor/cursor_adapter.py` (`_headless_command`, `_version`). It runs the executable alone, starts no process to read a version, and puts neither the model nor the tool list in the command.
- **No secret in logs:** `src/hscaffold/adapters/ai/cursor/outputs/output_reader.py`. Errors log only the exit code and the length of stderr. Tests plant a token and check it never shows up.
- **Path table and fallback:** `_target_path` uses the `TEMPLATES` rows first, then a per-kind fallback. The base `target_path` refuses CI and SKELETON before the fallback runs.
- No company data or identity is involved: the adapter reads no configuration and writes no file.

## 🧐 Assumptions accepted

- Q9 open: executable alone, prompt on stdin, no argument and no version read. Accepted, as REQ-T05-05 criterion 5 requires.
- Q14 open: both `.cursor/` and `.grok/` are written, with the paths Proposed. Accepted, as the roadmap row says.
- MCP files typed `PERMISSIONS`, since `FileKind` has no MCP kind. Accepted as the conservative choice.
- `.grok/agents/` not written, because its format is undocumented and grok reads `.cursor/agents/`. Accepted.
- Tiers, structured output and tool limits reported as lacks, with every tier on `default`. Accepted under REQ-T05-07.
- Criterion 3 checked at the adapter level, with the doctor report in T1.10. Accepted.
- Which adapter writes `AGENTS.md` when Codex is also chosen is left to T1.10. Accepted.
- K12: `grok` named as the command line, T1.11 named for registration and the AI adapters README, and the lacks and fail-closed guards described from the code. Accepted, all three match the code and T1.11's TICKET.md.
- K06: `Dict[str, str]` for the yaml entries in tests. Accepted, as it is test-only.

## 🔜 Follow-ups

- README: the forbidden actions are wrongly attributed to D7, and Cursor is left out of 'the adapters of the first release' (K12).
- Grok reads both `.cursor/` and `.grok/` hooks, so each hook runs twice. REQ-T13-09 criterion 5 needs the hook commands to be idempotent: record it for T1.10/T1.11.
- Share one `templates.yaml` loader in a `helpers.py` for the three template test files (K06).
- Move the module-level test helpers and the `SECRET` constant into the classes or a `helpers.py` (K01, K04).
- The cursor folder's `.graphify/` graph is not in the ticket's recorded paths. `finish` redraws stale graphs in its clean tree, so check that the committed README's graph link resolves once the ticket is merged.
