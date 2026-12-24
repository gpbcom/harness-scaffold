---
name: board-branches
description: Print the verdict of every branch, local and on the host for {{ project.name }}.
---

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:

```shell
hscaffold board branches <arguments>
```

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.
