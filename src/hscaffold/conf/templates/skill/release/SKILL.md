---
name: release
description: "Release a version of {{ project.name }} with hscaffold. Use when the person asks for a release, and only then."
side-effects: true
---

Run `hscaffold release` in the project's folder, only after the person asked for a release.
Pass the arguments you are given through.
Show its output as it is. Report a failure when the exit code is not 0.
Before anything that asks for a confirmation, ask the person in the chat, and never answer for them.
