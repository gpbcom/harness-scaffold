## 🔍 Verdict: approve (confirm fixes, round 1 of this run)

The one blocking finding from the previous run is resolved, and the fix diff introduces no blocking defect. Eight follow-ups are recorded. None of them holds the merge.

## 🔍 What changed since the last review

- **The shared package README now describes both config/ and registry/.** This follows the owner's decision (PROGRESS.md, 12:33) that T0.06 and T0.07 finish back to back into one pull request. The self-contradiction at the old line 89 is gone, and the four `.graphify` files of `src/hscaffold/` and `src/hscaffold/config/` are now T0.06's tracked files.
- **D38 is applied across the models:** `harness.yaml` keys, enum values (`claude-code`, `github-projects`), section paths in messages and the keyring suffix `-key` are now kebab-case. `HarnessSection` reads and writes by alias only, so `main_branch` is now refused as an unknown key. Two new tests pin this.
- **The non-standard Validators banners are removed** (L-64).
- **The evidence was re-run:** mypy is clean (it was 37 errors), pytest gives 706 passed, harness pytest gives 2504 passed, and ruff passes.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Load then write gives the same bytes | `test_the_canonical_file_loads_and_is_written_back_with_the_same_bytes` (kebab-case canonical file); `tests-evidences/pytest.txt` | ✅ Pass |
| 2. `git.host: svn` names the field, the value and the expected values | `test_an_unknown_git_host_is_refused_with_the_path_the_field_and_the_value` | ✅ Pass |
| 3. An unknown key names the key and the keys allowed | `test_an_unknown_top_level_key_is_refused_with_the_keys_allowed`, `test_an_unknown_key_inside_git_is_refused_with_the_keys_allowed`, `test_a_snake_case_key_is_refused_as_unknown` | ✅ Pass |
| 4. A wrong type names the field and the expected type | `test_languages_that_is_not_a_list_is_refused_with_the_list_expected` | ✅ Pass |
| 5. A credential is refused on load and write, and its value is never shown | `test_a_credential_key_is_refused_and_its_value_never_printed`, `test_write_refuses_a_credential_and_creates_no_file` | ✅ Pass (a snake_case credential key is now refused as unknown, still without its value) |
| 6. A key ending `-key` that names a keyring entry is allowed | `test_keys_ending_in_key_are_accepted_and_kept`, `test_dump_writes_a_token_key_value` | ✅ Pass |
| 7. The six tests for every model pass | the six `test_*_config.py` files; `tests-evidences/pytest.txt`, `mypy.txt` | ✅ Pass |

## 🔦 Look at first

- **One pull request for T0.06 and T0.07.** `src/hscaffold/README.md` (Status note, step 6, the hubs at line 99) and `src/hscaffold/.graphify/` describe T0.07's registry, and the README links `models/registry/`. These are true only if T0.06's commit never reaches develop without T0.07's. Make sure T0.07 is finished before automerge can merge T0.06's pull request.
- **Credential guard after D38:** in `src/hscaffold/models/config/harness_section.py`, see `model_config` (the alias generator, `validate_by_name=False`), `validate_keys` (which now checks aliases) and `is_credential` (which now splits on `-` only). The writer in `src/hscaffold/config/harness_config_writer.py` walks the alias-dumped data, so its credential check still sees kebab-case keys. No value is quoted in any refusal of a credential or an unknown key.

## 🧐 Assumptions accepted

- The shared README and graph cover T0.06 and T0.07 together, because the owner decided that both tickets ship in one pull request.
- D38 is applied by hand on the owner's request. It is merged on develop (#176), so the `-key` wording of AC6 follows the specification.
- The Validators banners are removed, as L-64 allows only the two method banners.

## 🔜 Follow-ups

- Hold the push until T0.07's commit is in the same pull request (the README and graph of `src/hscaffold`).
- `is_credential` should split on both `-` and `_`, so that `api_token` is reported as a credential and not as an unknown key.
- The Testing section of `src/hscaffold/README.md` should also run `tests/config` and `tests/models`.
- Carried over from round 1:
  - The models/config README Status note still says the loader comes later.
  - A credential-named key nested in a container value is echoed.
  - The allowed values are hard-coded in two error actions.
  - Two test files keep constants and helpers at module level.
  - The writer's write is not atomic.
