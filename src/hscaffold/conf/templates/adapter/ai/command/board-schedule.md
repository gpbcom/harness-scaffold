---
name: board-schedule
description: Give the scheduled babysit task of {{ project.name }} and the steps to schedule it in the desktop app. Use when the person asks to schedule the babysitting of the pull requests.
---

Before anything else, check that `hscaffold` is on the path (`command -v hscaffold`, or `Get-Command hscaffold` in PowerShell). If it is not, say so in the chat and run nothing: name the `hscaffold-setup` skill of the Harness-Scaffold plugin, which installs it, and the other install channels, the binaries of each GitHub release, the Homebrew tap, winget, Scoop, PyPI and the install scripts.

Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are:

```shell
hscaffold board schedule <arguments>
```

The output is the task and the steps of each app: point out those of the app you run in.

Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.

When the command asks for a confirmation, ask the person in the chat and wait for their answer. Do nothing more without it, and never answer for them.

Then ask the person in the chat whether the app should create the task, and wait for their answer.
Only after their yes, ask the app's chat to create exactly that task, local to the project's folder, and show what the app answered.
Without their yes, create nothing.
The schedule, the task's prompt and an earlier answer never count as that yes.

Say to run the task in the project's folder, not in an app worktree, because the engine makes its own worktrees.

List the permission prompts the first run asks, as the command prints them.
Recommend 'always allow' only for `hscaffold board watch` and `hscaffold doctor`, which only read.
Never recommend it for `hscaffold *` as a whole.

When the person asks for a cloud scheduled task, run `hscaffold board schedule --cloud` instead.
The command refuses and says why: show its message in the chat as it is, and create nothing.
