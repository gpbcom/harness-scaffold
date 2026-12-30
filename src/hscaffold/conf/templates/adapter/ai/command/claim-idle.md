---
name: claim-idle
description: Release the claims left idle for too long for {{ project.name }}. Use when the person asks to free the tickets nobody is working on.
---

Before anything else, check that `hscaffold` is on the path (`command -v hscaffold`, or `Get-Command hscaffold` in PowerShell). If it is not, say so in the chat and run nothing: name the `hscaffold-setup` skill of the Harness-Scaffold plugin, which installs it, and the other install channels, the binaries of each GitHub release, the Homebrew tap, winget, Scoop, PyPI and the install scripts.

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:

```shell
hscaffold claim idle <arguments>
```

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.
