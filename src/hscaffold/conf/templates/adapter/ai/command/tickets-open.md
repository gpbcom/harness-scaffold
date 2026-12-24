---
name: tickets-open
description: Write the TICKET.md of a ticket of the roadmap for {{ project.name }}.
---

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:

```shell
hscaffold ticket open <arguments>
```

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.
