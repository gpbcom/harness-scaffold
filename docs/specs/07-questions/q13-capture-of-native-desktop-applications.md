🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q13 Capture of native desktop applications

# ❓ Q13 Capture of native desktop applications

**Status:** ❓ open

## ❓ Question

How are the screens of a native desktop application (one with no web engine) captured, for its mock-ups and its reverse engineering?

## 💭 Why it matters

Web, mobile web, Electron and Tauri screens are captured by a headless browser; native toolkits (Qt, WinUI, Cocoa, GTK) need operating-system automation, which differs on each platform.

## ⚖️ Options

- **Electron and Tauri in the first release through their web engine; native toolkits later, through a capture adapter per platform (Proposed).**
- Native toolkits in the first release, through each platform's accessibility and screenshot interfaces.
- Desktop limited to web-engine applications.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

Open.

---

⬅️ [Q12 Relicensing the source project's harness code under Apache-2.0](q12-relicensing-simpleerp-s-harness-code.md) · ⬆️ [Up](README.md) · ➡️ [Q14 Gemini CLI and Cursor changed in 2026](q14-gemini-cli-and-cursor-changed-in-2026.md)
