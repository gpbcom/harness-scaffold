# Reading list

A small Python package keeps the list of what a reader wants to read.

## The list

- The package is `reading`, in `src/reading/reading.py`, with one class, `ReadingList`, that starts empty and holds its list in memory.
- `add(title: str) -> None` puts a title on the list.
- `mark_read(title: str) -> None` records that a title on the list has been read.
- `unread() -> List[str]` returns the titles on the list that have not been read yet.
- Each entry that has been read is archived and no longer counts as unread.
- The list holds at most 50 titles.

## Not in this ticket

Storage on disk, several readers, and any screen or command line. Removing a title from the list.
