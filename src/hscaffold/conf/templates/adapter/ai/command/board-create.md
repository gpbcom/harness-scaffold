---
name: board-create
description: Create the board of the roadmap on the project-management tool, each item once for {{ project.name }}.
---

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:

```shell
hscaffold board create <arguments>
```

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.
