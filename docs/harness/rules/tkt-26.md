# <a id="tkt-26"></a>TKT-26: A release reaches master by itself

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-26).

**Rule:**

- A release is started on `develop`, by the person, with `/release` or `gh workflow run release.yml --ref develop [-f
  version=x.y.z]` (the next minor version after the last `v*` tag by default, `0.1.0` first). Nobody commits by hand
  after that, and nobody merges by hand.
- `.github/workflows/release.yml` runs **every suite of CI** on that commit, with every service, package and front end
  selected. Only when all of them pass does it write, with `.github/scripts/releases/release_notes.py`, on `release/<version>`:

  | File | Holds |
  | --- | --- |
  | `CHANGELOG.md` | A new section on top: one line per commit of each pull request merged since the last release, grouped by kind (tickets, harness, specifications, CI/CD and fixes, other) |
  | `docs/releases/v<version>/RELEASE_NOTES.md` | The tickets delivered with the features, use cases and business rules they deliver (`F6`, `UC-F6-01`, `BR-F6-01`), the test summary, the changes by kind |
  | `docs/releases/v<version>/TEST_REPORT.md` | One row per test suite (passed, failed, skipped, time) and the verdict |
  | `docs/releases/v<version>/tests/` | The raw reports: the JUnit XML of pytest and the reports of Vitest and Playwright |

  then opens the pull request to `master`, labelled `automerge`. **No release reaches `master` without its test
  reports:** `release_notes.py write` refuses to write anything when CI left no report.
- Every CI run keeps its test reports as `test-report-*` artifacts, failed runs included.
- `.github/workflows/automerge.yml` merges the release into `master` once every check passed (merge commit), tags
  `v<version>`, publishes the GitHub release with the release notes, and opens the way back to `develop`, which it
  merges the same way, then deletes `release/<version>` (TKT-25). GitHub deletes the release branch itself when a
  person's token merges it into `master`; `automerge.yml` then recreates it at the released commit for the way back.
  Only `release/` and `hotfix/` go to `master`.
- The secret `RELEASE_TOKEN` (a token of the repository with contents, pull requests and workflows in write) does what
  `GITHUB_TOKEN` may not: its pull requests start CI, and its merge into `master` may carry `.github/workflows/`.
  Without it, the release stops at once and says so.
- Starting a release is the person's decision: the PreToolUse hook asks before Claude runs it.

**Why:** when a release needs a person to branch, write the notes, merge into `master`, tag and merge back by hand,
`master` stays far behind `develop`. A release by hand is late, and its
notes and test reports are whatever someone remembers to write.

**Check:** the tests of `tests/ci/release/` (the release workflow, the reports of every suite, and `automerge.yml` run
under bash with a stand-in `gh`: the merge into `master`, the tag, the way back, the token) and of
`tests/ci/release_notes/` (version, changelog, release notes, test report, no release without reports) pass;
`grep -n 'tkt-26' .claude/rules/tickets.md docs/harness/rules/tkt-26.md` finds the index entry and the heading.
