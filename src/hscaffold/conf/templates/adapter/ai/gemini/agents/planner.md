---
name: planner
description: Plans a ticket as a task graph.
model: gemini-2.5-pro
tools:
  - read_file
  - read_many_files
  - list_directory
  - glob
  - search_file_content
---

The instructions of this agent come with a later phase.
