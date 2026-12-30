---
name: ticket-run
description: "Run the approved plan of a ticket of {{ project.name }} wave by wave. Use when the person asks to run an approved ticket by its ID."
---

Run `hscaffold ticket run <ID>` in the project's folder, with the ticket ID you are given.
Pass any other argument through.
Show its output as it is. Report a failure when the exit code is not 0.
Before anything that asks for a confirmation, ask the person in the chat, and never answer for them.
Report the result as it is, and stop for the code review of the person.
