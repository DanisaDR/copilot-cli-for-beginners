import json
from dataclasses import dataclass, asdict
from typing import List, Optional

DATA_FILE = "data.json"


@dataclass
class Book:
    title: str
    author: str
    year: int
    read: bool = False


class BookCollection:
    def __init__(self) -> None:
        # Load saved data so the collection is ready to use immediately.
        self.books: List[Book] = []
        self.load_books()

    def load_books(self) -> None:
        """Load books from the JSON file if it exists."""
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                self.books = [Book(**b) for b in data]
        except FileNotFoundError:
            # A missing file is normal when the collection is used for the first time.
            self.books = []
        except json.JSONDecodeError:
            print("Warning: data.json is corrupted. Starting with empty collection.")
            self.books = []

    def save_books(self) -> None:
        """Save the current book collection to JSON."""
        with open(DATA_FILE, "w") as f:
            # Convert each dataclass to a dictionary before serializing it.
            json.dump([asdict(b) for b in self.books], f, indent=2)

    def add_book(self, title: str, author: str, year: int) -> Book:
        book = Book(title=title, author=author, year=year)
        # Update memory before saving the complete collection to disk.
        self.books.append(book)
        self.save_books()
        return book

    def list_books(self) -> List[Book]:
        # This is the live list; changing it does not automatically save to disk.
        return self.books

    def find_book_by_title(self, title: str) -> Optional[Book]:
        # Return the first matching title, ignoring letter case.
        for book in self.books:
            if book.title.lower() == title.lower():
                return book
        return None

    def mark_as_read(self, title: str) -> bool:
        book = self.find_book_by_title(title)
        if book:
            # Persist the status change so it remains after the next startup.
            book.read = True
            self.save_books()
            return True
        return False

    def remove_book(self, title: str) -> bool:
        """Remove a book by title."""
        book = self.find_book_by_title(title)
        if book:
            # Remove only the first matching title, then persist the change.
            self.books.remove(book)
            self.save_books()
            return True
        return False

    def find_by_author(self, author: str) -> List[Book]:
        """Find all books by a given author."""
        # Match the complete author name while ignoring letter case.
        return [b for b in self.books if b.author.lower() == author.lower()]

    def list_by_year(self, start: int, end: int) -> List[Book]:
        """Return books published within an inclusive year range.

        Parameters:
            start: Earliest publication year to include.
            end: Latest publication year to include.

        Returns:
            A list of books whose publication year is between ``start`` and
            ``end``, including both boundaries.
        """
        for label, year in (("Start", start), ("End", end)):
            if not isinstance(year, int) or isinstance(year, bool):
                raise TypeError(f"{label} year must be a whole number.")
        if start > end:
            raise ValueError("Start year cannot be greater than end year.")

        return [book for book in self.books if start <= book.year <= end]

    def filter_books(
        self,
        query: str = "",
        read: Optional[bool] = None,
        min_year: Optional[int] = None,
        max_year: Optional[int] = None,
    ) -> List[Book]:
        """Return books matching all supplied search and filter criteria."""
        # Reject invalid filters before comparing them with the stored books.
        if not isinstance(query, str):
            raise TypeError("Search query must be text.")
        if read is not None and not isinstance(read, bool):
            raise TypeError("Read filter must be True, False, or None.")
        for label, year in (("Minimum", min_year), ("Maximum", max_year)):
            if year is not None and (
                not isinstance(year, int) or isinstance(year, bool)
            ):
                raise TypeError(f"{label} year must be a whole number.")
        if min_year is not None and max_year is not None and min_year > max_year:
            raise ValueError("Minimum year cannot be greater than maximum year.")

        normalized_query = query.strip().casefold()
        # Apply every supplied filter; the query can match either title or author.
        return [
            book
            for book in self.books
            if (
                not normalized_query
                or normalized_query in book.title.casefold()
                or normalized_query in book.author.casefold()
            )
            and (read is None or book.read is read)
            and (min_year is None or book.year >= min_year)
            and (max_year is None or book.year <= max_year)
        ]
