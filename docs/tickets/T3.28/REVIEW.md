## 🎫 T3.28: Review note (round 2, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/T3.28`

The only round 1 blocking finding is fixed. No change since tree `6956b7fe` adds a blocking defect. The fix changes only READMEs, the plan's file list, PROGRESS events and refreshed evidence. It changes no code.

## 🔍 What changed (in this round)

- `extension/README.md` now names `generic` in the four places it was missing: the `pack/` row, the registry's entry points, the diagram and the tree. This matches `pyproject.toml`.
- `extension/pack/README.md` now names `generic/` in the overview, the delivers table (REQ-T02-06), the diagram, the tree and the related links. It also has a new paragraph on the flag `TAKES_COMMANDS` and the optional operations `configured()`, `lacks()` and `propose_commands()`, with their base-class defaults. Each one was checked against `pack.py`.
- `model/README.md` now lists `SELanguagePackCommandsRefusedError` (exit code `ExitCode.USAGE`) and has entries for `PackLack` and `CommandProposal`. Their fields, defaults, `LINE_MIN` and exception names match the code.
- The generic pack README now says that `PackSet.lacks` logs each lack as a warning and that `hscaffold doctor` reports one warning per lack. Both are true in the code.
- `readmes.py check` prints nothing for `extension/`, `extension/pack/`, `extension/pack/generic/` and `model/`. `tests-evidences/verdict.json` is now `passed: true`: the 2 pytest failures of the earlier run (a worktree path with accents in `test_retry.py`, a telemetry count) are gone in the new run of the same suite.

## ☑️ Acceptance criteria

The behaviour was judged in round 1. This round changes no code, so those results stand.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Declared commands run as the five commands of I-T02-01 | tests-evidences/pytest.txt (tests/extension/pack/generic/) | ✅ Pass |
| 2. An undeclared command is reported with its replacement, and the run goes on | tests-evidences/pytest.txt (tests/module/setup/generation/test_lack.py, tests/module/lifecycle/doctor/pack/) | ✅ Pass |
| 3. Proposals for adopt, each with file and line, nothing written | tests-evidences/pytest.txt (tests/extension/pack/generic/) | ✅ Pass |
| 4. Rules of kind command, pattern, test, review and structure work | tests-evidences/pytest.txt | ✅ Pass |
| 5. No skeleton file and no convention test | tests-evidences/pytest.txt | ✅ Pass |
| 6. Contract suite of I-T02-01 passes | tests-evidences/pytest.txt (tests/contract/language/pack/) | ✅ Pass |
| 7. Python and TypeScript projects are unchanged | tests-evidences/pytest.txt | ✅ Pass |
| 8. No new keys means today's behaviour | tests-evidences/verdict.json (all checks passed) | ✅ Pass |

## 🔦 Look at first

- The refusal of `commands` by a pack that takes none, and the doctor check that never raises: `src/hscaffold/extension/pack/pack.py` (`configured`), `src/hscaffold/module/lifecycle/doctor/doctor.py` (`_pack_checks`).
- How lacks are reported: `src/hscaffold/module/setup/generation/pack/set.py` (`lacks`) and `src/hscaffold/module/setup/generation/generation.py`, where lacks become skipped steps.
- No identity, permission or company-data path is touched.

## 🧐 Assumptions accepted

- The three parent READMEs go to K16 (PROGRESS.md, 2026-12-19 01:45). Accepted: TKT-29 requires these READMEs, and the change is documentation only.

## 🔜 Follow-ups

- `extension/pack/README.md`, Status note: `generic` is listed with the packs that "declare their hook sets as data", but it has none. "both packs" should now say three.
- `extension/pack/generic/README.md`: the "does not include" list repeats the paragraph above it. "Two optional operations" is followed by four items. The done screen of `init` (lacks shown as skipped steps) should be named again.
