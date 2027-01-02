🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D42 CI minutes spent where they find faults

# 📜 D42 CI minutes spent where they find faults

**Status:** ✅ decided by the owner on 2026-12-08

## 🗺️ Context

The repository is private, on GitHub Free: $12 of runner time a month (2,000 Linux minutes), with a macOS minute at ten
times and a Windows minute at about twice the price of a Linux one, each job rounded up to a whole minute, and 500 MB
of artifact storage. P0 asked that "every pull request runs lint, format, type check and tests on the three systems"
([P0](../../00-vision/roadmap/phases/01-p0-foundations.md), T0.03). By 2026-12-06 GitHub warned that 90 % of the
month's minutes were used: rebuilt job by job, the six first days of December cost $12.91, 60 % of it on macOS and 39 %
on the rounding of jobs that ran for seconds, and the frozen binaries uploaded by every run held 1.8 GB.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Linux on each pull request, every system every night and at each release; each job only when its inputs changed; binaries uploaded only for a release; the small jobs on the 1-core runner** | About $0.03 a pull request instead of $0.21. A fault that shows on Windows or macOS only is found the next night, or before the merge with the label `full-matrix` |
| The three systems on each pull request, and pay the overage or GitHub Pro | Nothing found later, but about $65 a month at December's pace, and Pro's allowance spent in ten days |
| A public repository | Standard runners are free, but when to open the code is a separate choice |

## 🔑 Choice

`ci.yml` starts with a job, `scope`, that decides what a run tests:

- **A pull request** runs the engine's checks and the freeze test on Linux and Python 3.11, and only when it changes
  what they read: every file but the specification, ticket and harness pages and the harness's files other than
  Python. The bootstrap harness's job runs only when the pull request changes what its tests read, the enforcers of
  `.claude/rules/enforcement.json` included.
- **Windows, macOS and Python 3.14** run every night when `develop` changed in the last day, on a release or a hotfix,
  on a push to `master`, by hand, and on a pull request labelled `full-matrix`.
- **The frozen binaries** are uploaded for a release, a hotfix, a push to `master` or a run by hand, and kept 7 days.
- **`gitflow` and `automerge`** run on the 1-core runner, `ubuntu-slim`, at a third of the price. `automerge` still
  waits for both workflows, since the last one to end may merge.

## 🖋️ Decided by

The owner, on 2026-12-08, answering "Go ahead" to a study of the GitHub Actions minutes and storage the repository used in December 2026.

## 🌱 Consequences

- The three systems of P0 are tested every night and at each release, not on each pull request.
- `tests/ci/workflows/test_ci_workflow.py` runs the job `scope` on each kind of change and checks the triggers, the
  conditions, the runners, the time limits and the upload.
- A change to `.github/workflows/` is still merged by a person (TKT-15).

## 🔗 Related

[D34 A bootstrap harness copied from the source project's](d34-bootstrap-harness-copied-from-simpleerp.md), [D8 Apache-2.0 licence](../vision/d8-apache-2-licence.md)

---

⬅️ [D41 One credit check shared by every session](d41-one-credit-check-shared-by-every-session.md) · ⬆️ [Up](README.md) · ➡️ [D43 Workflows as provider-neutral data](d43-workflows-as-provider-neutral-data.md)
