🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-23 A read-only agent runs in a throwaway worktree

# 📌 REQ-T06-23 A read-only agent runs in a throwaway worktree

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The one-off call must run an agent of a read-only kind in a throwaway worktree beside the main checkout, never in the
project itself, must remove that worktree when the call ends, even after a failure, and must refuse the answer when the
agent changed anything in it.

## 💭 Why

[D59](../../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): the engine writes, never the agent.
Read-only tools are the first line ([REQ-T06-02](req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)), but
a tool that ignores its allowed tools would write unseen. Today only two classes check, by recording the whole project
before and after the run, which catches a write once it is made and walks the project twice. A worktree keeps every
write away from the project, and the check becomes a diff of that worktree.

## ☑️ Acceptance criteria

1. Given a kind whose tools are `read-only` ([REQ-T06-21](req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md))
   and a project that is a Git checkout, when the call runs, then it makes a worktree as the waves do
   ([REQ-T06-04](req-t06-04-worktrees-and-hand-offs.md)): beside the main checkout, never in the system's temporary
   folder, with the uncommitted work of the checkout copied in, so that the agent reads the project as it is; and the
   agent works there.
2. Given a caller that names a folder of the project for the agent (the QA folder, the specification folder), when the
   call runs, then the agent works in the same folder of the worktree.
3. Given the run ends, when the call checks the worktree, then any file added, changed or removed since the worktree
   was made refuses the answer with (Proposed) `SEAgentWriteRefused`, naming the first path and the number of paths;
   nothing is copied back to the project, the answer is not returned, and the call is not retried.
4. Given a call that ends, done, failed, refused or cancelled, when it ends, then its worktree is removed, and a
   worktree left by a killed command is removed by the next call, so that `git worktree list` shows none of them
   afterwards.
5. Given a kind whose tools are `none`, when the call runs, then the agent works in an empty throwaway folder beside the
   main checkout instead of a worktree (Proposed), as it reads nothing of the project; a file found in it after the run
   refuses the answer in the same way, and the folder is removed in the same way.
6. Given a folder that is not inside a Git checkout, when a read-only call runs there, then the call keeps today's check
   (Proposed): a record of every file's digest before and after the run refuses any change, and a `WARNING` says that
   the run is not isolated.
7. Given a kind whose tools are `editing` (`spec-writer`, `integrator`), when the call runs, then it works in the folder
   its caller gives, as today: the specification writer in its own worktree, whose hand-off the engine integrates, and
   the integrator in the main checkout ([BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)).
8. Given `DrawingAgent` and `ConventionInference`, when they are read, then they no longer record the project before and
   after the run: the call's check is theirs.
9. Given a project path with spaces or non-ASCII letters, when a call runs on Windows, macOS and Linux, then the
   worktree, its check and its removal work.

## 📊 Measure

Project files changed by a read-only call: 0. Throwaway worktrees and folders left after the calls of a test run: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md),
[F4 Specifications](../../../02-functional/f04-specifications/README.md),
[F5 Tickets](../../../02-functional/f05-tickets/README.md),
[F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md),
[T8 Credentials and safety](../../../03-technical/t08-credentials-and-safety/README.md).

## 🧪 Tests

On a sample repository with uncommitted work, a stand-in agent of a read-only kind reads a changed file and answers;
another writes a file and is refused, the project unchanged; a call killed during its run leaves a worktree that the next
call removes; a kind with no tools runs in an empty folder; a folder outside Git keeps the digest check. On Windows,
macOS and Linux (P9, the epic of the agent calls).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-22 One-off agent calls take a throttle slot, write the journal and record their cost](req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-24 The read-only `hscaffold` MCP server](req-t06-24-the-read-only-hscaffold-mcp-server.md)
