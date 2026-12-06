import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import books
from books import BookCollection


@pytest.fixture(autouse=True)
def use_temp_data_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Use a temporary data file for each test."""
    temp_file = tmp_path / "data.json"
    temp_file.write_text("[]")
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))


def test_add_book() -> None:
    collection = BookCollection()
    initial_count = len(collection.books)
    collection.add_book("1984", "George Orwell", 1949)
    assert len(collection.books) == initial_count + 1
    book = collection.find_book_by_title("1984")
    assert book is not None
    assert book.author == "George Orwell"
    assert book.year == 1949
    assert book.read is False

def test_mark_book_as_read() -> None:
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    result = collection.mark_as_read("Dune")
    assert result is True
    book = collection.find_book_by_title("Dune")
    assert book.read is True

def test_mark_book_as_read_invalid() -> None:
    collection = BookCollection()
    result = collection.mark_as_read("Nonexistent Book")
    assert result is False

def test_remove_book() -> None:
    collection = BookCollection()
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    result = collection.remove_book("The Hobbit")
    assert result is True
    book = collection.find_book_by_title("The Hobbit")
    assert book is None

def test_remove_book_invalid() -> None:
    collection = BookCollection()
    result = collection.remove_book("Nonexistent Book")
    assert result is False


def test_list_by_year_returns_inclusive_range() -> None:
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    collection.add_book("The Martian", "Andy Weir", 2011)
    collection.add_book("A Time to Return", "Example Author", 1960)

    assert [book.title for book in collection.list_by_year(1960, 1965)] == [
        "Dune",
        "A Time to Return",
    ]
    assert collection.list_by_year(2000, 2010) == []


@pytest.mark.parametrize(
    ("start", "end", "message"),
    [
        ("1960", 1965, "Start year"),
        (1960, 1965.5, "End year"),
        (True, 1965, "Start year"),
    ],
)
def test_list_by_year_rejects_non_integer_values(
    start: object,
    end: object,
    message: str,
) -> None:
    collection = BookCollection()

    with pytest.raises(TypeError, match=message):
        collection.list_by_year(start, end)  # type: ignore[arg-type]


def test_list_by_year_rejects_reversed_range() -> None:
    collection = BookCollection()

    with pytest.raises(ValueError, match="Start year"):
        collection.list_by_year(1965, 1960)


def test_filter_books_matches_title_or_author_without_case_sensitivity() -> None:
    collection = BookCollection()
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    collection.add_book("1984", "George Orwell", 1949)

    assert [book.title for book in collection.filter_books("HOB")] == ["The Hobbit"]
    assert [book.title for book in collection.filter_books("orwell")] == ["1984"]


def test_filter_books_combines_read_status_and_year_range() -> None:
    collection = BookCollection()
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    collection.add_book("1984", "George Orwell", 1949)
    collection.add_book("Animal Farm", "George Orwell", 1945)
    collection.mark_as_read("1984")

    books = collection.filter_books(
        query="George",
        read=True,
        min_year=1940,
        max_year=1950,
    )

    assert [book.title for book in books] == ["1984"]


def test_filter_books_empty_query_and_missing_year_bounds_do_not_filter() -> None:
    collection = BookCollection()
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    collection.add_book("1984", "George Orwell", 1949)

    assert collection.filter_books("   ") == collection.list_books()
    assert collection.filter_books(min_year=1940) == [collection.books[1]]
    assert collection.filter_books(max_year=1940) == [collection.books[0]]


def test_filter_books_rejects_reversed_year_range() -> None:
    collection = BookCollection()

    with pytest.raises(ValueError, match="Minimum year"):
        collection.filter_books(min_year=1950, max_year=1940)
