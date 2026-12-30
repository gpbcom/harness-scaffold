---
name: ticket-plan
description: "Plan a ticket of {{ project.name }} as a task graph that awaits approval. Use when the person asks to plan a ticket by its ID."
---

Run `hscaffold ticket plan <ID>` in the project's folder, with the ticket ID you are given.
Pass any other argument through.
Show its output as it is. Report a failure when the exit code is not 0.
Before anything that asks for a confirmation, ask the person in the chat, and never answer for them.
Report the plan as it is, and stop for the approval of the person.
