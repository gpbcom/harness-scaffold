# 🎫 T9.32: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A disallowed author's text reaches no agent, and no watch, log or notification holds comment text or a token ([TICKET.md](TICKET.md), criteria 2 and 14).
- A round changes no tracked file and calls no reserved operation of the host ([TICKET.md](TICKET.md), criterion 9).
- A round that runs again with no change does nothing twice ([TICKET.md](TICKET.md), criterion 5).
- An unreachable host changes no watch ([TICKET.md](TICKET.md), criterion 8).
- The fix round itself belongs to T9.33 ([TICKET.md](TICKET.md), Out of scope).
- Five Python files per folder at most, data in the configuration, and no raw dictionary returned ([`AGENT.md`](../../../AGENT.md)).
- Network calls have a time limit ([Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | What a watch keeps of a comment | The hash of the body and an engine sentence | Keep the text | A comment must be read again from the host to be judged |
| [📜 D2](#d2) | How much of the fix round to build | Record it at the plan approval, behind an interface | Write the fix plan here | A recorded round starts nothing until T9.33 |
| [📜 D3](#d3) | Which agent judges a comment | The existing `reviewer` kind | A new agent kind | A strong-tier agent for a small judgement |
| [📜 D4](#d4) | Who has the last word on `simple` | Deterministic bounds after the classifier, with their data in the configuration | Trust the classifier | Word matching refuses some harmless comments |
| [📜 D5](#d5) | Whether the status paths write | `board watch` and the MCP tool compute in memory | Write the watch on every read | The stored watch can be older than what is shown |
| [📜 D6](#d6) | The comments of a pull request that does not qualify | Keep them pending, with the reason | Report them | The person is not notified of them |
| [📜 D7](#d7) | Order of the reads and writes of a round | Read the host in full, then write one file per pull request | Read and write pull request by pull request | A large round holds everything in memory |
| [📜 D8](#d8) | How the engine knows its own answers | A marker in the body, only from an allowed account | Match the author's account | A quoted answer hides a person's comment |
| [📜 D9](#d9) | Which automerge label the status looks for | Always the default `automerge` | Use `git.automerge-label` | A project with its own label is shown as `no-automerge` |
| [📜 D10](#d10) | Where the files of the diff come from | Local `git diff`, with no fetch | Fetch first, or ask the host | A head that is not local makes comments not simple |
| [📜 D11](#d11) | Where the two commands live | One sub-folder each | Flat files in the board command folder | A deeper path than the ticket named |

## <a id="d1"></a>📜 D1: What a watch keeps of a comment

**Chosen:** the hash of the body and an engine sentence · **Where:** [`src/hscaffold/module/board/watch/record/record.py:133-136`](../../../src/hscaffold/module/board/watch/record/record.py#L133-L136) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ SHA-256 of the body, and a reason from a closed list | Meets acceptance criterion 14 and REQ-T08-03: a watch, a log and a notification hold no comment text. An edit changes the hash, which gives criterion 6. | While a comment waits for a verdict, every comment of the pull request is asked for again. The person reads a fixed sentence, not the classifier's own words. |
| Store the body, or the classifier's free text | A pending comment could be judged without a second read, and the reason would be more precise. | Outside text would sit in a file that the MCP tool returns, against criteria 14 and 15. |

**Trade-off:** precision of the reasons and some host reads are given up to keep outside text out of every stored file.

**Revisit when:** the calls to the host become a limit, or a later page asks for the classifier's own explanation.

## <a id="d2"></a>📜 D2: How much of the fix round to build

**Chosen:** record it at the plan approval, behind an interface · **Where:** [`src/hscaffold/module/board/watch/fix/fix.py:14-45`](../../../src/hscaffold/module/board/watch/fix/fix.py#L14-L45) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ `FixRoundGate` with a `PlanApprovalGate` that only records the round | Criterion 4 is met with no tracked file changed (BR-F6-02). T9.33 replaces the gate without touching the round. | The start rule (BR-F5-08) is not applied here. The `held` line is only reached through the interface. |
| Write the fix plan and apply the start rule here | The round would be complete end to end. | The ticket puts the comment fixer out of scope. |

**Trade-off:** a round that looks waiting to the person has no plan yet.

**Revisit when:** T9.33 implements the gate.

## <a id="d3"></a>📜 D3: Which agent judges a comment

**Chosen:** the existing `reviewer` kind · **Where:** [`src/hscaffold/module/board/watch/classifier/classifier.py:42`](../../../src/hscaffold/module/board/watch/classifier/classifier.py#L42) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `AgentKind.REVIEWER` | Read-only, run in a throwaway worktree, limited to 1800 s (REQ-T06-23). The agent pack and the kind catalogue stay as they are. | It runs on the strong tier, once per comment. Nobody measured the cost. |
| Add a classifier kind | Its tier and time limit could be set for this task alone. | It would change the agent pack, the kind catalogue and many tests, and no page names such a kind. |

**Trade-off:** possible cost per comment for a smaller change.

**Revisit when:** the cost of the rounds is measured and is too high, or a specification page names a classifier kind.

## <a id="d4"></a>📜 D4: Who has the last word on `simple`

**Chosen:** deterministic bounds after the classifier, with their data in the configuration · **Where:** [`src/hscaffold/module/board/watch/judge/judge.py:106-112`](../../../src/hscaffold/module/board/watch/judge/judge.py#L106-L112) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Bounds 1, 3 and 4 applied in code to a `simple` answer | A comment that steers the classifier still cannot pass a protected file or a reserved word (criterion 12, REQ-T08-08). The patterns and words are data in [`src/hscaffold/conf/app.yaml:8060-8119`](../../../src/hscaffold/conf/app.yaml#L8060-L8119), as AGENT.md asks. | Whole-word matching refuses, for instance, a comment that only mentions `token` or `label`. Bound 1 is checked on the file, not the line, since the host gives no hunks. |
| Ask the classifier for every bound | One judgement, and fewer false refusals. | The same untrusted text would decide its own limits. |

**Trade-off:** false refusals, which cost the person one comment to handle by hand.

**Revisit when:** people find that too many simple comments are reported.

## <a id="d5"></a>📜 D5: Whether the status paths write

**Chosen:** `board watch` and the MCP tool compute in memory · **Where:** [`src/hscaffold/module/board/watch/watch.py:418-455`](../../../src/hscaffold/module/board/watch/watch.py#L418-L455) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read only | Meets criteria 1 and 15. `read-at` does not move, so a later `babysit` cannot skip a comment it has not handled. | Each refresh reads the host again and keeps nothing. |
| Write the status on each read | The stored table would be fresher. | `review_comments(since=...)` could then skip unhandled comments. |

**Trade-off:** freshness of the stored files.

**Revisit when:** the read time of the status and that of the comments are stored apart.

## <a id="d6"></a>📜 D6: The comments of a pull request that does not qualify

**Chosen:** keep them pending, with the reason · **Where:** [`src/hscaffold/module/board/watch/judge/judge.py:118-130`](../../../src/hscaffold/module/board/watch/judge/judge.py#L118-L130) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Pending with no verdict | They reach no agent, and a later round can still handle them, for instance once a draft is ready. Meets criterion 7. | E-F6-04 marks the verdict as required, and it is empty here. No notification is sent for them. |
| Report them at once | The person hears of them. | A reported comment is never judged again, even once the pull request qualifies. |

**Trade-off:** a notification is given up to keep the comments open.

**Revisit when:** people miss comments on pull requests that are not theirs.

## <a id="d7"></a>📜 D7: Order of the reads and writes of a round

**Chosen:** read the host in full, then write one file per pull request · **Where:** [`src/hscaffold/module/board/watch/watch.py:376-389`](../../../src/hscaffold/module/board/watch/watch.py#L376-L389) · **Source:** read from the diff and the plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read all first | A host that fails changes no watch (criterion 8). Each file is replaced whole, in [`src/hscaffold/module/board/watch/store/store.py:178-186`](../../../src/hscaffold/module/board/watch/store/store.py#L178-L186). | A failure after the writes start, such as an error in the brief, leaves the round partly done (see the follow-ups in [EXPLAIN.md](EXPLAIN.md)). |
| Write as each pull request is read | Less is held in memory and progress is kept. | An unreachable host halfway through would leave some watches changed and others not. |

**Trade-off:** the progress of a failed read is lost, and the next round does it again.

**Revisit when:** the number of open pull requests makes one round too long.

## <a id="d8"></a>📜 D8: How the engine knows its own answers

**Chosen:** a marker in the body, only from an allowed account · **Where:** [`src/hscaffold/module/board/watch/record/record.py:63-66`](../../../src/hscaffold/module/board/watch/record/record.py#L63-L66) · **Source:** plan, then read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ The marker `<!-- hscaffold-answer -->` | The engine may answer with the person's own account, which the author alone cannot tell apart. A stranger cannot use the marker to hide a comment. | It is matched anywhere in the body, so a comment that quotes an answer is taken as `own`. |
| Require the marker at the start of the body | A quoted answer would no longer hide a comment. | No page fixes the marker's place; T9.33 posts the answers and would have to keep to it. Why this was not chosen is an open point. |

**Trade-off:** a narrow risk of a hidden comment from a trusted account.

**Revisit when:** T9.33 posts the answers and fixes their shape.

## <a id="d9"></a>📜 D9: Which automerge label the status looks for

**Chosen:** always the default `automerge` · **Where:** [`src/hscaffold/module/board/watch/watch.py:289`](../../../src/hscaffold/module/board/watch/watch.py#L289) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ `WatchStatus()` built with no label | It is correct for the default label. | [`src/hscaffold/module/board/watch/status/status.py:30-38`](../../../src/hscaffold/module/board/watch/status/status.py#L30-L38) accepts a label, and [`src/hscaffold/model/core/config/git/config.py:66`](../../../src/hscaffold/model/core/config/git/config.py#L66) holds the project's, but the watch passes none. |
| Pass `git.automerge-label` to `WatchStatus` | The plan's assumption says the default applies only when no label is set. | Nothing found against it. |

**Trade-off:** open point: no reason is recorded for leaving the configured label out, and it differs from the plan's assumption. It looks like a defect.

**Revisit when:** now: pass the configured label and add a test.

## <a id="d10"></a>📜 D10: Where the files of the diff come from

**Chosen:** local `git diff`, with no fetch · **Where:** [`src/hscaffold/module/board/watch/diff/diff.py:86-109`](../../../src/hscaffold/module/board/watch/diff/diff.py#L86-L109) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `git diff --name-only` against the base | A round changes nothing in the repository. The host's names follow `--end-of-options`, and the call is limited to 60 s. | When the head commit was never fetched, the diff cannot be read and the comment is reported. |
| Fetch before the diff | Fewer unreadable diffs. | It changes the repository and adds a network call to each round. |

**Trade-off:** some comments are reported that could have been judged.

**Revisit when:** diffs that cannot be read are common in practice.

## <a id="d11"></a>📜 D11: Where the two commands live

**Chosen:** one sub-folder each · **Where:** [`src/hscaffold/command/board/board.py:11`](../../../src/hscaffold/command/board/board.py#L11) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `command/board/watch/` and `command/board/babysit/` | The folder already held five Python files, the limit of AGENT.md (File shape). | It differs from the paths in the ticket's areas. |
| Flat `watch.py` and `babysit.py` | The paths the ticket's areas name. | It breaks the five-files rule, which `tests/convention/` enforces. |

**Trade-off:** none of substance.

**Revisit when:** the board commands are regrouped.

## 🧐 Assumptions behind the choices

- The proposed spec pages are taken as written, because the keys match I-T01-02 and E-F6-04: supports [D1](#d1) and [D6](#d6).
- The fix round is left to T9.33, and only a `FixRound` at `plan-approval` is recorded here: supports [D2](#d2).
- Bound 5 is left to T9.33, and bounds 1, 3 and 4 are applied here: supports [D4](#d4).
- The classifier uses the `reviewer` kind, which is read-only, runs in a throwaway worktree and has a time limit: supports [D3](#d3).
