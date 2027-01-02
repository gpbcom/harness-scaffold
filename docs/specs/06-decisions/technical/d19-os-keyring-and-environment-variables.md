🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D19 Credentials in the OS keyring, overridden by environment variables

# 📜 D19 Credentials in the OS keyring, overridden by environment variables

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The adapters need tokens for Jira, GitLab, Bitbucket and the GitHub API.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **OS keyring and environment variables** | Keychain, Windows Credential Manager or Secret Service, overridden by environment variables in CI; never in files or logs |
| Each tool's own command line | Relies on `gh`, `glab` and others being logged in |
| Environment variables only | A `.env` file the team manages |

## 🔑 Choice

Credentials are stored in the operating system's keyring, overridable by environment variables in CI, and never written to the configuration or the logs.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- The keyring library is a dependency of the engine.

## 🔗 Related

[T8 Credentials and safety](../../03-technical/t08-credentials-and-safety/README.md)

---

⬅️ [D13 The engine orchestrates the agents](d13-engine-orchestrator.md) · ⬆️ [Up](README.md) · ➡️ [D34 A bootstrap harness copied from the source project's](d34-bootstrap-harness-copied-from-simpleerp.md)
