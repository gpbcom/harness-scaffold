# 🎫 T2.13: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T2.13` (confirm fixes, round 3)

## 🆕 What changed

- Since tree 9b886c49 the fix changes documentation only. It changes no code and no test.
- `src/hscaffold/modules/setup/README.md` now describes `hscaffold init` from start to finish. The wizard ends in memory, `InitFlow` goes on to the summary, and `SetupGeneration` is called once the summary is confirmed. The Structure tree lists the new folders.
- `src/hscaffold/commands/README.md` now gives the order `SetupLaunch` really follows: resume first, then `InitFlow` or the replay. It also gives the exit codes 0, 1, 2 and 130 as the code returns them.
- K12 now owns `src/hscaffold/commands/README.md` in PLAN.md, and PROGRESS.md records this as an event.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A scripted `init` asks, shows the summary, saves `harness.yaml` and generates | tests-evidences/pytest.txt (tests/e2e/inits/) | ✅ Pass (unchanged since round 1) |
| 2. A refused summary leaves the folder as it was | tests-evidences/pytest.txt | ✅ Pass (unchanged) |
| 3. A killed `init` resumes through T2.09 before any question | tests-evidences/pytest.txt | ✅ Pass (unchanged) |
| 4. The saved `harness.yaml` replays to the same files | tests-evidences/pytest.txt | ✅ Pass (unchanged) |
| 5. The screens are shown in order by one command | tests-evidences/pytest.txt | ✅ Pass (unchanged) |

The full checks were not run again because no code changed (tests-evidences/reused-verdict.txt). mypy.txt now shows success.

## 🔦 Look at first

- The new exit-code list in `src/hscaffold/commands/README.md` (step 9). Compare it with `src/hscaffold/modules/setup/launches/launch.py` and `src/hscaffold/modules/setup/interruptions/interruption.py`. They agree.
- This ticket touches no identity, permission or company-data path.

## 🧐 Assumptions accepted

- A refused summary exits 0 with nothing written. The README describes what the code does, and the specifications fix no exit code for it: accepted.
- `commands/README.md` is now K12's file. This changes ownership, not scope: accepted.

## 🔜 Follow-ups

- The Structure tree of setup/README.md lists the new folders out of order, and line 174 uses a semicolon.
- Record a run of `readmes.py check` for the setup and commands folders among the evidences.
