# Product brief: a reading list

## Why

People keep a note of what they want to read and lose it. We want a small Python package that keeps that list.

## What to build

The package `reading`, in `src/reading/reading.py`, with one class, `ReadingList`, that starts empty and holds its
list in memory:

- `add(title: str) -> None` puts a title on the list.
- `mark_read(title: str) -> None` records that a title on the list has been read.
- `unread() -> List[str]` returns the titles on the list that have not been read yet.

## Details

- The list holds at most 50 titles.
- Adding a book to the list must work quickly.
- Each entry that has been read is archived and no longer counts as unread.
- A reader who is no longer interested in a book can have it archived, which removes it from the list for good.
- The order in which unread titles are returned is TBD.
- A keen reader must be able to keep up to 100 titles on the list.

## Out of scope

Storage on disk, several readers, and any screen or command line.
