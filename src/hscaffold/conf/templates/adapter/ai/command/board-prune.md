---
name: board-prune
description: Delete the branches whose verdict allows it, after a backup bundle for {{ project.name }}.
---

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:

```shell
hscaffold board prune <arguments>
```

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.
