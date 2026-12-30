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
- Write every scratch file only in your own worktree or in the run's temporary folder that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you.
- When a check ran past its time or was killed, report it and never start it again in the background. The done check runs it again.
- Answer with the one JSON object below and nothing else.

The object has these keys:

- `status`: `done`, `blocked` or `failed`.
- `blocked-by`: a list of `<path>: <what to change>`, empty when nothing blocks you.
- `assumptions`: a list of the assumptions you made, empty when there is none.
- `problem`: why the integration failed, empty when it did not.
