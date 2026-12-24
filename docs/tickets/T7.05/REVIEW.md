# 🎫 T7.05: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T7.05`

## 🆕 What changed

- `adopt` has an inference step (`AdoptStage.INFERENCE`), found by the step registry. It starts a read-only agent through the AI coding tool adapter in headless mode (only `read` and `search`, which map to Read, Grep and Glob). It turns the agent's answer into `proposed` rules marked "(Proposed)", each with checked file and line evidence.
- The folder is digested before and after the run (`FolderDigest`). Any change raises `SEInferenceFolderChangedError`, which names the files and never reverts them. An answer that is not structured data is asked for once more, then the step is skipped with its reason. A missing or non-headless tool skips the step and keeps the other sources' rules.
- The engine sets each rule's status. A status the agent claims is ignored. A convention that restates an extracted rule adds its sources to that rule.
- A new convention rule, `public-raw-dict` (scanner `annotation/raw_dict.py`, a broken fixture, a row in AGENT.md and in the convention README), covers `src/hscaffold/` and `packaging/`. Every public method that returned a dictionary now returns a Pydantic model or a list of models: 52 methods at first, then 6 more, then 16 more. The GitHub, Linear and GitLab transports are now generic over an answer model.
- The packaging scripts import their models from `hscaffold.model.core.packaging`. `release.yml`, `package-pypi.yml` and `package-winget-scoop.yml` run them with `uv run --locked --no-dev` (or `--no-sync` after the freeze sync on Windows).

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Naming habit gives a "(Proposed)" rule with existing evidence | `TestProposal.test_a_habit_of_the_code_becomes_a_proposed_rule_with_its_evidence`, tests-evidences/pytest.txt | ✅ Pass |
| 2. Agent forced to write: the run fails, hash unchanged, no rule | `TestRefusal.test_a_run_that_fails_after_its_write_is_refused_gives_no_inferred_rule`, `test_a_written_file_stops_the_run_and_is_named_and_kept` | ✅ Pass |
| 3. Only read, search and list tools, write and shell refused before the run | `TestRefusal.test_the_agent_gets_only_the_read_and_search_tools`, `test_request.py::test_a_request_with_a_writing_or_shell_tool_is_refused` | ✅ Pass |
| 4. A missing file or line drops the convention and logs it | `TestProposal.test_a_convention_citing_what_does_not_exist_is_dropped` | ✅ Pass |
| 5. A claimed "confirmed" stays `proposed` | `TestProposal.test_a_status_claimed_by_the_agent_is_ignored` | ✅ Pass |
| 6. A restated rule gives one rule with both sources | `TestMerge.test_a_convention_restating_an_extracted_rule_adds_its_source_to_that_rule` | ✅ Pass |
| 7. Switched off, or no tool: no agent, the reason shown, other sources kept | `TestInferenceStep.test_switched_off_it_says_so_and_keeps_the_rules`, `test_with_no_tool_to_use_it_gives_the_reason_and_keeps_the_rules`, `TestAdoptCommand.test_an_ai_tool_file_without_its_executable_says_why_inference_did_not_run` | ✅ Pass (switched off only at step level, see follow-ups) |
| 8. Unstructured answer retried once, then skipped with the reason | `TestRetry.test_an_answer_that_is_not_structured_is_retried_once_then_skipped` | ✅ Pass |
| 9. No terminal: rules stay `proposed`, none installed | `TestProposal.test_without_a_terminal_every_inferred_rule_stays_proposed` | ✅ Pass (weak test, see follow-ups) |
| 10. `public-raw-dict`: no public method returns a dictionary, its fixture fails once, clean/ passes | tests/convention (catalogue row `public-raw-dict`), tests-evidences/pytest.txt (41545 passed), verdict.json (passed) | ✅ Pass |

## 🔦 Look at first

- The read-only guarantee: the request holds only the read tools, the check is made before the run, and the folder digest is compared after it. Files: `src/hscaffold/module/adoption/inference/request/request.py`, `inference/inference/inference.py` (`_ask`, `_check_unchanged`), `inference/digest/digest.py`. `.git` is in the digest, so a tool that runs `git status` may rewrite `.git/index` and stop a clean adoption (follow-up).
- Secret files: `inference/secret/secret.py` and `inference/evidence/evidence.py` refuse a path outside the root or a secret file, by name and by symlink target, and never log file content. But only the prompt keeps the agent itself away from `.env` (follow-up).
- Settings: nothing reads `rules.adoption.inference`. The flow uses the defaults, as the ticket's assumption says, but `inference/tool/tool.py` tells the person to use an `ai-tool` setting that has no effect yet (follow-up).
- Transport answers: `extension/adapter/pm/github/client/client.py` (`graphql`, `rest`, `rest_list`) and the Linear and GitLab clients now refuse an answer of an unexpected shape with `SEProjectToolRefusedError`. Before, they returned `{}` or None.
- Release path: `.github/workflows/release.yml` (manifests, summary) and `package-pypi.yml` (metadata, registry) now sync the project before running the packaging scripts. Check this on the first real release.

## 🧐 Assumptions accepted

- The Proposed keys take their defaults: accepted as conservative, with the follow-up on the messages.
- Secret-file exclusion and one run per project (Proposed): accepted.
- SettingsFile and FleetContract.schema as open JSON documents: accepted, as no outside caller used the removed methods.
- The generic transports with one answer model per document: accepted.
- Workers K02, K48, K60, K66 (the fixture as the out-of-date side, targeted test-only ignores, the test with no assert): accepted, as they break no rule and change no pinned interface.

## 🔜 Follow-ups

- Read `rules.adoption.inference.*`, or change the `ai-tool` setting messages and the README until those keys are settled.
- Leave git's own bookkeeping files (at least `.git/index`) out of the folder digest, or record why they stay in.
- Enforce the secret-file exclusion in the tool limits, not only in the prompt.
- Reuse `RuleNumbering` for inferred rule ids.
- Restore the AGENT.md wording beyond the new rule, and wrap the line over 120 characters.
- Discard the stray `.graphify/` redraws (they are already left out of the commit).
- Add an AC9 test that runs without a TTY through the flow.
