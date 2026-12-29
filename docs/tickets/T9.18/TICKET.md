# 🎫 T9.18: A throwaway worktree for read-only calls

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.18](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): Every new epic starts: the decorators, the agent kinds and the throwaway worktree, among the first tickets of the other new epics
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- A read-only agent run in a throwaway worktree beside the main checkout, with the uncommitted work of the checkout copied in, as [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) criteria 1 and 2 state.
- The diff of that worktree against its base tree, which refuses the answer on any change, as [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) criterion 3 states.
- An empty throwaway folder for a kind with no tools, as [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) criterion 5 states.
- The folder digest kept for a folder outside Git and moved into the engine, as [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) criterion 6 states.
- The removal of the worktree or folder when the call ends, and of the leftovers of a killed command, as [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) criterion 4 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-23: A read-only agent runs in a throwaway worktree](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md): "The one-off call must run an agent of a read-only kind in a throwaway worktree beside the main checkout, never in the project itself"; the ticket delivers its criteria 1 to 6 and 9.
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "a read-only agent runs in a throwaway worktree, removed after it, and the check is a diff of that worktree".
- [📌 REQ-T06-04: Worktrees and hand-offs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): the throwaway worktree is made as the waves make theirs, "beside the main checkout and never in a temporary folder of the system".
- [📌 REQ-T06-21: One agent kind per role, with its tier, tools and routing](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): a kind's tools (`none`, `read-only`, `editing`) say which folder its agent works in.
- [📏 BR-F2-06: The inference agent only reads the code](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md): "the folder is checked unchanged after its run".
- [📝 UC-F2-05: Infer the code conventions with an agent](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md): the run of a read-only agent that the folder digest guards today.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the `worktree` of an `AgentRequest`, `SEAgentWriteRefused` ("A read-only agent changed its throwaway worktree"), and every operation that starts a process an `AsyncRunnable`, one per run, built by its factory.
- [🏗️ Architecture](../../technical/architecture.md): the orchestrator of `engine/orchestrator/`, with its worktrees in `engine/orchestrator/worktree/`.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the place of the engine code, its models and its tests.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's orchestrator and the folder digest, and no front end.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-08, the temporary folders and worktrees the tool makes are removed even on failure, and a later run removes what a killed one left.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** a kind whose tools are `read-only` and a project that is a Git checkout with uncommitted work, **when** the call runs, **then** the agent works in a worktree made beside the main checkout, never in the system's temporary folder, with that uncommitted work copied in. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), [📌 REQ-T06-04](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md))
2. **Given** a caller that names a folder of the project for the agent, **when** the call runs, **then** the agent works in the same folder of the worktree. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md))
3. **Given** an agent that added, changed or removed a file of its worktree, **when** the run ends and the worktree is checked, **then** the answer is refused with `SEAgentWriteRefused`, naming the first path and the number of paths, nothing is copied back to the project, the answer is not returned and the call is not retried. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), [📏 BR-F2-06](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
4. **Given** a call that ends done, failed, refused or cancelled, or a worktree left by a killed command, **when** the call ends, or the next call runs, **then** the worktree is removed and `git worktree list` shows none of them. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md))
5. **Given** a kind whose tools are `none`, **when** the call runs, **then** the agent works in an empty throwaway folder beside the main checkout, a file found in it after the run refuses the answer in the same way, and the folder is removed in the same way. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md))
6. **Given** a folder that is not inside a Git checkout, **when** a read-only call runs there, **then** a record of every file's digest before and after the run refuses any change, and a `WARNING` says that the run is not isolated. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), [📏 BR-F2-06](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
7. **Given** a project path with spaces or non-ASCII letters, **when** a call runs on Windows, macOS and Linux, **then** the worktree, its check and its removal work. ([📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md))

## 🚫 Out of scope

- The one-off agent call `OneShotAgent` that runs its agent through this worktree, see [T9.19](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The new agent kinds and the `agent-kinds` section that gives each kind its tools, see [T9.17](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- `DrawingAgent` and `ConventionInference` no longer recording the project before and after the run (criterion 8 of the requirement), see [T9.21](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- A kind whose tools are `editing` works in the folder its caller gives, as today (criterion 7 of the requirement): nothing changes for it, see [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md).

## 🧐 Assumptions

- REQ-T06-23 is "proposed, waiting for the owner's confirmation of its (Proposed) items": the name `SEAgentWriteRefused`, the empty folder for a kind with no tools and the digest check outside Git are taken as written there.
- T9.19, which builds the one-off call, is a later ticket: T9.18 builds and tests the worktree, its check and its removal on their own with a stand-in agent, ready for that call.
- "Moved into the engine" is read as moving `FolderDigest` under the engine's `worktree/scratch/`. `ConventionInference` uses it and is outside the ticket's areas: the plan changes only its import and keeps its behaviour, and T9.21 removes the use.
- The digest's model `FileDigest` sits in `model/module/adoption/inference/digest/`, which the ticket's areas do not list: the most conservative option is to move it beside the engine's scratch models only if the layer rules require it.
- The specifications do not say how a call tells a leftover worktree of a killed command from one in use by a running call: the plan removes only those whose owning process no longer runs, as BR-F5-04 does for the waves ("the next run removes the worktrees of the dead process").
