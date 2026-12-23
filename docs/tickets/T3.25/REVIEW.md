# 🎫 T3.25: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T3.25`

## 🆕 What changed

- `hscaffold rule add DRAFT [--yes]` reads a YAML draft and checks it, then proves its enforcers on the broken and clean examples in a temporary stage that links to the project. Nothing in the project changes during the proof.
- Next it shows a preview: the examples' results, the severity, the backlog and every file it would create or change. It saves the page, rule file, two examples, index entry and registry entry only after a yes or the person's `--yes`. The saved rule is checked again, and all files are restored if that check fails.
- If an agent passes `--yes` (`HSCAFFOLD_AGENT` set), the command is refused before anything is read. With no terminal and no `--yes`, it shows the preview, writes nothing and exits 1.
- If the scope covers existing project files, the new rule starts as `warning`, and its `backlog` lists the files that already break it (BR-F7-08).
- The `rule-add` skill is rendered for Claude Code, Codex, Gemini, Antigravity, Cursor and Grok. It tells the agent to write the draft outside the project, never pass `--yes`, and redraft up to three times.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A draft that fails its proof is not saved, and the example and file are named | `TestRuleAddCommand.test_a_draft_that_does_not_prove_itself_exits_1_and_names_the_example`, `TestRuleAdditionProof.test_a_broken_example_that_passes_saves_nothing`, `test_a_clean_example_that_is_flagged_saves_nothing` | ✅ Pass |
| 2. An approved rule is saved with its page, index entry and registry entry, and `rule check` passes | `TestRuleAddCommand.test_a_proved_draft_with_yes_is_saved_and_the_check_passes`, `TestRuleAdditionSaving.test_an_approved_rule_writes_its_six_files`, `test_the_registry_and_the_rule_file_hold_the_enforcer` | ✅ Pass |
| 3. Without approval, or with no terminal and no `--yes`: nothing written, exit 1 | `TestRuleAddCommand.test_without_yes_and_with_no_terminal_the_preview_is_shown_and_nothing_is_written`, `TestRuleAdditionApproval.test_an_answer_other_than_yes_shows_the_preview_and_writes_nothing` | ✅ Pass |
| 4. An agent's `--yes` is refused | `TestRuleAddCommand.test_yes_from_an_agent_is_refused_and_nothing_is_written`, `TestRuleAdditionApproval.test_an_agent_with_yes_is_refused_before_the_draft_is_read` | ✅ Pass (through the environment marker; T3.30 adds the hook) |
| 5. Existing breaking code: the rule starts as a warning, and its backlog lists the files | `TestRuleAddCommand.test_a_project_file_that_breaks_the_rule_makes_it_a_warning_with_its_backlog`, `TestRuleAdditionWarning.*` | ✅ Pass |
| 6. Today's behaviour unchanged, existing tests pass | `tests-evidences/pytest.txt` (18276 passed), `mypy.txt`, `ruff-check.txt`, `ruff-format.txt`, `onto-develop.txt` | ✅ Pass (adapter inventory tests had their pinned counts raised for the new skill; see follow-ups) |

## 🔦 Look at first

- The approval gate and the agent refusal: `_approved` and the first lines of `add_draft` in `src/hscaffold/module/rule/draft/addition.py`.
- The stage's safety. It unlinks every symbolic link before removing folders, so no project file can be deleted: `src/hscaffold/module/rule/draft/stage/stage.py`.
- All-or-nothing writing with byte-exact undo: `src/hscaffold/module/rule/draft/write/write.py`, and `_save` in `addition.py`.
- The backlog scan runs enforcers on real project files before approval: `src/hscaffold/module/rule/draft/backlog/backlog.py` (first follow-up).
- Small changes to existing code: `RuleIndexFile.check_length` is now public, and `append_text` computes the index text without writing it. The registry now keeps an enforcer's `command` and `pattern` when it is rendered again. `rule check` names an enforcer once when the registry and the rule file both list it.
- No company data, identity or secrets are involved. Logs carry only IDs, paths and counts, never rule text.

## 🧐 Assumptions accepted

- "(Proposed)" name, rule file format and examples folders of UC-F7-08: accepted, recorded in TICKET.md.
- Three redraft attempts: accepted. The skill carries it.
- `HSCAFFOLD_AGENT` as the agent marker (plan decision): accepted. REQ-T08-07 leaves the name open, and T3.30 must set it and reuse the name.
- Warning as soon as the scope covers an existing file (plan decision): accepted as the conservative reading of BR-F7-08.

## 🔜 Follow-ups

- Run the backlog scan in the stage, or refuse fixer commands, so nothing can touch the project before approval. Also bound or report long scans.
- Check the byte budget before the preview (UC-F7-08 error flow 3), so a saved rule can never make `rule check` fail.
- The skill hard-codes 'at most three lines' while `statement-lines-max` can be configured.
- The `module/rule/README.md` 'Why' bullet understates when a rule starts as a warning.
- Record in IMPLEMENTATION.md why the existing adapter inventory tests changed their counts.
