🏠 [Harness-Scaffold specifications](../../README.md) › 👤 [Users](../README.md) › 👥 [Personas](README.md) › 🛠️ U04 Platform engineer

# 👤 U04 Platform engineer

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Who

Runs the team's CI, developer machines and credentials; installs tools on every machine and keeps them up to date. (Proposed)

## 👥 Team examples

The DevOps engineer of a mid-size company with Windows and macOS laptops; the platform team serving twenty product teams.

## 🎯 Goals

Install `hscaffold` the same way on every platform, run it in CI with no question, keep credentials out of files and logs.

## 🩹 Pains

Tools that need a given Python, prompt in CI, or write tokens to configuration files.

## ☀️ Daily tasks

Rarely touches the harness day to day.

## 🌙 Occasional tasks

Installs or upgrades `hscaffold` on machines and in CI images, installs the global scope for the team, rotates tokens.

## 💻 Environment

Windows, macOS and Linux; package managers (Homebrew, winget, Scoop, pip); CI of the team's Git host.

## 🎓 Skill level

Expert with CI, packaging and secrets; little interest in the method itself.

## 🔗 Capabilities used

- [🧩 F1 Project setup](../../02-functional/f01-project-setup/README.md)
- [🧩 F3 Harness lifecycle](../../02-functional/f03-harness-lifecycle/README.md)

## ❓ Open questions

None.

---

⬅️ [U03 Maintainer of an existing project](u03-maintainer-of-an-existing-project.md) · ⬆️ [Up](README.md) · ➡️ [U05 Product owner](u05-product-owner.md)
