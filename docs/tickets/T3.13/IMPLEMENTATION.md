# 🎫 T3.13: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Each hook reads a `HookEvent`, returns a `HookDecision`, exits with the tool's blocking code on a refusal and names the rule and the allowed way ([REQ-T13-02](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)).
- In CI no command reserved to a person is runnable by an agent role ([REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- The wave plan of P5 and the branch verdicts of P6 do not exist yet, so `guard-ownership` and `sync-branches` must allow and say so ([TICKET.md](TICKET.md), criterion 3).
- Nothing is invented beyond the specifications (TKT-8), and the layers, one class per file and the folder rules of [`AGENT.md`](../../../AGENT.md) hold.
- The contract tests pass on Windows, macOS and Linux ([Platforms](../../specs/05-non-functional/platforms.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How `guard-role` matches a denied command | Program base name plus positional words, skipping the listed valued options | Match the raw words as a prefix | A valued option missing from the list still slips past |
| [📜 D2](#d2) | What `guard-git` refuses | Every commit, merge, rebase, reset, push and stash by an agent | Only changes to a long-lived branch | An agent can no longer commit at all |
| [📜 D3](#d3) | What a hook does on a broken event | Guards refuse, the other hooks allow | Every hook allows | A broken event can stop a tool call |
| [📜 D4](#d4) | Where the CI role lists and the role come from | `orchestrator.ci-roles` of `harness.yaml` and `HSCAFFOLD_AGENT_ROLE` | A list in code | New key and setting no specification names |
| [📜 D5](#d5) | How a tool without an event is handled | Report a lack, with its replacement | Guess an event for the tool | A tool runs without that hook |
| [📜 D6](#d6) | Answer to the tool | Exit code 2 with the message on stderr, for all four tools | A JSON answer per tool | Only Claude Code's answer is specified |
| [📜 D7](#d7) | `sync-branches` with no P6 command | Allow and say so; start a detached job when a command is set | Wait until P6 | The real sync is untested until P6 |
| [📜 D8](#d8) | Time limits | Engine stops a guard at 9 s; tool timeouts in Claude Code settings only | Same keys for every tool | Other tools have no tool-side limit |
| [📜 D9](#d9) | Where the status line lives | `module/rule/status/` and a local board file | Call the network for the board | The file shape is an assumption of P6 |
| [📜 D10](#d10) | Antigravity | Not wired | Add a fifth mapping | Its template still calls an unknown hook |

## <a id="d1"></a>📜 D1: How `guard-role` matches a denied command

**Chosen:** the program's base name, then positional words, skipping options and the value of each option in `VALUED_OPTIONS` · **Where:** [`src/hscaffold/module/rule/hook/guard/role/role.py:110`](../../../src/hscaffold/module/rule/hook/guard/role/role.py#L110) · **Source:** review (blocking finding, round 1)

| Option | For | Against |
| --- | --- | --- |
| ✅ Positional words | Refuses `/usr/bin/gh pr merge`, `gh -R o/r pr merge`, `kubectl -n prod apply`, `terraform -chdir=infra apply` (11 cases of [`test_role.py:179`](../../../tests/module/rule/hook/guard/role/test_role.py#L179)) | A valued option that is not listed leaves a stray word before the verb |
| Match the raw words as a prefix | Simple | A path or an option before the verb made the denied command runnable, which broke REQ-T08-04 |
| Find the denied verb words in order among the words (review follow-up) | Would also catch unlisted options | Not built; it needs its own cases and may over-refuse |

**Trade-off:** the list of valued options must be kept complete; `kubectl --token t apply` still passes. The bootstrap guard has the same gap.

**Revisit when:** a form in the [follow-ups](EXPLAIN.md#-follow-ups) shows up in a CI agent, or the kubectl and helm option lists change.

## <a id="d2"></a>📜 D2: What `guard-git` refuses

**Chosen:** every git commit, merge, rebase, reset, push and stash (but `stash list` and `show`) by an agent · **Where:** [`src/hscaffold/module/rule/hook/guard/git/git.py:296`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L296) · **Source:** PLAN.md, assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse every Git write reserved to a person | [REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) lists the writes reserved to a person as well as the long-lived branches | An agent cannot commit even on a feature branch |
| Refuse only changes to a long-lived branch | Narrower | Leaves the writes reserved to a person open |

**Trade-off:** the flow break and the person's writes are two separate checks ([`git.py:270`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L270), [`git.py:296`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L296)), so each message names its own rule. `HSCAFFOLD_GITFLOW_BYPASS` is the proposed name of the setting it refuses to see set ([`git.py:50`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L50)).

**Revisit when:** the specifications name the exact Git writes, or the engine's own commit path runs through an agent.

## <a id="d3"></a>📜 D3: What a hook does on a broken event

**Chosen:** guards fail closed, the other hooks fail open · **Where:** [`src/hscaffold/module/rule/hook/guard/guard.py:15`](../../../src/hscaffold/module/rule/hook/guard/guard.py#L15), [`flow.py:155`](../../../src/hscaffold/module/rule/hook/flow.py#L155) · **Source:** PLAN.md, REQ-T13-02 (Proposed)

| Option | For | Against |
| --- | --- | --- |
| ✅ Guards refuse, others allow | Criterion 5; a guard that allowed on doubt would be no guard | A bad event or a timeout stops a tool call |
| Every hook allows | Never blocks work | Defeats the guards |

**Trade-off:** availability for safety on the four guards. **Revisit when:** REQ-T13-02's failing mode changes from Proposed.

## <a id="d4"></a>📜 D4: Where the CI role lists and the role come from

**Chosen:** the key `orchestrator.ci-roles` of `harness.yaml`, read through `HarnessConfig`, and the setting `HSCAFFOLD_AGENT_ROLE` · **Where:** [`src/hscaffold/model/core/config/orchestrator/config.py:51`](../../../src/hscaffold/model/core/config/orchestrator/config.py#L51) · **Source:** PLAN.md, assumptions

REQ-T13-05 names neither the key, the setting nor the form of an entry (a tool name, or a tool name with a command prefix). The alternative of a list in code was not chosen, since [`AGENT.md`](../../../AGENT.md) keeps data in YAML. The reason beyond that is not recorded.

**Trade-off:** a new key and setting that the specifications may name differently. **Revisit when:** a specification names them.

## <a id="d5"></a>📜 D5: How a tool without an event is handled

**Chosen:** only the events already in each tool's shipped template are used; any other hook is a lack with its replacement · **Where:** [`src/hscaffold/extension/adapter/ai/hook.py:196`](../../../src/hscaffold/extension/adapter/ai/hook.py#L196), [`codex/hook/mapping.py`](../../../src/hscaffold/extension/adapter/ai/codex/hook/mapping.py) · **Source:** PLAN.md, TKT-8

| Option | For | Against |
| --- | --- | --- |
| ✅ Report a lack | No event invented; the ticket asks for it | Codex lacks `guard-ownership`, `guard-role`, `check-touched` and `sync-branches`; Gemini CLI `guard-role`, `check-touched` and `sync-branches`; Cursor `guard-ownership`, `guard-role` and `sync-branches` |
| Use an event the tool may have | More coverage | The specifications do not state it |

Lacks are shown by `hscaffold hook --list` and `hook_lacks()`, not `lacks()`, because the adapter contract refuses a capability both declared and lacking. The doctor and wizard do not show them.

**Revisit when:** the specifications give the tools' other events.

## <a id="d6"></a>📜 D6: Answer to the tool

**Chosen:** exit code 2, message on stderr, for all four tools · **Where:** [`src/hscaffold/extension/adapter/ai/hook.py:261`](../../../src/hscaffold/extension/adapter/ai/hook.py#L261) · **Source:** PLAN.md

I-T13-01 states it for Claude Code only. The shapes of the Codex, Gemini CLI and Cursor events are also not specified, so the recordings under [`tests/contract/hook/recording/`](../../../tests/contract/hook/recording/codex.json) are written from the assumed shapes, not captured from the tools. This was taken as the most conservative reading. **Revisit when:** a recording is captured from a real tool.

## <a id="d7"></a>📜 D7: `sync-branches` with no P6 command

**Chosen:** allow and say so when no command is set; otherwise start it detached and return · **Where:** [`src/hscaffold/module/rule/hook/guard/branch/branch.py:56`](../../../src/hscaffold/module/rule/hook/guard/branch/branch.py#L56), [`job/job.py:66`](../../../src/hscaffold/module/rule/hook/guard/branch/job/job.py#L66) · **Source:** PLAN.md, TICKET.md criteria 3 and 4

Criterion 4 asks for a background start that returns at once, so it is built and tested with a stand-in command. The alternative, building nothing until P6, would leave criterion 4 unproved. **Trade-off:** the real prune and rebase is seen only when P6 supplies the command. **Revisit when:** P6 lands.

## <a id="d8"></a>📜 D8: Time limits

**Chosen:** the engine stops a guard at 9 s ([`guard.py:31`](../../../src/hscaffold/module/rule/hook/guard/guard.py#L31)); timeouts of 10 s and 300 s are written in Claude Code's settings only · **Source:** PLAN.md

The specifications give no timeout key for the other tools, so none is invented. **Trade-off:** Codex, Gemini CLI and Cursor rely on the engine's limit alone. **Revisit when:** a specification gives their timeout key.

## <a id="d9"></a>📜 D9: Where the status line lives

**Chosen:** `src/hscaffold/module/rule/status/`, reading `hscaffold/board-items.json` in the Git common folder · **Where:** [`src/hscaffold/module/rule/status/board/board.py:30`](../../../src/hscaffold/module/rule/status/board/board.py#L30) · **Source:** PLAN.md

[REQ-T13-06](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md) requires local state only, so no network call is made (criterion 7). E-F6-01 names the file but not its exact shape, so P6 may have to adjust one class. A ticket counts as running when its journal has a task running or handed off.

## <a id="d10"></a>📜 D10: Antigravity is not wired

**Chosen:** four mappings, none for Antigravity · **Source:** PLAN.md

TICKET.md lists four adapter folders and no specification gives the JSON answer Antigravity refuses with. Criterion 8 is read as every adapter that gives a mapping. **Trade-off:** its template still calls `hscaffold hook guard`, which exits 2 as an unknown hook, as it does today. **Revisit when:** the person adds an Antigravity task or the answer is specified.

## 🧐 Assumptions behind the choices

- Q10 (hooks on Windows) is open and `hscaffold hook <name>` with the frozen binary is its Proposed answer: supports [D3](#d3) and [D6](#d6).
- The shapes of the Codex, Gemini CLI and Cursor events and the exit code 2 for them are assumed: supports [D5](#d5) and [D6](#d6).
- The key `orchestrator.ci-roles` and the setting `HSCAFFOLD_AGENT_ROLE` are proposed by the plan, since REQ-T13-05 names neither: supports [D4](#d4).
