---
name: implementer
description: Implements one task of a ticket.
model: gemini-2.5-flash
tools:
  - read_file
  - read_many_files
  - list_directory
  - glob
  - search_file_content
  - replace
  - write_file
  - run_shell_command
---

The instructions of this agent come with a later phase.
