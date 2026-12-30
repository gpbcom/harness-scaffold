# 🎫 T1.02: Archive a title

## 🗺️ Roadmap

- Phase: [Phase 1: reference](../../specs/00-vision/roadmap/phases/p1-reference.md#s1)
- Sprint: S1
- Epic: none
- Where: src/reading/, tests/
- Prerequisites: none

## 📦 What it delivers

`ReadingList.archive(title)`, which removes a title from the list for good.

## 📚 Specifications

- [Archiving a title](../../specs/archive.md)

## ✅ Acceptance criteria

- An archived title is removed from the list for good.
- An archived title is not returned by `unread`, whether or not it had been read.
- The other titles stay on the list, as they were.
- An archived title no longer counts towards the 50 titles the list holds.

## 🚫 Out of scope

A record of archived titles, restoring one, storage on disk, and any screen or command line.

## 🤔 Assumptions

- The brief names no method, so it is `archive(title: str) -> None`, after the brief's word.
- The brief also uses archived for an entry that has been read. Here it means only removal from the list, as the brief says of a book its reader is no longer interested in.
- Archiving a title that is not on the list is not specified, so no behaviour is required for it.
