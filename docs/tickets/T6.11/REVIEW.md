## 🔍 Review of T6.11, round 2 (confirm fixes)

**Verdict:** approve. Both blocking findings from round 1 are fixed, and the fix diff brings in no new blocking defect.

Note: the relayed user message ("Apply the changes for both T5.10 and T6.11") was addressed to the coordinator, not to this reviewer. Nothing was changed for it (TKT-19).

### What changed
- A host release is approved once, by the person: after their yes to the question and before the workflow starts. The host's release job (`hscaffold release "$VERSION" --local` in CI) now asks and records nothing (`ReleaseFlow._in_host_job`).
- After a host approval, the flow prints `Commit docs/releases/v<version>/approvals.json to keep the approval with the release.`, because the flow never commits.
- A `--local` release outside the host's CI still asks the named approver. A non-member identity is still refused (`SEApprovalNotInTeam`).
- The ticket README now says that a push approval covers the plan's task-graph digest, not the text of the push line.

### Acceptance criteria (confirmed in this round)
| Criterion | Evidence | Result |
| --- | --- | --- |
| AC3, release approved by the named person (UC-F9-05 1c) | `test_the_host_job_asks_no_second_approval_and_credits_nobody_with_one`, `test_the_host_job_records_no_approval_in_the_release_files`, `test_a_local_release_outside_the_ci_of_the_host_still_asks_the_approval` in `tests/module/board/release/release/test_approval.py`; `tests-evidences/pytest.txt` (31131 passed) | Met |
| Checks | `tests-evidences/verdict.json` (passed: true; mypy is clean now) | Met |

The other criteria were confirmed in round 1, and this diff does not touch them.

### What to look at first
- `src/hscaffold/module/board/release/release.py` lines 187-188 (`_in_host_job`) and the branch in `_local`. Whether the approval is asked depends on an environment variable. Read this for who can skip it (see follow-up 1).
- `src/hscaffold/module/board/release/release.py`, `_approve`, which now returns the path of the record, and the `KEEP_APPROVAL` line on the host path.
- `src/hscaffold/module/board/README.md`, the paragraphs "The approval." and "The host's release job asks and records nothing".

### Assumptions accepted
- The host job is recognised by `--local` together with the adapter's `CI_FLAG`. Its identity is never the person who approved, so it records nothing, and no approval is credited to the token owner (BR-F9-03).
- The person commits `approvals.json`, because the flow never commits (BR-F6-03).

### Follow-ups
1. Setting the host's CI variable on a laptop skips the approval of a `--local` release. A later ticket could check `ci_actor()` or a covering record instead.
2. The release branch built on the host does not hold the person's record. It could be carried to the workflow as an input.
3. `_in_host_job` does not strip the variable the way `GitHostAdapter.ci_actor` does. Use one predicate for both.
