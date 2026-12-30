# 🎫 T1.01: The reading list

## 🗺️ Roadmap

- Phase: [Phase 1: reference](../../specs/00-vision/roadmap/phases/p1-reference.md#s1)
- Sprint: S1
- Epic: none
- Where: src/reading/, tests/
- Prerequisites: none

## 📦 What it delivers

The package `reading`, with the class `ReadingList` and its `add`, `mark_read` and `unread` methods.

## 📚 Specifications

- [Reading list](../../specs/reading-list.md)

## ✅ Acceptance criteria

- A title that is added is unread until it is marked as read.
- A new list has no unread title.
- `unread` returns every added title that has not been marked as read.
- The list holds at most 50 titles.

## 🚫 Out of scope

Storage on disk, several readers, any screen or command line, and removing a title from the list.

## 🤔 Assumptions

- The brief says both that the list holds at most 50 titles and that a keen reader must be able to keep up to 100. The more conservative bound, 50 titles, is kept.
- The brief leaves the order of the unread titles open, so no order is required.
