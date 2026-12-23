🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🔐 [T8 Credentials and safety](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T08-01 Credentials in the operating system's keyring

# 📌 REQ-T08-01 Credentials in the operating system's keyring

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The tool must store and read the token of each Git host and project-management tool in the operating system's keyring: Keychain on macOS, Credential Manager on Windows and Secret Service on Linux.

## 💭 Why

[D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md): the adapters need tokens for Jira, GitLab, Bitbucket and the GitHub API. The operating system's keyring keeps them encrypted, out of the repository and out of reach of other users. The keyring library is a dependency of the engine.

## ☑️ Acceptance criteria

1. Given a credential name (`github`, `gitlab`, `bitbucket`, `jira`, Proposed), when `hscaffold credentials set <name>` runs, then it asks for the token with no echo and stores it in the keyring under the service `hscaffold` (Proposed).
2. Given a stored token, when an adapter asks the store for it, then it reads back the same value on Windows, macOS and Linux.
3. Given `hscaffold credentials show <name>`, when it runs, then it prints the token masked and the source it comes from, never in full.
4. Given `hscaffold credentials remove <name>`, when it runs, then the entry is removed from the keyring and a second run does nothing ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
5. Given a Linux machine with no Secret Service (a server), when the store is asked for a token, then it fails with a message that names the credential and the environment variable that can replace it ([REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)), and it never writes the token to a file instead.
6. Given a command that needs a credential which is not stored and not in the environment, when it runs, then it names the credential and `hscaffold credentials set`, prints no secret and changes nothing ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).

## 📊 Measure

Tokens written outside the keyring: 0. Round trip (set, read, remove) passed on the three systems in CI: 3 of 3.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md), and the adapters [REQ-T03-01](../../../03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md) and [REQ-T04-01](../../../03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md).

## 🧪 Tests

A test stores, reads and removes a token through the real keyring of each CI system (Windows, macOS, and Linux with a Secret Service), and with a stand-in keyring in the default suite. A test removes the Secret Service and checks the message.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [REQ-T08-02 Environment variables override the keyring in CI](req-t08-02-environment-variables-override-the-keyring-in-ci.md)
