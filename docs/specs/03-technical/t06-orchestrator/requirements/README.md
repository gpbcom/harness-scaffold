🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 Requirements

# 📌 Requirements

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

One page per item.

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 | REQ-T06-01 | [Task graph run in waves with file ownership](req-t06-01-task-graph-run-in-waves-with-file-ownership.md) | ✅ |
| 📌 | REQ-T06-02 | [Agents started through the AI coding tool adapter](req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) | ✅ |
| 📌 | REQ-T06-03 | [Fixed commands run by the engine, their exit code deciding](req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) | ✅ |
| 📌 | REQ-T06-04 | [Worktrees and hand-offs](req-t06-04-worktrees-and-hand-offs.md) | ✅ |
| 📌 | REQ-T06-05 | [Journal and resume](req-t06-05-journal-and-resume.md) | ✅ |
| 📌 | REQ-T06-06 | [Progress report every two minutes](req-t06-06-progress-report-every-two-minutes.md) | ✅ |
| 📌 | REQ-T06-07 | [Timings, tokens and costs of each run](req-t06-07-timings-tokens-and-costs-of-each-run.md) | ✅ |
| 📌 | REQ-T06-08 | [Limits on agents, CPU and memory](req-t06-08-limits-on-agents-cpu-and-memory.md) | ✅ |
| 📌 | REQ-T06-09 | [One credit check shared by every session](req-t06-09-one-credit-check-shared-by-every-session.md) | ✅ |
| 📌 | REQ-T06-10 | [Blocking findings reach the owners of their files](req-t06-10-blocking-findings-reach-the-owners-of-their-files.md) | ✅ |
| 📌 | REQ-T06-11 | [An agent that ends without its result is retried once](req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md) | ✅ |
| 📌 | REQ-T06-12 | [The done check writes one verdict file](req-t06-12-the-done-check-writes-one-verdict-file.md) | ✅ |
| 📌 | REQ-T06-13 | [The progress report tells every agent state apart](req-t06-13-the-progress-report-tells-every-agent-state-apart.md) | ✅ |
| 📌 | REQ-T06-14 | [The engine runs versioned workflow packs](req-t06-14-the-engine-runs-versioned-workflow-packs.md) | ✅ |
| 📌 | REQ-T06-15 | [The `quick` and `thorough` packs beside the default](req-t06-15-quick-and-thorough-packs-beside-the-default.md) | ✅ |
| 📌 | REQ-T06-16 | [Agent kinds routed to several AI coding tools](req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) | ✅ |
| 📌 | REQ-T06-17 | [Review lenses run in parallel](req-t06-17-review-lenses-run-in-parallel.md) | ✅ |
| 📌 | REQ-T06-18 | [Each step records its provider, model, reasoning level and turns](req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md) | ✅ |
| 📌 | REQ-T06-19 | [The engine does everything the bootstrap does before replacing it](req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) | ✅ |
| 📌 | REQ-T06-20 | [One-off agent calls go through one engine path with a typed answer](req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) | 🔄 |
| 📌 | REQ-T06-21 | [One agent kind per role, with its tier, tools and routing](req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) | 🔄 |
| 📌 | REQ-T06-22 | [One-off agent calls take a throttle slot, write the journal and record their cost](req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md) | 🔄 |
| 📌 | REQ-T06-23 | [A read-only agent runs in a throwaway worktree](req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) | 🔄 |
| 📌 | REQ-T06-24 | [The read-only `hscaffold` MCP server](req-t06-24-the-read-only-hscaffold-mcp-server.md) | 🔄 |
| 📌 | REQ-T06-25 | [The notification sink](req-t06-25-the-notification-sink.md) | 🔄 |
| 📌 | REQ-T06-26 | [Layered packs that extend another, with a three-way merge](req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) | 🔄 |
| 📌 | REQ-T06-27 | [Each step records what shaped its agent](req-t06-27-each-step-records-what-shaped-its-agent.md) | 🔄 |
| 📌 | REQ-T06-28 | [Running agents and starts per minute are capped across every session of the machine](req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md) | 🔄 |
| 📌 | REQ-T06-29 | [The watch follows a run until it really ends](req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) | 🔄 |
| 📌 | REQ-T06-30 | [Only a material change of an approved task runs it again](req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md) | 🔄 |
| 📌 | REQ-T06-31 | [Heavy checks never wait on themselves and keep their temporary files with their run](req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md) | 🔄 |
| 📌 | REQ-T06-32 | [The push run reuses the passing verdict of the ticket's own tree](req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md) | 🔄 |
| 📌 | REQ-T06-33 | [The queues of a run are measured](req-t06-33-the-queues-of-a-run-are-measured.md) | 🔄 |
| 📌 | REQ-T06-34 | [Between full runs only what a fix changed is verified](req-t06-34-between-full-runs-only-what-a-fix-changed-is-verified.md) | 🔄 |
| 📌 | REQ-T06-35 | [A plan owns every file its tasks need](req-t06-35-a-plan-owns-every-file-its-tasks-need.md) | 🔄 |
| 📌 | REQ-T06-36 | [The done check fails on a page that names what the ticket's tree lacks](req-t06-36-the-done-check-fails-on-a-page-that-names-what-the-ticket-s-tree-lacks.md) | 🔄 |
| 📌 | REQ-T06-37 | [A ticket that moves a name rewrites every page that names it](req-t06-37-a-ticket-that-moves-a-name-rewrites-every-page-that-names-it.md) | 🔄 |
| 📌 | REQ-T06-38 | [A merged ticket updates the statuses of the specifications](req-t06-38-a-merged-ticket-updates-the-statuses-of-the-specifications.md) | 🔄 |

---

⬆️ [Up](../README.md) · ➡️ [Interfaces](../interfaces/README.md)
