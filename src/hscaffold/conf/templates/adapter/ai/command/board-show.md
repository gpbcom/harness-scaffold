---
name: board-show
description: Show the board, per phase, each ticket under its column, with its worktree and pull request for {{ project.name }}.
---

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:

```shell
hscaffold board <arguments>
```

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.
