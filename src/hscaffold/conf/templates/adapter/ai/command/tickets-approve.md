---
name: tickets-approve
description: Approve the plans of a group of tickets after one question, so that they can run for {{ project.name }}. Use when the person asks to approve plans by their ticket references.
---

Before anything else, check that `hscaffold` is on the path (`command -v hscaffold`, or `Get-Command hscaffold` in PowerShell). If it is not, say so in the chat and run nothing: name the `hscaffold-setup` skill of the Harness-Scaffold plugin, which installs it, and the other install channels, the binaries of each GitHub release, the Homebrew tap, winget, Scoop, PyPI and the install scripts.

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:

```shell
hscaffold ticket approve <arguments>
```

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.

When the command asks for a confirmation, ask the person in the chat and wait for their answer. Do nothing more without it, and never answer for them.
