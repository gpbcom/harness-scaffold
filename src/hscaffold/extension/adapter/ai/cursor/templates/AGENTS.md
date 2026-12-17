# {{ project.name }}

Instructions for the agents that work on this project.

- The harness's rules, agents, skills and hooks live in `.cursor/` for the editor and in `.grok/` for the `grok` command line.
- A file listed in the manifest belongs to the tool: do not edit it by hand, as the next run of `hscaffold` rewrites it.
- Call the engine through `hscaffold`, and never run `git commit`, `git merge`, `git rebase`, `git stash`, `git reset` or `git push`.
