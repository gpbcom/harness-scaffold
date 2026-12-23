🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🖥️ [T9 Terminal experience](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T09-02 Non-interactive mode asks nothing

# 📌 REQ-T09-02 Non-interactive mode asks nothing

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must never ask a question when nobody can answer: in non-interactive mode a prompt does not wait, it raises an error that names the `harness.yaml` key or the option that gives the answer, and the command exits with code 2.

## 💭 Why

[D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md) makes `hscaffold init --config harness.yaml` an equal path and says non-interactive mode asks nothing. [BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md) states that a replay asks no question, and [FL-F1-02](../../../02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md) runs it in CI. The [U04](../../../01-users/personas/u04-platform-engineer.md) persona's pain is tools that prompt in CI: a prompt that waits for a key in a job hangs it until the job times out.

## ☑️ Acceptance criteria

1. Given no terminal on standard input (a pipe, a CI job, a closed stdin), when a command reaches a prompt, then no prompt is drawn, no key is awaited, and the command stops with exit code 2 and a message that names the option or the `harness.yaml` key that would have answered (for example "No terminal found. Give `--config harness.yaml`.", as in [S-F1-01](../../../02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md)).
2. Given the option `--non-interactive` (Proposed), when a command runs in a terminal, then it behaves as with no terminal.
3. Given the environment variable `CI` set to a non-empty value (Proposed), when a command runs, then it behaves as with no terminal.
4. Given a command that has a default for the question and the person gave `--yes` (Proposed), when it runs, then it takes the default and prints the answer it took.
5. Given `--config harness.yaml` with a complete file, when `hscaffold init` runs in any mode, then it asks nothing ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).
6. Given a command that asks for a confirmation before writing, when it runs with no terminal and without `--yes`, then the kit refuses to answer for the person: the command receives the "unattended" outcome and applies its own rule, which its page states ([UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) writes after the preview, [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) writes nothing).
7. Given a non-interactive run, when it ends, then its standard output is the same plain lines whatever the terminal ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)) and no prompt text is in it.
8. Given the same inputs, when a non-interactive command runs twice, then the second run does nothing more than the first ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 📊 Measure

Time to the failure: a prompt reached with no terminal ends the command in under 1 s, never at a timeout. Target: 0 prompts that wait across the 8 criteria, on the 3 systems.

## 🚦 Priority

Must: CI use ([U04](../../../01-users/personas/u04-platform-engineer.md)) and the replay of [F1 Project setup](../../../02-functional/f01-project-setup/README.md) depend on it.

## 🔗 Capabilities served

[T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md) is the capability. It is used by [F1 Project setup](../../../02-functional/f01-project-setup/README.md) (replay), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md) (adopt in CI), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md) (upgrade, uninstall), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md) (release) and every command that confirms before writing.

## 🧪 Tests

- Tests that run every command with standard input closed and assert exit code 2, the message and the absence of any wait (a test timeout of 10 s fails the test).
- A pseudo-terminal test on Linux and macOS and a ConPTY or redirected-input test on Windows, to tell a terminal from a pipe.
- A contract test over the command line ([I-T01-01](../../../03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)): every command that can prompt has a non-interactive answer through an option or a key.

## ❓ Open questions

None. Pages differ on what an unattended confirmation does, see criterion 6: [UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) and [BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) write after the preview with no terminal, while [BR-F2-01](../../../02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) and [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) write nothing without `--yes`. Each command's page decides, and the kit only reports "unattended".

---

⬅️ [REQ-T09-01 Rich prompts, summaries and progress bars](req-t09-01-rich-prompts-summaries-and-progress-bars.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
