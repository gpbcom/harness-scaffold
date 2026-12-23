# 🎫 T5.16: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T5.16`

Round 3 only confirmed the fixes of the two blocking README findings. Both are resolved, and the diff since the last round changes only documents and evidence, no code.

## 🆕 What changed

- Each of Claude Code, Codex, Gemini CLI and Cursor takes its tier models from its provider's catalogue, a YAML file, with the same models as before.
- A generic reasoning level (`low`, `medium`, `high`) becomes the provider's own setting, through `setting_for_reasoning`.
- A request may carry a reasoning level and a turn limit. Claude Code passes both, Codex passes the level only, and Gemini CLI and Cursor pass neither.
- A tool that cannot take a level or a turn limit reports it as a lack, and the engine's time limit stands in for the turns. Antigravity CLI now reports six lacks, with no source change.
- This round: the READMEs of `adapter/ai/` and `adapter/ai/antigravity/` now say what the code does.

## ☑️ Acceptance criteria

The tests below are in `tests/contract/ai/catalog/`. The full run is `tests-evidences/pytest.txt`: 13503 passed, 19 skipped, on the ticket's changes merged onto `origin/develop`.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Each catalogue gives the model T5.02 maps today, and its contract suite is unchanged | `test_a_tier_gives_the_model_of_today`; no existing file of `tests/contract/ai/` is changed | ✅ Pass |
| 2. Each reasoning level gives the provider's setting | `test_a_level_gives_the_setting_of_the_provider`; Cursor has none: `test_cursor_gives_none_for_every_level` | ✅ Pass |
| 3. A catalogue holds the turn limit, context and prices, or `not known` | `test_every_tiers_model_has_an_entry_whose_unknown_figures_are_not_known` | ✅ Pass |
| 4. A missing turn limit or reasoning setting is reported, with the time limit instead | `test_a_level_is_a_lack_where_the_tool_has_no_setting_for_it`, `test_a_turn_limit_is_a_lack_where_the_tool_has_none` | ✅ Pass |
| 5. The suite builds each adapter's command for every tier and level | `test_the_command_is_built_for_every_tier_and_level` | ✅ Pass |
| 6. Without the new keys, everything behaves as today | `test_a_request_without_the_new_keys_builds_todays_command`, and the full run | ✅ Pass |

`tests-evidences/verdict.json` shows ruff, mypy, pytest, the ticket references and the plan view passing. The structure check with open tickets was skipped, as no other ticket is open. No evidence file covers `readmes.py check`, and this read-only review did not run it.

## 🔦 Look at first

- The values and options the specifications do not give, yours to confirm: `src/hscaffold/catalog/data/google.yaml` (budgets 1024, 8192 and 24576), and `REASONING_ARGUMENTS` and `TURN_ARGUMENTS` in `src/hscaffold/adapter/ai/claude/code.py` and `src/hscaffold/adapter/ai/codex/codex.py`.
- How a lack is derived and reported: `lacks()` and `lacks_for()` in `src/hscaffold/adapter/ai/tool.py`.
- What is refused and logged when a catalogue is broken: `src/hscaffold/catalog/provider/file.py`. It logs paths and type names, never the file's content.
- Identity, permissions and company data isolation: the ticket touches none of them.

## 🧐 Assumptions accepted

- **Reasoning values and command options:** accepted as the conservative choice. They have no effect until a request sets a level or a turn limit. Please confirm them.
- **Gemini CLI's budget is in the catalogue but not passed:** accepted, as the lack is reported.
- **Figures left `not-known`:** accepted, none is invented.
- **No `catalogues` pin, no `ai-tools[].tiers`, no catalogue update:** accepted, the first two are Proposed and the last is T5.19.
- **Packages named `catalog`, where TICKET.md writes `catalogue`:** accepted, `AGENT.md` asks for it.
- **Antigravity CLI keeps `TIER_MODELS`:** accepted, TICKET.md names four adapters only.
- **`AgentRun` does not put a request's lacks in its result yet:** accepted, the adapter reports and logs them.

## 🔜 Follow-ups

- `src/hscaffold/adapter/ai/README.md`: `<provider>` in a Mermaid label may be dropped when rendered, and two return types should be shown as optional.
- `src/hscaffold/adapter/ai/antigravity/README.md`: smooth the sentence of lines 58-59, and remove a stray `,.` on line 103.
- `PLAN.md`: K14's brief, its `done_when` and one assumption still say the two READMEs are not its own.
