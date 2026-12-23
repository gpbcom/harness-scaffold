🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-03 Fixed commands run by the engine, their exit code deciding

# 📌 REQ-T06-03 Fixed commands run by the engine, their exit code deciding

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must run every fixed command (a check, a test run, a format, a start rule, a plan check) itself, with no agent, and the command's exit code must decide its result.

## 💭 Why

[D13](../../../06-decisions/technical/d13-engine-orchestrator.md): a fixed command needs no judgement, and an agent that reads its output can misreport it. SimpleERP's workflow could not run a shell command without an agent, so it paid a model to run one command line (TKT-7 of SimpleERP's harness). The engine runs it directly: cheaper, and the verdict is the exit code.

## ☑️ Acceptance criteria

1. Given a fixed command that exits with `0`, when the engine runs it, then its task is done, and with a non-zero code its task is `failed` with the code and the captured output kept as evidence.
2. Given the commands of one gate, when they are batched, then each one's exit code is recorded on its own and a failure of one does not hide the others (Proposed).
3. Given a fixed command runs past its timeout, when the time passes, then the engine stops its whole process group, so that no child outlives the run, and the task is `failed` with the reason.
4. Given the engine itself is stopped, when it ends, then every process it started is stopped too.
5. Given a fixed command is run on Windows, macOS and Linux, when it is given as an argument list, then it runs without a shell, with paths that hold spaces.
6. Given a command's output holds a credential, when it is stored as evidence, then it is stored with the credential removed ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📊 Measure

Fixed commands run through an agent: 0. Verdicts that differ from the exit code: 0. Processes left after a run: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

Unit tests with scripts that exit with a chosen code, print a lot, sleep and spawn a child, on Windows, macOS and Linux. A test counts the processes alive after the timeout and after a stop of the engine.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-02 Agents started through the AI coding tool adapter](req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-04 Worktrees and hand-offs](req-t06-04-worktrees-and-hand-offs.md)
