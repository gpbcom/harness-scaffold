🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🎯 [Vision and project](README.md) › 📜 D4 A new GitHub repository

# 📜 D4 A new GitHub repository

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The code needs a home with its own CI, releases and documentation.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **A new GitHub repository** | Its own open-source repository, CI, releases and documentation; the source project consumes its releases |
| Inside the source project first | Built in a folder of the source project's mono-repo, split out later |
| Another host | Not GitHub, or another organisation |

## 🔑 Choice

Harness-Scaffold lives in its own repository, `gpbcom/harness-scaffold`, cloned at `/home/guillaume/Documents/Projects/Others/harness-scaffold`.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Nothing is pushed to GitHub before the owner confirms it.
- How it is built before it can build itself: [D34](../technical/d34-bootstrap-harness-copied-from-simpleerp.md).

## 🔗 Related

[Roadmap](../../00-vision/roadmap/README.md)

---

⬅️ [D2 Python, with rich and Typer](d2-python-with-rich-and-typer.md) · ⬆️ [Up](README.md) · ➡️ [D8 Apache-2.0 licence](d8-apache-2-licence.md)
