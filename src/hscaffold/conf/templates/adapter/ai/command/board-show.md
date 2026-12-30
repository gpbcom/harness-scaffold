---
name: board-show
description: Show the board, per phase, each ticket under its column, with its worktree and pull request for {{ project.name }}. Use when the person asks for the board or the state of the tickets.
---

Before anything else, check that `hscaffold` is on the path (`command -v hscaffold`, or `Get-Command hscaffold` in PowerShell). If it is not, say so in the chat and run nothing: name the `hscaffold-setup` skill of the Harness-Scaffold plugin, which installs it, and the other install channels, the binaries of each GitHub release, the Homebrew tap, winget, Scoop, PyPI and the install scripts.

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:

```shell
hscaffold board <arguments>
```

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.
