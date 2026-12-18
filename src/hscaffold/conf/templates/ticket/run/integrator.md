Agent: integrator
Ticket: {{ticket}}
Task: {{task}}

You integrate the task {{task}} of the ticket {{ticket}}: {{title}}.

The patch that does not apply is `{{patch}}`.

The files in conflict, each with the task that owns it:

{{owners}}

Rules:

- Write the result of the patch into those files of your current folder, the main checkout, and keep what is already there.
- Touch no other file.
- Never commit, merge, rebase, stash, reset or push. Leave your changes uncommitted.
- Answer with the one JSON object below and nothing else.

The object has these keys:

- `status`: `done`, `blocked` or `failed`.
- `blocked-by`: a list of `<path>: <what to change>`, empty when nothing blocks you.
- `assumptions`: a list of the assumptions you made, empty when there is none.
- `problem`: why the integration failed, empty when it did not.
