🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-04 Logs on stderr, a stable stdout for scripts

# 📌 REQ-T01-04 Logs on stderr, a stable stdout for scripts

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must send its logs to stderr at a level the environment chooses, and a command's stdout must be the same at every log level, so that scripts, hooks and agents can parse it.

## 💭 Why

A hook, a workflow or a person's script reads stdout. A log line there would break it. SimpleERP's harness does this with `ERP_HARNESS_LOG_LEVEL` and the engine keeps the rule.

## ☑️ Acceptance criteria

1. Given the same command and input, when it runs with the log level `DEBUG` and then `ERROR`, then stdout is byte-for-byte the same and only stderr differs.
2. Given no setting, when a command runs, then it logs `WARNING` and above to stderr.
3. Given the environment variable `HSCAFFOLD_LOG_LEVEL` (Proposed) set to a level name, when a command runs, then the logs follow it; given an unknown name, then the engine logs a warning and keeps `WARNING`.
4. Given a typed secret, a token or a credential, when any level logs, then the line holds no such value, only field names and exception type names ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
5. Given a failure, when the command ends, then the message the person reads is on stderr, the exit code says why (0, 1 or 2, [I-T01-01](../../../03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)), and stdout holds only what the command prints by design.
6. Given an output that is not a terminal, when a command runs, then stderr holds no colour code ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).
7. Given the log settings, when the engine starts, then they are read from `src/hscaffold/conf/logger.yaml` ([D56](../../../06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)): the console handler writes to stderr, and the file handler writes to the user's log folder, never to stdout.

## 📊 Measure

Differences between the stdout of two runs at different levels: 0 bytes. Log lines that hold a secret in a DEBUG run of every command: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

Every capability that a script or an agent runs, mainly [F5](../../../02-functional/f05-tickets/README.md), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7](../../../02-functional/f07-rules-and-enforcement/README.md) and [T6](../../../03-technical/t06-orchestrator/README.md). It serves the hooks of [F7](../../../02-functional/f07-rules-and-enforcement/README.md) and the agents of [T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

`tests/command/` runs each command at two levels and compares stdout. A test of the credentials ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) fails on any DEBUG line that holds the token. Run on the three systems ([P0](../../../00-vision/roadmap/phases/01-p0-foundations.md), ticket T0.08).

## ❓ Open questions

None.

---

⬅️ [REQ-T01-03 Every command can run again and does nothing twice](req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-05 Packs and adapters found through a registry, third-party ones included](req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
