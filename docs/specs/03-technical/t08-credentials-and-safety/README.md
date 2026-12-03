🏠 [Harness-Scaffold specifications](../../README.md) › ⚙️ [Technical capabilities](../README.md) › 🔐 T8 Credentials and safety

# 🔐 T8 Credentials and safety

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P4 of the [roadmap](../../00-vision/roadmap/README.md).

## Summary

The tokens of Jira, GitLab, Bitbucket and the GitHub API live in the operating system's keyring, overridden by environment variables in CI, and never appear in a configuration file or a log (D19). Agents are kept from the actions only a person takes: merging, pushing to long-lived branches, releasing, approving.

## Used by

[F5 Tickets](../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../02-functional/f06-board-gitflow-and-release/README.md), [F8 QA persona fleet](../../02-functional/f08-qa-persona-fleet/README.md)

## Decisions

[D19](../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)

## Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 |  | [Requirements](requirements/README.md) | 🔄 |

---

⬅️ [T7 Templates and managed files](../t07-templates-and-managed-files/README.md) · ⬆️ [Up](../README.md) · ➡️ [T9 Terminal experience](../t09-terminal-experience/README.md)
