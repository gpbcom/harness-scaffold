# 🎫 T4.04: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements the Git host interface on the GitLab API, and the T4.02 contract suite passes against a recorded API (acceptance criteria 1 to 7 of [TICKET.md](TICKET.md)).
- Each degradation is documented and tested (criterion 9), and `hscaffold doctor` reports the token scopes (criterion 8, REQ-T08-05).
- No invented facts (TKT-8): when GitLab gives no answer, the adapter guesses nothing.
- A class holds one entity and logs, and a method that raises logs first (AGENT.md); `models` never log.
- The doctor already had a Git host section, tested by T4.03 for GitHub ([`doctor.py:189`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L189)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How branch protection is written | GET, then PATCH or POST, never DELETE | DELETE then POST | One extra read |
| [📜 D2](#d2) | Which doctor check reports the host token | `Doctor._git_host_checks` only | One check class called once | A large method stays in `Doctor` |
| [📜 D3](#d3) | How the doctor is tested | Through `Doctor.diagnose()` | Unit-test the check class | Tests depend on the line wording |
| [📜 D4](#d4) | How a missing scopes endpoint is reported | INFO "not read" | Guess the scopes | The person gets no scope list |
| [📜 D5](#d5) | How approvals are read | Replayed from system notes | The approvals endpoint | Depends on GitLab's English wording |
| [📜 D6](#d6) | A PATCH on the client | A `patch()` wrapper | A generic `request(method, ...)` | One near-duplicate method |
| [📜 D7](#d7) | Where the docs pages are listed | Same Adapters group of the menu, a line in the index | A new group | Three files outside the first plan |

## <a id="d1"></a>📜 D1: How branch protection is written

**Chosen:** read the protected branch, PATCH `allow_force_push` if it exists, POST on a not-found answer, never DELETE · **Where:** [`src/hscaffold/adapter/git/gitlab/gitlab.py:278-300`](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L278-L300) · **Source:** the reviewer's fix (K08 and following), recorded by the workers

| Option | For | Against |
| --- | --- | --- |
| ✅ GET, then PATCH or POST | Keeps access levels and code owner approval of an existing protection; a failed write leaves it in place | One extra GET |
| DELETE then POST (the first code) | One mutation path | A failed POST leaves the branch unprotected, and the other settings are lost |
| POST and fall back to PATCH on a conflict | No read | Relies on a conflict status; the first code path was not chosen for it |

**Trade-off:** one more request per call buys protection that is never removed, a safe price for a security setting.

**Revisit when:** GitLab offers one idempotent upsert for protected branches.

## <a id="d2"></a>📜 D2: Which doctor check reports the host token

**Chosen:** delete `HostAccessCheck` and its call, and keep `Doctor._git_host_checks` as the only check · **Where:** [`doctor.py:189`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L189), called at [`doctor.py:380`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L380) · **Source:** reviewer's fix, K14 and K08 workers

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep `_git_host_checks` | Already tested for GitHub in `tests/lifecycle/doctor/git`; GitHub's report is untouched; one request and one set of lines per host; no guessed scopes for fine-grained tokens | The scope lines move to the Git host section, and `Doctor` keeps a long method |
| Make `HostAccessCheck` the only check | Check in its own class | Would redo logic already tested for GitHub |
| Keep both and deduplicate the output | Nothing removed | The token was reported twice with statuses that disagreed |
| Move `_git_host_checks` into one class called once | Smaller `Doctor` | Bigger change, touches T4.03's GitHub report |

**Trade-off:** the project-scope section of PLAN.md no longer holds the lines; PLAN.md still describes the old design.

**Revisit when:** `Doctor` is split by section.

## <a id="d3"></a>📜 D3: How the doctor is tested

**Chosen:** drive `Doctor.diagnose()` on a GitLab project against the recorded API · **Where:** [`tests/lifecycle/doctor/host/test_access.py:26`](../../../tests/lifecycle/doctor/host/test_access.py#L26) · **Source:** K08 rewrite

| Option | For | Against |
| --- | --- | --- |
| ✅ Through `diagnose()` | Covers what the person sees: resolver, adapter, section, subject, and would fail if a second check came back | Needs a project built with `install()`; depends on the line wording; the folder no longer mirrors a source file |
| Unit-test the check class or `_git_host_checks` | Smaller set-up | Misses the wiring |
| Delete the tests | None | Criterion 8 would have no evidence |

**Trade-off:** coverage of the real output over isolation.

**Revisit when:** the review follow-ups move the class to a file that mirrors `doctor.py`.

## <a id="d4"></a>📜 D4: How a missing scopes endpoint is reported

**Chosen:** a degradation in the adapter, shown as INFO "not read" by the doctor · **Where:** [`src/hscaffold/adapter/git/gitlab/gitlab.py:376-393`](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L376-L393) · **Source:** accepted assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Report "not read" | The conservative reading of REQ-T08-05 AC3 and AC4; TKT-8 | No scope list in that case |
| Guess the scopes from other calls | A fuller report | An invented fact |

**Trade-off:** less information for no false claim.

**Revisit when:** GitLab exposes the scopes on every token kind.

## <a id="d5"></a>📜 D5: How approvals are read

**Chosen:** replay the merge request's system notes (approved and unapproved) · **Where:** [`src/hscaffold/adapter/git/gitlab/merge/request.py:168`](../../../src/hscaffold/adapter/git/gitlab/merge/request.py#L168), fed by [`gitlab.py:181`](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L181) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ System notes | Gives who approved and when, as the `Approval` model needs | Matches GitLab's English note text, so a wording change would empty the list silently |
| The `/merge_requests/:iid/approvals` endpoint | Structured | No reason against it is recorded |

**Open point:** the reason for choosing notes over the endpoint is not recorded by any worker or the plan. The review asks for it to be settled (see follow-ups in [EXPLAIN.md](EXPLAIN.md)).

**Trade-off:** dependence on note wording.

**Revisit when:** the check against the endpoint is added.

## <a id="d6"></a>📜 D6: A PATCH on the client

**Chosen:** `patch()`, a thin wrapper over `_send` · **Where:** [`src/hscaffold/adapter/git/gitlab/api/client.py:439-452`](../../../src/hscaffold/adapter/git/gitlab/api/client.py#L439-L452) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `patch()` like `put()` | Uniform public surface; `_send` stays private | One more near-duplicate method |
| A generic `request(method, ...)` | One method | Widens the public surface |
| Call `_send` from `gitlab.py` | No new method | Exposes a private method |

**Trade-off:** duplication of shape for a stable surface. A test of `patch()` is still to be written (follow-up).

**Revisit when:** a second client needs the same set of verbs.

## <a id="d7"></a>📜 D7: Where the docs pages are listed

**Chosen:** the GitLab page right after the GitHub page in the one Adapters group of the menu, a line in the technical index, and an updated status line, tree and pages list in the technical README · **Where:** [`mkdocs.yml:56`](../../../mkdocs.yml#L56), [`docs/technical/index.md:8`](../../../docs/technical/index.md#L8), [`docs/technical/README.md:76`](../../../docs/technical/README.md#L76) · **Source:** K15, with the person's approval to add these files to the plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Same group, matching list style | The menu test's expected order holds; minimal change | Three files outside the first plan (TKT-11 approval) |
| A new Adapters group | Room for more hosts | Splits what the GitHub page already groups |
| Only the index | Fewer files | The menu test fails |
| Rewrite the index as a table | Denser | Not needed |

**Trade-off:** a plan change, recorded in the Events table.

**Revisit when:** more adapters make the group long.

## 🧐 Assumptions behind the choices

- The doctor's Git host lines sit in the Git host section under the subject `gitlab`: supports [D2](#d2) and [D3](#d3).
- When GitLab gives no scopes the line is INFO "not read": supports [D4](#d4).
