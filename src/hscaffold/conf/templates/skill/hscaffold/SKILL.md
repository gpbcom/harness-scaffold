---
name: hscaffold
description: "Run the hscaffold command line that manages the harness of {{ project.name }}. Use when the work needs a harness command that no other skill covers."
side-effects: true
---

Run `hscaffold --help` in the project's folder to list the commands, then run the one the work needs.
Pass the arguments you are given through, and never invent a command name.
Show its output as it is. Report a failure when the exit code is not 0.
Before anything that asks for a confirmation, ask the person in the chat, and never answer for them.
Never edit a file the manifest lists: ask the engine to regenerate it.
