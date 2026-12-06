import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import book_app
import books
from books import Book, BookCollection


@pytest.fixture
def sample_collection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> BookCollection:
    """Create a collection with books isolated from the real data file."""
    data_file = tmp_path / "data.json"
    monkeypatch.setattr(books, "DATA_FILE", str(data_file))
    collection = BookCollection()
    collection.books = [
        Book("The Hobbit", "J.R.R. Tolkien", 1937),
        Book("1984", "George Orwell", 1949),
    ]
    return collection


@pytest.mark.parametrize(
    ("query", "expected_title"),
    [
        ("HOB", "The Hobbit"),
        ("orwell", "1984"),
    ],
)
def test_find_searches_by_partial_title_or_author(
    query: str,
    expected_title: str,
    sample_collection: BookCollection,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(book_app, "collection", sample_collection)
    monkeypatch.setattr("builtins.input", lambda _prompt: query)
    monkeypatch.setattr(sys, "argv", ["book_app.py", "find"])

    book_app.main()

    output = capsys.readouterr().out
    assert expected_title in output
    assert "No books found." not in output


def test_find_reports_no_matches(
    sample_collection: BookCollection,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(book_app, "collection", sample_collection)
    monkeypatch.setattr("builtins.input", lambda _prompt: "missing")
    monkeypatch.setattr(sys, "argv", ["book_app.py", "find"])

    book_app.main()

    assert "No books found." in capsys.readouterr().out


def test_handle_add_retries_empty_title(
    sample_collection: BookCollection,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    answers = iter(["", "Dune", "Frank Herbert", "1965"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))
    monkeypatch.setattr(book_app, "collection", sample_collection)

    book_app.handle_add()

    output = capsys.readouterr().out
    assert "Title cannot be empty" in output
    assert sample_collection.books[-1].title == "Dune"
