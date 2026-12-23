🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🔐 [T8 Credentials and safety](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T08-02 Environment variables override the keyring in CI

# 📌 REQ-T08-02 Environment variables override the keyring in CI

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

An environment variable must override the keyring for a credential when it is set, so that CI and servers that have no keyring work, and the tool must report which source it used without printing the value.

## 💭 Why

[D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md): credentials are overridable by environment variables in CI. A pipeline injects secrets as variables, and a container has no keyring. The command line of [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and the phase page of P4 expect `hscaffold doctor` to say which source is in use.

## ☑️ Acceptance criteria

1. Given a credential name, when the store reads it, then it reads the variable `HSCAFFOLD_<NAME>_TOKEN` first (Proposed, for example `HSCAFFOLD_GITHUB_TOKEN`) and the keyring only when the variable is not set.
2. Given the variable is set, when the store reads the token, then it does not call the keyring, so a CI job with no keyring works.
3. Given the variable is set and empty, when the store reads the token, then it is treated as not set and a warning names the variable (Proposed).
4. Given both a variable and a keyring entry, when `hscaffold doctor` runs, then it reports that the variable is used and not the keyring, and prints no value.
5. Given the variable names, when a person reads `docs/` or runs `hscaffold credentials show <name>`, then the variable of each credential is listed.
6. Given a credential comes from the environment, when a log or an error mentions it, then only the variable name is written ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📊 Measure

Keyring calls when the variable is set: 0. Variable names documented for each adapter: 100 %.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md) (the CI mode), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md) (`doctor`), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md).

## 🧪 Tests

A test sets the variable with a stand-in keyring that fails on any call, and with both set, on Windows, macOS and Linux; the doctor report is checked for the source line and for the absence of the value.

## ❓ Open questions

None.

---

⬅️ [REQ-T08-01 Credentials in the operating system's keyring](req-t08-01-credentials-in-the-operating-system-s-keyring.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T08-03 No credential in a configuration file or a log](req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
