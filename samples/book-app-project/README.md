# Book Collection App

*(This README is intentionally rough so you can improve it with GitHub Copilot CLI)*

A Python app for managing books you have or want to read.
It can add, remove, and list books. Also mark them as read.

---

## Current Features

* Reads books from a JSON file (our database)
* Input checking is weak in some areas
* Some tests exist but probably not enough

---

## Files

* `book_app.py` - Main CLI entry point
* `books.py` - BookCollection class with data logic
* `utils.py` - Helper functions for UI and input
* `data.json` - Sample book data
* `tests/test_books.py` - Starter pytest tests

---

## Running the App

```bash
python book_app.py list
python book_app.py add
python book_app.py find
python book_app.py remove
python book_app.py help
```

Choose `find` to search by part of a book title or author name. The search
ignores letter case and displays every match.

## Using the graphical app

Start the desktop app from this directory:

```bash
python book_app_gui.py
```

Type part of a title or author to search as you type. Choose **Read**, **Unread**,
or **All** to filter by reading status. Enter either or both years in **Year
range**, then select **Apply**. The search and filters work together; leave a
field empty to skip that filter.

## Running Tests

```bash
python -m pytest tests/
```

---

## Notes

* Not production-ready (obviously)
* Some code could be improved
* Could add more commands later
