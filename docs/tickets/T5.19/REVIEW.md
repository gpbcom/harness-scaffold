# 🎫 T5.19: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T5.19`

The relayed request "Start T5.19, T6.12 and T6.13" was meant for the coordinator, not this review. I did not act on it.

## 🆕 What changed

- `hscaffold workflow update` checks each pinned workflow pack and model catalogue for a newer version (newest tag first). It turns signature, engine-range, neutrality and unsigned-over-signed failures into named refusals, prints a "Packs and catalogues" preview with per-setting differences, and asks once through `WriteApproval`.
- An approved update is a single write. `PackSnapshot` copies the lock and each affected store folder, puts them back if any install fails, and the checkouts are always removed. `harness.yaml` is never written, because the pins and hashes live in the lock (this is an assumption of the approved plan).
- `--rollback <pack>` offers the previous version of one pin. A name that is not pinned, has no previous version, or is pinned as both a workflow pack and a catalogue is refused with exit code 2 (USAGE).
- `workflow new --from default [--name]` copies a shipped pack to `.hscaffold/workflows/<name>.yaml` once the person approves. The file is written whole, a second run reports "Already up to date.", and a different existing file is never overwritten. `workflow check` reuses T5.17's `WorkflowPackCheck`, and `workflow explain` prints a Mermaid flowchart.
- The new models `PackChange`, `PackRefusal` (with `PackRefusalReason`) and `WorkflowUpdatePlan` come with their exceptions, and there is a new `SEWorkflowError` family.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Newer catalogue, `--dry-run`: models, reasoning, turn limits and prices listed, no file changed, exit 0 | `test_dry_run.py::test_a_newer_catalogue_is_previewed_with_each_change`, `test_a_dry_run_writes_neither_the_lock_nor_the_store`, `tests/command/workflow/test_workflow.py::test_a_dry_run_of_update_writes_nothing` | ✅ Pass |
| 2. Preview, nothing written until confirmed, new pins and hashes, engine not reinstalled, second run does nothing | `test_write.py::test_a_confirmed_question_writes_after_the_preview`, `test_yes_pins_the_new_version_and_keeps_the_previous_one`, `test_a_second_run_is_up_to_date_and_changes_no_file` | ✅ Pass (pins live in the lock, `harness.yaml` stays unchanged, see assumptions) |
| 3. No terminal and no `--yes`: preview printed, nothing written, exit 1 | `test_write.py::test_nothing_is_written_without_approval[False--FAILURE]` | ✅ Pass |
| 4. Signature does not verify: that pack not offered, the others are, the report names it | `test_refusal.py::test_a_refused_version_is_named_and_not_written[untrusted-key]`, `test_a_refused_pack_does_not_hold_back_another` | ✅ Pass |
| 5. Engine range excludes the engine: listed as incompatible with the range it needs, not installed | `test_refusal.py::...[engine-excluded]`, `test_an_incompatible_version_is_listed_with_the_range_it_needs` | ✅ Pass |
| 6. `--rollback`: previous pin and hash back in force | `test_rollback.py::test_a_rollback_brings_the_previous_version_and_hash_back` | ✅ Pass |
| 7. Unreachable source or failing write: source or file named, nothing half written, exit 1 | `test_refusal.py::test_an_unreachable_source_is_named_and_nothing_is_written`, `test_write.py::test_a_failing_write_names_the_path_and_leaves_everything_as_before`, `test_the_second_pack_failing_leaves_the_first_unchanged_too` | ✅ Pass (exit code 1 comes from the error's EXIT_CODE through `ErrorReport`) |
| 8. Nothing newer: "Already up to date.", nothing written, exit 0 | `test_dry_run.py::test_nothing_newer_is_already_up_to_date`, `test_a_project_with_no_pin_is_already_up_to_date` | ✅ Pass |
| 9. `workflow new --from default` copies the default pack into the project | `custom/custom/test_new.py::test_with_yes_the_default_pack_is_copied_and_reads_back_equal_to_the_shipped_one`, `test_workflow.py::test_new_with_yes_writes_the_team_pack_and_exits_0` | ✅ Pass |
| 10. `workflow check` refuses a pack that names a vendor or removes a control, and changes no file | `custom/custom/test_check.py::test_a_pack_that_removes_the_code_review_of_the_person_is_refused`, `test_a_pack_whose_step_names_a_vendor_word_is_refused` | ✅ Pass |
| 11. `workflow explain` draws the steps, no file changes | `custom/custom/test_explain.py`, `test_workflow.py::test_explain_prints_a_flowchart_and_changes_no_file` | ✅ Pass |
| 12. No `orchestrator.workflow`: runs `default` as before, existing tests pass | `tests-evidences/pytest.txt` (38846 passed, 59 skipped, onto `origin/develop` f6654f571) | ✅ Pass |

## 🔦 Look at first

- **Write safety, all or nothing:** read `WorkflowUpdate.apply` and `_planned` (the try/finally with a completion flag that removes checkouts on any failure) in `src/hscaffold/module/lifecycle/workflow/update/update.py`, and `PackSnapshot.take`, `restore` and `_put_back_pack` (move aside, `os.replace`, put back if the move fails) in `src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py`.
- **Signatures and trust:** `_offered` turns the source's signature, range and neutrality errors into refusals and refuses unsigned over signed. `apply` passes the pin name as `trusted_name`, so an unsigned-over-unsigned update installs under the general confirmation (follow-up 1). Files: `update.py`, `preview.py`.
- **Approval:** `update()` and `CustomWorkflow.new()` both go through `WriteApproval.confirm` and `settle`. No terminal and no `--yes` writes nothing and exits 1, and a declined answer exits 0. Files: `update.py`, `custom/custom.py`.
- **Logs:** no pack content or source URL is logged. Refusal details, which may quote a source, are printed to the person only. Files: `update.py`, `preview.py`, `difference.py`.
- There is no company data and no identity or permission code in this ticket.

## 🧐 Assumptions accepted

- The pins, hashes and previous versions live in `hscaffold.lock` and `harness.yaml` is never rewritten: accepted. The plan records it, E-F3-04 puts the versions, signatures and hashes in the lock, and today's HarnessConfig has no `packs` or `catalogues` key.
- The team's pack lives in `.hscaffold/workflows/` rather than `.hscaffold/overrides/`: accepted. It keeps upgrade and doctor behaving as today (D47).
- A declined confirmation exits 0: accepted, as the UC-F3-08 flowchart shows.
- Unsigned over unsigned is offered, unsigned over signed is refused: accepted as the plan's conservative reading, with follow-up 1.
- The workers' wording, ordering and narrow-scope assumptions (K01 to K19) are accepted. Each is conservative, recorded and tested where it changes behaviour.

## 🔜 Follow-ups

- Mark an unsigned offered version in the preview change line, so the person sees it before approving (REQ-T01-07 AC2, which is Proposed), and add a test for unsigned over unsigned. Files: `update.py`, `preview.py`, `test_preview.py`, `test_refusal.py`.
- Check that the NAME of `workflow check` and `workflow explain` is a pack name before building `.hscaffold/workflows/<name>.yaml`. Today `../x` reads outside the folder, though only as a read from the person's own input. Files: `custom/custom.py`, `test_check.py`.
- In `src/hscaffold/command/README.md`, say the commands use the project root only, not the home folder as well.
- In `src/hscaffold/module/lifecycle/README.md`, remove the doubled blank line after the errors table.
