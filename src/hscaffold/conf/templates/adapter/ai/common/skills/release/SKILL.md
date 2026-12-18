---
name: release
description: Runs the release command of hscaffold for {{ project.name }}, when this version has one.
---

Run `hscaffold --help` in the project's folder to find the command for the release.
If the list has none, say plainly that this version of the engine has no release command, and stop.
Never invent a command name.
Otherwise run the command you found, pass the arguments you are given through, and show its output as it is.
Report a failure when the exit code is not 0.
Before anything that asks for a confirmation, ask the person in the chat.
