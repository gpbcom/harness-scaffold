---
name: tickets-plan
description: Write the PLAN.md of a ticket as a task graph, awaiting approval for {{ project.name }}.
---

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:

```shell
hscaffold ticket plan <arguments>
```

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.

When the command asks for a confirmation, ask the person in the chat and wait for their answer. Do nothing more without it, and never answer for them.
