# Archiving a title

The reading list already keeps titles: `ReadingList`, in `src/reading/reading.py`, has `add`, `mark_read` and `unread`, and holds at most 50 titles.

## Archiving

- A reader who is no longer interested in a book can have it archived, which removes it from the list for good.
- `archive(title: str) -> None` archives a title on the list.
- An archived title is no longer on the list: it is not unread, and it no longer counts towards the 50 titles the list holds.

## Not in this ticket

Keeping a record of archived titles, restoring one, storage on disk, several readers, and any screen or command line.
