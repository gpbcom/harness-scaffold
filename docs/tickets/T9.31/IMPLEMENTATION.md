# 🎫 T9.31: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The nine acceptance criteria of [TICKET.md](TICKET.md): the comment fields, a reply that never resolves a thread, a lease that never rewrites history, long-lived branches still refused, plain Git off without a network call, and no token in any answer, log or error.
- A new optional operation with a default keeps the interface version ([I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations)).
- Plain Git reports hosting features off ([REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)).
- No silent degradation of an adapter ([reliability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)) and no secret in output or logs ([security](../../specs/05-non-functional/security.md#measure)).
- At most five Python files in a folder, one class per file, and no `unittest.mock` ([`AGENT.md`](../../../AGENT.md)).
- An adapter imports the engine's interfaces and never another adapter ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the new operations join the interface | Optional, degrading by default | Abstract methods | An adapter can miss them without failing to load |
| [📜 D2](#d2) | What a reply takes | The `ReviewComment` | A comment id | The caller holds the comment |
| [📜 D3](#d3) | Shape of a comment | `edited` plus `changed_at`, line needs path | No change time | Two fields about one fact |
| [📜 D4](#d4) | New pull request fields | Optional with defaults | Required fields | "Unknown" must be handled |
| [📜 D5](#d5) | How a lease is enforced | Ancestor check, then `--force-with-lease` | Force-with-lease alone | Two Git calls |
| [📜 D6](#d6) | Layout of the leased push in the base | Two private helpers | Inline, or a wider `_check_git` | Two more methods |
| [📜 D7](#d7) | What a lease refusal says | Fixed cause, no Git output | Quote Git's last line | Harder to diagnose |
| [📜 D8](#d8) | Where `since` is applied | One base filter, naive dates as UTC | Trust each host | A full list is read |
| [📜 D9](#d9) | Lease on Bitbucket | Degrade | Push through Git | No leased push there |
| [📜 D10](#d10) | Refusals in plain Git | `_refuse_because` | `_refuse`, or inline blocks | One more method |
| [📜 D11](#d11) | Leased push in plain Git | Its own `_push_leased` | Reuse `is_ancestor` | Messages written twice |
| [📜 D12](#d12) | GitHub review reads | Read once for both fields | Call `approvals()` and read again | Bypasses the public method |
| [📜 D13](#d13) | GitHub review state rule | Latest decisive review per reviewer | Literal in code or a catalogue | Differs from `approvals()` |
| [📜 D14](#d14) | Thread id in a reply path | URL-quoted | Put it in as it is | None for real ids |
| [📜 D15](#d15) | Which GitHub comments | Inline and conversation | Also review summaries | Summaries are not read |
| [📜 D16](#d16) | GitLab `mergeable` | A helper with two `ClassVar`s | Inline conditions | One more method |
| [📜 D17](#d17) | GitLab review state | From approval notes | From the merge status | Never "changes requested" |
| [📜 D18](#d18) | Building a GitLab comment | `model_validate` on a dictionary | Constructor with narrowed fields | Less static typing |
| [📜 D19](#d19) | A forbidden Bitbucket reply | Translate only a 403 | Change the client | Depends on message wording |
| [📜 D20](#d20) | Bitbucket threads | Parent map of every page | One call per parent | Chain stops at a missing parent |
| [📜 D21](#d21) | Where recordings live | New comment recordings | Extend the contract recording | More files and fixtures |
| [📜 D22](#d22) | GitHub replay in tests | Override the fixture in the class | Fixture in the shared file | Easy to miss |
| [📜 D23](#d23) | GitHub `since` recording | Same answer for every query | Record a filtered answer | GitHub's filter not imitated |
| [📜 D24](#d24) | GitLab paging recording | Two pages | One page | A longer recording |
| [📜 D25](#d25) | Bitbucket paging recording | Page 2 listed first | Change the fake server | One read per server |
| [📜 D26](#d26) | Bitbucket review states | Pull requests 4 to 7 | One file per state | A longer recording |
| [📜 D27](#d27) | Testing leases | Real Git and a second clone | Spies, hooks or `update-ref` | Slower, arguments not pinned |
| [📜 D28](#d28) | Proving plain Git stays offline | Refuse every socket connect | Reuse the `offline` fixture | A second small fixture |
| [📜 D29](#d29) | Proving no Git call | Missing folder and executable | Compare refs of a clone | No real repository |
| [📜 D30](#d30) | A limited fake host | Delegate to base methods | A second class | Three short methods |
| [📜 D31](#d31) | Checking both push forms | (operation, label, call) triples | One lambda | A longer structure |
| [📜 D32](#d32) | Proving the suite can fail | Failure tests | Passing runs only | Three more cases |
| [📜 D33](#d33) | New test folders | Sub-folders | Add to full folders | Deeper tree |
| [📜 D34](#d34) | Comment test inputs | One `REQUIRED` dictionary | A factory | Field names not type-checked |
| [📜 D35](#d35) | Bad-value rows | Always set a valid path | Only in line rows | Implicit default |
| [📜 D36](#d36) | `changed_at` in the typed test | A `datetime` | String or `type: ignore` | String read tested elsewhere |
| [📜 D37](#d37) | `review_state` input | Test member and value | Value only | One more test |
| [📜 D38](#d38) | Test values of pull fields | `False`, `True` and padding | `True` in both | None noted |
| [📜 D39](#d39) | Publication stand-in | Forward the lease to the base | Remove the override | Keeps an override |
| [📜 D40](#d40) | `id` and `thread` validators | Two validators | One shared | Repeated lines |
| [📜 D41](#d41) | Exception messages | Cause and action arguments | One joined message | A `noqa` not needed for length |
| [📜 D42](#d42) | Private lease hook in the docs | Prose, not the Signatures block | Change the layout test | Not compared with code |
| [📜 D43](#d43) | Endpoint cells in tables | Write the public routes | Leave empty | Written before the code |
| [📜 D44](#d44) | Describing the lease | `git push --force-with-lease` | An API call per host | None noted |
| [📜 D45](#d45) | Describing recordings | Read the files | Infer from test names | More reading |
| [📜 D46](#d46) | GitLab push sentence | Match the code | Table row | A longer sentence |

## <a id="d1"></a>📜 D1: How the new operations join the interface

**Chosen:** `review_comments`, `reply_to_comment` and the hook `_push_branch_with_lease` are concrete and degrade by default, `_push_branch` is unchanged and the version stays 1 · **Where:** [`src/hscaffold/extension/adapter/git/host.py:344`](../../../src/hscaffold/extension/adapter/git/host.py#L344) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional with a degradation | I-T03-01 keeps the version for it, and earlier adapters and test doubles keep working | An adapter that forgets an override only degrades |
| Abstract methods | Every adapter has to answer | Breaks adapters written before, so the version would have to change |
| A new argument on `_push_branch` | One hook | Every existing override would need the argument |

**Trade-off:** a missing override is visible as a degradation, not as a load error.

**Revisit when:** version 2 of the interface is made, at [T9.25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).

## <a id="d2"></a>📜 D2: What a reply takes

**Chosen:** the `ReviewComment` answered · **Where:** [`src/hscaffold/extension/adapter/git/host.py:632`](../../../src/hscaffold/extension/adapter/git/host.py#L632) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The comment | The adapter knows the thread and whether it is inline without another call | The caller must have read the comment |
| A bare comment id | Closer to the words of I-T03-01 ("a pull request, a comment, a text") | The adapter would have to read the comment again for its thread |

**Trade-off:** a slightly wider input for no extra request.

**Revisit when:** a caller holds only ids.

## <a id="d3"></a>📜 D3: The shape of a comment

**Chosen:** `id`, `author`, `body`, `path`, `line`, `thread`, `posted_at`, `edited` and `changed_at`, frozen, a line refused without a path · **Where:** [`src/hscaffold/model/extension/adapter/git/review/comment/comment.py:45-55`](../../../src/hscaffold/model/extension/adapter/git/review/comment/comment.py#L45-L55) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ With `changed_at` | `since` can select comments "posted or changed", as UC-F6-08 says | Two fields speak of editing |
| `edited` only | The fields I-T03-01 names | A comment edited after `since` could not be selected |

**Trade-off:** one field no specification page names.

**Revisit when:** I-T03-01 fixes the field names (they are proposals today).

## <a id="d4"></a>📜 D4: The new pull request fields

**Chosen:** `head_commit`, `review_state` and `mergeable`, each with a default · **Where:** [`src/hscaffold/model/extension/adapter/git/pull/request/request.py:61-63`](../../../src/hscaffold/model/extension/adapter/git/pull/request/request.py#L61-L63) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Defaults (`None`, `none`, `None`) | Existing callers keep working, and a host that says nothing is representable | A reader must treat `None` as unknown |
| Required fields | Every host must say | Plain construction in existing code would break, and Bitbucket has no merge field |

**Trade-off:** `mergeable` is always `None` on Bitbucket.

**Revisit when:** a host gives Bitbucket's merge state, or a title field is listed by I-T03-01.

## <a id="d5"></a>📜 D5: How a lease is enforced

**Chosen:** `git merge-base --is-ancestor`, then `git push --force-with-lease` on one reference, with no `--force`, both refusals raising `SEGitHostRefusedError` · **Where:** [`src/hscaffold/extension/adapter/git/host.py:267`](../../../src/hscaffold/extension/adapter/git/host.py#L267) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Ancestor check and lease | A rewritten local branch is refused even when the remote has not moved | Two Git calls, and a follow-up notes that other failures are reported as these two |
| `--force-with-lease` alone | One call | It allows a rewrite of the remote history when the lease matches, against criterion 4 |
| A new error class | Callers could branch on it | I-T03-01 lists no new error class |

**Trade-off:** the cause text ("moved", "rewrite") is how the two refusals are told apart.

**Revisit when:** the follow-up on telling a lease mismatch from other Git failures is done.

## <a id="d6"></a>📜 D6: Layout of the leased push in the base adapter

**Chosen:** `_check_lease` and `_push_leased`, with `_push_with_git` keeping the plain push and the read of the commit · **Where:** [`src/hscaffold/extension/adapter/git/host.py:290`](../../../src/hscaffold/extension/adapter/git/host.py#L290) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Two helpers | Each refusal has its own `ERROR` log beside its `raise`, and `_check_git` is unchanged | Two more methods |
| Both steps inline in `_push_with_git` | Fewer methods | A longer method with two raises |
| Extend `_check_git` with a cause and action | One check method | Changes a method every push uses |

**Trade-off:** more methods for clearer logging.

**Revisit when:** the lease gains more checks.

## <a id="d7"></a>📜 D7: What a lease refusal says

**Chosen:** the pinned cause only, without Git's error line · **Where:** [`src/hscaffold/extension/adapter/git/host.py:309`](../../../src/hscaffold/extension/adapter/git/host.py#L309) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixed cause | No host output can leak into the error | A failure for another reason is harder to diagnose |
| Quote Git's last line, as `_check_git` does | More to diagnose with | Host text reaches the error |

**Trade-off:** safety over detail. The review's follow-ups record that the [`src/hscaffold/extension/adapter/git/README.md`](../../../src/hscaffold/extension/adapter/git/README.md) row still says otherwise.

**Revisit when:** a person cannot tell why a leased push failed.

## <a id="d8"></a>📜 D8: Where `since` is applied

**Chosen:** one base helper filters and sorts for every adapter, reading a naive date as UTC, and GitHub also sends `since` · **Where:** [`src/hscaffold/extension/adapter/git/host.py:360-391`](../../../src/hscaffold/extension/adapter/git/host.py#L360-L391) · **Source:** plan, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared filter through `_in_utc` | Same meaning on every host, mixed naive and aware dates cannot raise while sorting, comments returned unchanged | Every comment is still read from GitLab and Bitbucket |
| Trust each host's own filter | Fewer results to read | Only GitHub is asked for one here, and the meaning would differ |
| Normalise in the filter only, or in the model | One less helper | Sorting could raise, or the model would change what the host said |

**Trade-off:** reading the whole list for a consistent answer.

**Revisit when:** a pull request has so many comments that reading them all is costly. No measurement was made.

## <a id="d9"></a>📜 D9: A lease on Bitbucket

**Chosen:** degrade, as the plain push does · **Where:** [`src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py:151`](../../../src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py#L151) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Degradation | Consistent with the adapter, which pushes nothing through Git, and no silent gap | No leased push on Bitbucket |
| Push through Git | The operation would work | The adapter has no repository folder or push path |

**Trade-off:** a person pushes on Bitbucket.

**Revisit when:** the Bitbucket adapter gains a Git push.

## <a id="d10"></a>📜 D10: Refusals in plain Git

**Chosen:** `_refuse_because` logs and raises, and `_refuse` delegates to it · **Where:** [`src/hscaffold/extension/adapter/git/plain/repository/repository.py:150`](../../../src/hscaffold/extension/adapter/git/plain/repository/repository.py#L150) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper with cause and action | One place logs and raises, with the base adapter's texts | One more method |
| Call `_refuse` | No new method | Quotes Git's output and gives neither the "rewrite" nor the "moved" cause |
| Two inline blocks | Explicit | The log and raise are written twice |

**Trade-off:** one method.

**Revisit when:** another refusal needs a different log.

## <a id="d11"></a>📜 D11: The leased push of plain Git

**Chosen:** its own `_push_leased` · **Where:** [`src/hscaffold/extension/adapter/git/plain/repository/repository.py:166`](../../../src/hscaffold/extension/adapter/git/plain/repository/repository.py#L166) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ A separate step | Runs Git through the adapter's own `_run` | The two messages mirror [`src/hscaffold/extension/adapter/git/host.py`](../../../src/hscaffold/extension/adapter/git/host.py), so a change there must be repeated |
| Inline in `push` | No new method | A longer `push` |
| Reuse `is_ancestor` | No new ancestry code | It reports its errors as `is_merged` and raises `SEGitHostNotFoundError` |

**Trade-off:** duplicated text for correct error types.

**Revisit when:** the two Git runners are merged.

## <a id="d12"></a>📜 D12: GitHub review reads

**Chosen:** `get_pull_request` reads the reviews once through `_reviews` and derives approvals and review state · **Where:** [`src/hscaffold/extension/adapter/git/github/github.py:317`](../../../src/hscaffold/extension/adapter/git/github/github.py#L317) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One read | One call fewer, and both values come from the same snapshot | `get_pull_request` no longer goes through `approvals()` |
| Call `approvals()`, then read again | Uses the public method | Two reads that can disagree |

**Trade-off:** the public method is bypassed. A failed read still logs under the operation `approvals`.

**Revisit when:** `approvals()` gains behaviour that `get_pull_request` must share.

## <a id="d13"></a>📜 D13: The GitHub review state

**Chosen:** the latest approval, change request or dismissal of each reviewer, in API order, with the states in the `ClassVar` `VERDICT_STATES` · **Where:** [`src/hscaffold/extension/adapter/git/github/reader/reader.py:444`](../../../src/hscaffold/extension/adapter/git/github/reader/reader.py#L444) · **Source:** plan, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ A `ClassVar` tuple | Consistent with `SUCCESS_CONCLUSIONS` | The values stay in code |
| An inline literal | Nearer its use | Unlike its neighbours |
| A YAML catalogue | Data outside code | A host's fixed states, not data a user changes |

**Trade-off:** `approvals()` orders by `submitted_at`, so the two can disagree; this is a recorded follow-up.

**Revisit when:** that follow-up is done.

## <a id="d14"></a>📜 D14: The thread id in a reply path

**Chosen:** URL-quoted with `safe=''` · **Where:** [`src/hscaffold/extension/adapter/git/github/github.py:781`](../../../src/hscaffold/extension/adapter/git/github/github.py#L781) and [`src/hscaffold/extension/adapter/git/gitlab/gitlab.py:712`](../../../src/hscaffold/extension/adapter/git/gitlab/gitlab.py#L712) · **Source:** K11, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Quote | A comment built by a caller cannot change the request path | One call more |
| Put it in as it is | Identical for GitHub's numbers and GitLab's hexadecimal ids | A malformed value could reach another path |

**Trade-off:** none for real ids.

**Revisit when:** not expected.

## <a id="d15"></a>📜 D15: Which GitHub comments are returned

**Chosen:** inline review comments and conversation comments, not the summary bodies of reviews · **Where:** [`src/hscaffold/extension/adapter/git/github/github.py:757-759`](../../../src/hscaffold/extension/adapter/git/github/github.py#L757-L759) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Two comment lists | Both are comments that can be answered | A review's summary text is not read |
| Add review summaries | Nothing a reviewer wrote is missed | They have no comment thread to answer |

**Trade-off:** a request written only in a review summary is not seen. Open point: no page says whether it should be.

**Revisit when:** the watch of [T9.32](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29) needs summaries.

## <a id="d16"></a>📜 D16: GitLab `mergeable`

**Chosen:** `_mergeable` with `MERGEABLE_STATUS` and `PENDING_STATUSES` · **Where:** [`src/hscaffold/extension/adapter/git/gitlab/reader/reader.py:198`](../../../src/hscaffold/extension/adapter/git/gitlab/reader/reader.py#L198) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ A named helper | The status lists are named and `to_pull_request` stays flat | One more method |
| Inline conditions | Fewer methods | A longer method with bare strings |

**Trade-off:** any other status reads as `False`.

**Revisit when:** GitLab adds a pending status, which would read as `False` until listed.

## <a id="d17"></a>📜 D17: The GitLab review state

**Chosen:** `approved` while an approval stands in the system notes, else `none` · **Where:** [`src/hscaffold/extension/adapter/git/gitlab/reader/reader.py:345`](../../../src/hscaffold/extension/adapter/git/gitlab/reader/reader.py#L345) · **Source:** plan, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ From the approvals | No extra endpoint, and the pages match the code | Never `changes-requested` |
| From `detailed_merge_status` | No notes to replay | It describes mergeability, not a review |
| Call another endpoint for a change request | Would report it | No page asks for GitLab's change requests |

**Trade-off:** the planner and the writer of the pages treat GitLab as having no change request state.

**Revisit when:** a specification asks for GitLab's requested changes.

## <a id="d18"></a>📜 D18: Building a GitLab comment

**Chosen:** `ReviewComment.model_validate` on a field dictionary, as `to_pull_request` does · **Where:** [`src/hscaffold/extension/adapter/git/gitlab/reader/reader.py:389`](../../../src/hscaffold/extension/adapter/git/gitlab/reader/reader.py#L389) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | The model parses dates and refuses bad shapes | Less static typing of fields |
| Constructor with narrowed fields | Type-checked | Each field parsed by hand |

**Trade-off:** keys are still indexed directly before validation, which is a recorded follow-up.

**Revisit when:** that follow-up is done.

## <a id="d19"></a>📜 D19: A forbidden Bitbucket reply

**Chosen:** raise `SEGitHostRefusedError` only when the client's cause says "status 403", else re-raise; the recording answers 403 · **Where:** [`src/hscaffold/extension/adapter/git/bitbucket/reader/reader.py:731-737`](../../../src/hscaffold/extension/adapter/git/bitbucket/reader/reader.py#L731-L737) and [`tests/contract/git/host/bitbucket/recording/comment.yaml:144`](../../../tests/contract/git/host/bitbucket/recording/comment.yaml#L144) · **Source:** K06, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Translate a 403 | Meets the brief without touching the client | Depends on the wording of the client's message, and the host's own message is lost |
| Remove 403 from the client's denied statuses | A clean refusal | The client was outside the task, and `read_branch_protection` relies on 403 being unauthorised |
| Refuse every unauthorised answer | Simple | A missing token would lose its "set the credential" action |
| Record a 400, or expect unauthorised | No translation | A 400 would have dropped the 403 the brief asked for |

**Trade-off:** a text match, recorded as a follow-up.

**Revisit when:** the error carries the HTTP status.

## <a id="d20"></a>📜 D20: Bitbucket threads

**Chosen:** a parent map built from every page, deleted comments included, with a cycle guard · **Where:** [`src/hscaffold/extension/adapter/git/bitbucket/reader/reader.py:245`](../../../src/hscaffold/extension/adapter/git/bitbucket/reader/reader.py#L245) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Map of every comment | No extra calls, and a deleted parent does not split a thread | A parent no longer listed ends the chain at its id |
| Map of kept comments only | Smaller | Splits a thread under a deleted parent |
| Fetch each missing parent | Complete chains | One call per parent |

**Trade-off:** an unlisted parent becomes the thread id.

**Revisit when:** the host stops listing deleted comments.

## <a id="d21"></a>📜 D21: Where the recordings live

**Chosen:** new [`tests/contract/git/host/github/recording/comment.json`](../../../tests/contract/git/host/github/recording/comment.json) and [`tests/contract/git/host/gitlab/cassette/comment.yaml`](../../../tests/contract/git/host/gitlab/cassette/comment.yaml), with two new fixtures for GitLab · **Where:** [`tests/contract/git/host/gitlab/conftest.py:36`](../../../tests/contract/git/host/gitlab/conftest.py#L36) · **Source:** K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate recordings | The contract and secrecy recordings stay small and the request handler is unchanged | A second recording and two fixtures to keep |
| Add to the contract recording | One file | Comment exchanges would mix into the contract and secrecy tests |
| Build the server inside the test file | Self-contained | Unlike the other fixtures |

**Trade-off:** more files. The recordings were written by hand, a recorded follow-up.

**Revisit when:** captured exchanges replace them.

## <a id="d22"></a>📜 D22: The GitHub replay in the comment tests

**Chosen:** `TestGitHubComment` overrides the `replay` fixture · **Where:** [`tests/contract/git/host/github/test_comment.py:25`](../../../tests/contract/git/host/github/test_comment.py#L25) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Override in the class | The shared fixtures and replay server are unchanged | Local and easy to miss |
| A new fixture in the shared fixture file | Visible | Changes a shared file |
| Change the replay server | General | Changes a shared server |

**Trade-off:** locality over visibility.

**Revisit when:** a second class needs the same recording.

## <a id="d23"></a>📜 D23: The GitHub `since` recording

**Chosen:** the recorded GETs answer every comment whatever `since` is, and the test asserts the query sent and the filtered result · **Where:** [`tests/contract/git/host/github/test_comment.py:106`](../../../tests/contract/git/host/github/test_comment.py#L106) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ One answer | Proves the adapter's own filtering | Does not imitate GitHub's filtering |
| A filtered answer matched on the query | Closer to GitHub | The adapter's filter would not be exercised |

**Trade-off:** the server side is not imitated.

**Revisit when:** captured recordings are taken.

## <a id="d24"></a>📜 D24: GitLab paging

**Chosen:** discussions over two pages linked by `X-Next-Page` · **Where:** [`tests/contract/git/host/gitlab/cassette/comment.yaml:10`](../../../tests/contract/git/host/gitlab/cassette/comment.yaml#L10) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Two pages | Proves `get_all` is used and the sort spans pages | A longer recording |
| One page | Short | Paging untested |

**Trade-off:** length for coverage.

**Revisit when:** not expected.

## <a id="d25"></a>📜 D25: Bitbucket paging

**Chosen:** the page 2 entry comes before page 1, the fake server unchanged, one read per server · **Where:** [`tests/contract/git/host/bitbucket/recording/comment.yaml:6`](../../../tests/contract/git/host/bitbucket/recording/comment.yaml#L6) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Order the entries | No change to the shared fake | A second read on one server would get page 1 for page 2 and loop, so an implementation must read the pages once per call |
| Prefer the most specific query match in the server | Order would not matter | Changes a shared fake |

**Trade-off:** a fragile ordering rule, stated in the recording's header.

**Revisit when:** a test needs two reads on one server.

## <a id="d26"></a>📜 D26: Recording the Bitbucket review states

**Chosen:** separate recorded pull requests 4 to 7, including `approved` by the state alone and by the flag alone · **Where:** [`tests/contract/git/host/bitbucket/pull/test_pull.py:151`](../../../tests/contract/git/host/bitbucket/pull/test_pull.py#L151) and [`tests/contract/git/host/bitbucket/recording/pull-request.yaml:212`](../../../tests/contract/git/host/bitbucket/recording/pull-request.yaml#L212) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ More pull requests in one file | Tests of pull request 1 stay as they are | The file grows |
| One file per state | Separate | More files |
| Change the participants of pull request 1 | Short | Changes existing tests |

**Trade-off:** size for stability.

**Revisit when:** the recording becomes hard to read.

## <a id="d27"></a>📜 D27: Testing the lease push

**Chosen:** real Git on a bare origin and clones, with a second clone moving the remote, each test file with its own fixture · **Where:** [`tests/extension/adapter/git/lease/test_github.py:19`](../../../tests/extension/adapter/git/lease/test_github.py#L19), [`tests/extension/adapter/git/lease/test_gitlab.py:46`](../../../tests/extension/adapter/git/lease/test_gitlab.py#L46) and [`tests/contract/git/host/plain/lease/test_lease.py:49`](../../../tests/contract/git/host/plain/lease/test_lease.py#L49) · **Source:** K04, K05, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ A real concurrent push | No mocks, no shell, so it runs on Windows too, and paths with spaces and accents are tried (GitLab) | Slower by a few Git calls, and set-up lines repeated between files |
| Move the ref with `git update-ref` or a pre-receive hook | Shorter or closer to a server rule | Less realistic, and a hook needs a shell |
| Spy on the Git arguments | Pins that no `--force` is passed | A mock, and behaviour untested |
| Share the fixture of the existing push tests | No repetition | Changes a file outside the task |

**Trade-off:** the exact Git arguments are not pinned by a test.

**Revisit when:** a fourth file needs the same pair of repositories.

## <a id="d28"></a>📜 D28: Proving plain Git stays offline

**Chosen:** the comment tests refuse every socket connect, loopback included · **Where:** [`tests/contract/git/host/plain/comment/test_comment.py:22`](../../../tests/contract/git/host/plain/comment/test_comment.py#L22) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Own fixture | Stricter proof that no connection opens | A second small patching fixture |
| Reuse the `offline` fixture | One fixture | It lets loopback through |

**Trade-off:** some repetition for a stricter check.

**Revisit when:** the shared fixture can refuse loopback.

## <a id="d29"></a>📜 D29: Proving plain Git makes no Git call for comments

**Chosen:** an adapter with a missing root and an executable that does not exist · **Where:** [`tests/contract/git/host/plain/comment/test_comment.py:31`](../../../tests/contract/git/host/plain/comment/test_comment.py#L31) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Impossible Git | Any call raises | No real repository |
| Compare the refs of a clone | A real repository | A read-only call would pass unnoticed |

**Trade-off:** no real repository in these tests.

**Revisit when:** not expected.

## <a id="d30"></a>📜 D30: A fake host that lacks the new features

**Chosen:** `LimitedGitHost` calls the base methods from its own · **Where:** [`tests/contract/git/host/fake/limited_git_host.py:45`](../../../tests/contract/git/host/fake/limited_git_host.py#L45) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Delegating methods | No second class in a test file, no copied fake, calls resolved at run time | Three short methods |
| A subclass built in the default test | Local | A second class in one file |
| Class attributes aliasing base methods | Shorter | Bound when the class is built |
| A new adapter with every abstract method | Clean | A large duplicate fake |

**Trade-off:** three delegations.

**Revisit when:** more defaults must be restored.

## <a id="d31"></a>📜 D31: Checking both push forms on a long-lived branch

**Chosen:** `_long_lived` lists (operation, label, call) triples · **Where:** [`tests/contract/git/host/contract.py:168-175`](../../../tests/contract/git/host/contract.py#L168-L175) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Triples | A failure names "push_branch with a lease" | A slightly longer structure |
| Both calls in one lambda | Short | The failure would not say which form let the branch through |
| A separate method for the lease | Clear | Duplicates the check |

**Trade-off:** length for a clear failure.

**Revisit when:** not expected.

## <a id="d32"></a>📜 D32: Proving the contract suite can fail

**Chosen:** failure tests for an unguarded lease push and a comment operation that does not degrade · **Where:** [`tests/contract/git/host/test_failures.py:52`](../../../tests/contract/git/host/test_failures.py#L52) and [`tests/contract/git/host/test_failures.py:70`](../../../tests/contract/git/host/test_failures.py#L70) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Failure tests | Prove the new checks bite | Three more cases |
| Passing runs only | Less code | A check that never fails would go unnoticed |

**Trade-off:** three cases.

**Revisit when:** not expected.

## <a id="d33"></a>📜 D33: Where the new tests go

**Chosen:** new sub-folders, such as [`tests/extension/adapter/git/lease/test_default.py`](../../../tests/extension/adapter/git/lease/test_default.py) and [`tests/contract/git/host/bitbucket/comment/test_comment.py`](../../../tests/contract/git/host/bitbucket/comment/test_comment.py) · **Where:** [`tests/contract/git/host/plain/lease/test_lease.py`](../../../tests/contract/git/host/plain/lease/test_lease.py) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folders | Keeps the limit of five Python files a folder | A deeper tree |
| Add to the existing folders | Fewer folders | Breaks the `files-per-folder` rule of [`AGENT.md`](../../../AGENT.md) |

**Trade-off:** depth.

**Revisit when:** not expected.

## <a id="d34"></a>📜 D34: The comment test inputs

**Chosen:** one class-level `REQUIRED` dictionary, merged per case and passed to `model_validate` · **Where:** [`tests/model/extension/adapter/git/review/comment/test_comment.py:28`](../../../tests/model/extension/adapter/git/review/comment/test_comment.py#L28) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ A dictionary | Short cases that can hold invalid values | mypy cannot check the field names |
| A factory method or a helpers file | Typed | More code |
| Repeat every argument | Explicit | Long |

**Trade-off:** less typing for short cases.

**Revisit when:** another test class needs the values.

## <a id="d35"></a>📜 D35: The bad-value rows

**Chosen:** always set a valid `path` beside the tested field · **Where:** [`tests/model/extension/adapter/git/review/comment/test_comment.py:114`](../../../tests/model/extension/adapter/git/review/comment/test_comment.py#L114) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Every row | A bad line can only fail on the line validator, never on the line-without-path rule; path rows override it | A default the reader must notice |
| Only the line rows | Explicit | More branching in the rows |

**Trade-off:** an implicit default.

**Revisit when:** not expected.

## <a id="d36"></a>📜 D36: `changed_at` in the typed test

**Chosen:** a `datetime` in the constructor call · **Where:** [`tests/model/extension/adapter/git/review/comment/test_comment.py:56`](../../../tests/model/extension/adapter/git/review/comment/test_comment.py#L56) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ A `datetime` | The call stays type-checked, matching `posted_at` | The string form is not tried here |
| Keep the ISO string through `model_validate` | Tries the string | Loses the typed call |
| A `type: ignore` | Keeps both | Silences the check |

**Trade-off:** the string form is covered by the round trip test instead.

**Revisit when:** not expected.

## <a id="d37"></a>📜 D37: Testing the `review_state` input

**Chosen:** a parametrised test for a member and its string value · **Where:** [`tests/model/extension/adapter/git/pull/request/test_request.py:90`](../../../tests/model/extension/adapter/git/pull/request/test_request.py#L90) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Both forms | Checks the member input the validator promises | One more test |
| The string only, in the other tests | Less code | The member input untested |

**Trade-off:** one test.

**Revisit when:** not expected.

## <a id="d38"></a>📜 D38: Test values of the pull request fields

**Chosen:** `mergeable=False` with a padded head commit in the full construction, `True` in the round trip · **Where:** [`tests/model/extension/adapter/git/pull/request/test_request.py:68`](../../../tests/model/extension/adapter/git/pull/request/test_request.py#L68) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Both values | Shows `False` is kept, not confused with `None`, and the commit is stripped | None noted |
| `True` in both | Uniform | `False` untested |

**Trade-off:** none noted.

**Revisit when:** not expected.

## <a id="d39"></a>📜 D39: The publication stand-in host

**Chosen:** `StandInHost.push_branch` takes the lease and forwards it to the base · **Where:** [`tests/module/board/publication/publication/stand_in_host.py:91`](../../../tests/module/board/publication/publication/stand_in_host.py#L91) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Forward | Matches the base signature and records `push_branch` before the guard runs | Keeps an override |
| Record in `_push_branch` | No override | Calls refused by the guard would be missed |

**Trade-off:** one override.

**Revisit when:** not expected.

## <a id="d40"></a>📜 D40: The validators of `id` and `thread`

**Chosen:** one each, same body, own exception · **Where:** [`src/hscaffold/model/extension/adapter/git/review/comment/comment.py:58`](../../../src/hscaffold/model/extension/adapter/git/review/comment/comment.py#L58) and [`src/hscaffold/model/extension/adapter/git/review/comment/comment.py:166`](../../../src/hscaffold/model/extension/adapter/git/review/comment/comment.py#L166) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Two | `validate_<field>` names, as [`AGENT.md`](../../../AGENT.md) asks, and a direct map to each exception | A few repeated lines |
| One shared, choosing the exception by field name | No repetition | Indirection |

**Trade-off:** repetition for clarity.

**Revisit when:** a third id field appears.

## <a id="d41"></a>📜 D41: Exception messages of the comment model

**Chosen:** cause and action as two arguments, the first ending `# noqa: E501` · **Where:** [`src/hscaffold/model/extension/adapter/git/review/comment/comment.py:74-77`](../../../src/hscaffold/model/extension/adapter/git/review/comment/comment.py#L74-L77) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Two arguments | Matches the constructor of `SEException` used by sibling models | The `noqa` is not needed for length, but the brief asks for it |
| Two f-strings joined | One message | Differs from the siblings |

**Trade-off:** a redundant comment.

**Revisit when:** not expected.

## <a id="d42"></a>📜 D42: The private lease hook in the technical page

**Chosen:** describe it in prose under Leases, not in the Signatures block · **Where:** [`docs/technical/interfaces/git-host.md:83`](../../../docs/technical/interfaces/git-host.md#L83) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose | The block passes the layout test that compares it with the code | The hook is not in the compared block |
| Add it to the block and make the test collect private methods | Complete block | Changing the test was ruled out |

**Trade-off:** prose may drift.

**Revisit when:** the layout test covers private hooks.

## <a id="d43"></a>📜 D43: Endpoint cells in the README tables

**Chosen:** write the hosts' public REST routes · **Where:** [`src/hscaffold/extension/adapter/git/README.md:119-120`](../../../src/hscaffold/extension/adapter/git/README.md#L119-L120) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Routes | Useful tables that match the brief | Written before the adapter code, so the review had to check them |
| Document only the base degradation | Certain | Out of date once the adapters landed |
| Leave the cells empty | No guess | Unhelpful |

**Trade-off:** reliance on a later check.

**Revisit when:** routes change.

## <a id="d44"></a>📜 D44: Describing the leased push

**Chosen:** `git push --force-with-lease` after an ancestor check, degraded on Bitbucket · **Where:** [`src/hscaffold/extension/adapter/git/README.md:125-128`](../../../src/hscaffold/extension/adapter/git/README.md#L125-L128) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Git | Matches the code of the adapters | None noted |
| An API call on each host | Uniform wording | False: no adapter does that |

**Trade-off:** none.

**Revisit when:** a host pushes through its API.

## <a id="d45"></a>📜 D45: Describing the recordings

**Chosen:** from the recording files themselves · **Where:** [`tests/contract/README.md:645-647`](../../../tests/contract/README.md#L645-L647) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the files | Avoids wrong claims about fixtures | More reading |
| From the test names | Quick | Can claim what is not recorded |

**Trade-off:** time for accuracy.

**Revisit when:** not expected.

## <a id="d46"></a>📜 D46: The GitLab README on the push path

**Chosen:** say that the plain `push_branch` calls Git itself in `Path.cwd()` and only the lease push uses `_push_with_git` · **Where:** [`src/hscaffold/extension/adapter/git/gitlab/README.md:231`](../../../src/hscaffold/extension/adapter/git/gitlab/README.md#L231) · **Source:** K16, after the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose that matches the code | Close to the reviewer's wording and the code paths | A longer sentence |
| Say both pushes go through `_push_with_git` | Simple | False |
| A table row | Scannable | Splits the explanation from the list of differences |

**Trade-off:** length.

**Revisit when:** the two push paths are merged.

## 🧐 Assumptions behind the choices

None.
