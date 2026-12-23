🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🔐 [T8 Credentials and safety](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T08-03 No credential in a configuration file or a log

# 📌 REQ-T08-03 No credential in a configuration file or a log

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

No credential may be written to `harness.yaml`, to any other file the tool writes, to a log line or to an error message.

## 💭 Why

[D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md) and [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md): a token in a file is committed, copied or read by an agent, and a token in a log is kept for months. The adoption scan and the QA fleet also meet secrets in other people's files and must not repeat them.

## ☑️ Acceptance criteria

1. Given `harness.yaml` holds a credential name or a variable name, when it is read, then it is accepted, and given it holds a value that looks like a token (the known prefixes of the hosts, Proposed), then it is refused and the field is named, never the value ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
2. Given the engine reads a credential, when it logs at `DEBUG`, then no line of the log, the standard output or the standard error holds the token: the store registers each value it reads with a filter that masks it in every log handler.
3. Given an adapter fails because a token is missing or refused, when it raises, then the message names the credential and not its value.
4. Given a scan reads a file that holds a secret (a configuration, an instruction file, a CI file), when it reports, then it prints the path and the kind of finding, never the value ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).
5. Given an agent is started, when its environment is built, then it holds none of the `HSCAFFOLD_*_TOKEN` variables (Proposed), and the evidence and logs of a fixed command are stored with the credential removed.
6. Given a whole run on a temporary project, when the project folder, the log folder and the captured output are searched for the token, then it is found nowhere.

## 📊 Measure

Occurrences of a token in files, logs and messages after a run: 0, over the test corpus including `DEBUG` level and a failing adapter.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md).

## 🧪 Tests

A test logs at `DEBUG` with a known token and fails on any line, file or message that holds it, including after a forced failure; a test of the `harness.yaml` model with a token-like value; a scan of a sample with a planted secret. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T08-02 Environment variables override the keyring in CI](req-t08-02-environment-variables-override-the-keyring-in-ci.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T08-04 Agents never take the actions reserved to a person](req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
