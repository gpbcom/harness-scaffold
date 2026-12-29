🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-22 One-off agent calls take a throttle slot, write the journal and record their cost

# 📌 REQ-T06-22 One-off agent calls take a throttle slot, write the journal and record their cost

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every one-off agent call must take its share of its provider's credit check before its agent starts and give it back
when the agent ends, must write one line of a journal of the calls, and must record the tokens it used per model and
its cost, or `not known` where the tool gives no figure.

## 💭 Why

[D59](../../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): one credit check per provider is
shared by every session of the machine, so that agents do not meet rate-limit answers
([REQ-T06-09](req-t06-09-one-credit-check-shared-by-every-session.md),
[D41](../../../06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)), but no one-off call takes it,
and a large adoption draws one screen per agent. The timings, tokens and costs of every run feed the efficiency report
of a phase ([REQ-T06-07](req-t06-07-timings-tokens-and-costs-of-each-run.md),
[UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)),
and the one-off calls are missing from it.

## ☑️ Acceptance criteria

1. Given `orchestrator.credit` in `harness.yaml` (the key of REQ-T06-09, read into the `orchestrator` section, Proposed),
   when a call is ready, then it waits in the credit check for a share of the provider of the tool its kind is routed
   to ([REQ-T06-16](req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)), and gives the share back when its
   agent ends, whatever the outcome. The share is one request and no tokens (Proposed), as no estimate of an agent's
   tokens exists before it runs.
2. Given no `orchestrator.credit`, when a call is ready, then it takes no budget and waits only while a rate-limit hold
   is on its provider, as REQ-T06-09 says.
3. Given a run that ends on a rate-limit answer its adapter recognises, when the call reads it, then it reports it to the
   credit check, so that no session starts a new agent on that provider for the delay, and its retry waits for the
   hold. An adapter that cannot tell a rate-limit answer reports it as a lack
   ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
4. Given an agent that runs, when another agent meets a rate limit or the budget is spent, then it is never stopped for
   it ([REQ-T06-09](req-t06-09-one-credit-check-shared-by-every-session.md)).
5. Given a call that ends, done or not, when it ends, then one JSON line is appended to the journal of the calls
   (Proposed: `.git/hscaffold/calls.jsonl`, never committed, written under a file lock so that commands running at
   once never mix their lines), before any error is raised. It holds `call` (an id), `kind`, `task`, `ticket` (when the
   call is made for a ticket), `command` (the `hscaffold` command), `tool`, `provider`, `model`, `reasoning`,
   `started` and `ended` in UTC, `attempts`, `waited-s` (for credit), `status` (`done`, `failed` or `refused`), `error`
   (a type name only), `tokens` per model and `cost`.
6. Given a project with no Git directory, when a call ends, then its line goes to the user's folder of the engine
   instead (Proposed: `~/.hscaffold/calls/<digest of the project's path>.jsonl`, beside the credit folder).
7. Given an agent's output that reports tokens, when the call records them, then they are summed over its attempts per
   model, each API call counted once ([REQ-T06-07](req-t06-07-timings-tokens-and-costs-of-each-run.md)); the cost is the
   one the tool reports, else the one computed from the prices of the provider's catalogue
   ([REQ-T06-18](req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)), else `not known`, and never
   an estimate.
8. Given calls whose lines name a ticket of a phase, when the efficiency facts of that phase are collected, then their
   timings, tokens and costs count with the ticket's, under their kind, each call once (Proposed).
9. Given a line, when it is written, then it holds no brief, prompt, answer or credential
   ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
10. Given a command stopped during a call, when it runs again, then the call is made again (Proposed): its line is a
    record, not a point to resume from, and the run journal of a ticket stays the one of
    [REQ-T06-05](req-t06-05-journal-and-resume.md).

## 📊 Measure

Calls started without a credit share while `orchestrator.credit` is set: 0. Calls with no journal line: 0. Invented
figures: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md),
[F4 Specifications](../../../02-functional/f04-specifications/README.md),
[F5 Tickets](../../../02-functional/f05-tickets/README.md),
[F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md),
[F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md).

## 🧪 Tests

Against a stand-in provider limited to one request a minute, two calls at once from two processes start one after the
other; a rate-limit answer of one holds the other; the share is given back after a failed and after a cancelled call;
the journal holds one line per call, each with its tokens or `not known`, and two commands at once write whole lines;
the efficiency facts of a sample phase count a call named for its ticket once. On Windows, macOS and Linux (P9, the epic
of the agent calls).

## ❓ Open questions

[Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md): limits on the tokens or money a run, a ticket or a phase
may spend.

---

⬅️ [REQ-T06-21 One agent kind per role, with its tier, tools and routing](req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-23 A read-only agent runs in a throwaway worktree](req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)
