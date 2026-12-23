## 🔍 Review of T4.05 (round 2, confirm fixes)

**Verdict:** Approved. Both blocking findings of round 1 are resolved, and the fix diff adds no new blocking defect.

### What changed in this round
- **Pagination keeps the token on the site.** `BitbucketApi.pages` refuses a `next` page that is not under `git.site`, raising `SEGitHostRefusedError` before any request goes there. This is the same rule as `GitHubClient.pages`.
- **Doctor names the branch-restriction scope.** `NEEDED_SCOPES` now includes `repository:admin`, so `check_access` reports it as missing instead of passing a token that cannot read or write branch restrictions.
- **The README says what the code does.** It gives one purpose per scope, and `BitbucketPullRequests` reads approvals but never approves.

### Acceptance criteria touched by the fixes
| Criterion | Evidence | Result |
| --- | --- | --- |
| AC7 / REQ-T08-05: needed scopes reported against held | `tests/contract/git/host/bitbucket/access/test_access.py` (missing `repository:admin`; all four missing without the header) | Pass |
| Token never sent off-site (security, I-T03-01) | `test_a_next_page_on_another_host_is_refused_and_never_requested` in `tests/contract/git/host/bitbucket/failure/test_failure.py` (one request received, no token in the error or logs) | Pass |
| Whole suite and checks | `docs/tickets/T4.05/tests-evidences/pytest.txt` (11946 passed), `verdict.json` (passed: true) | Pass |

The other criteria are unchanged since round 1.

### What to look at first
- `src/hscaffold/adapter/git/bitbucket/api/api.py:420`. The check is `url.startswith(self.site + "/")`, and `self.site` has its trailing slash stripped (line 81). A look-alike host and an http downgrade are both refused.
- `src/hscaffold/adapter/git/bitbucket/account/account.py:31`. The four-scope set is what `doctor` will ask users to grant.

### Assumptions accepted
- `repository:admin` is needed for the branch restrictions. It is the least-privilege reading of the operations built, and the owner is still to confirm it.
- A `next` page is followed only under the configured site. Bitbucket's own pagination links are absolute addresses under that site, so no real page is lost.

### Follow-ups
- PLAN.md and the recorded assumption still give the old three-scope set. The explainer should record the final set in PROGRESS.md and IMPLEMENTATION.md.
- The off-site refusal logs a WARNING just before an ERROR. It should be dropped, or turned into a DEBUG line.
- Two rewrapped README paragraphs are uneven and should be rewrapped.
