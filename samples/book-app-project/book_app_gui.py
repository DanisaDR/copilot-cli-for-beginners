import tkinter as tk
from tkinter import ttk
from typing import Optional

from books import Book, BookCollection


class BookBrowser:
    def __init__(self, root: tk.Tk, collection: BookCollection) -> None:
        self.root = root
        self.collection = collection
        self.search_var = tk.StringVar()
        self.read_var = tk.StringVar(value="All")
        self.min_year_var = tk.StringVar()
        self.max_year_var = tk.StringVar()
        self.status_var = tk.StringVar()

        self.root.title("Book Collection")
        self.root.minsize(650, 400)
        self._create_widgets()
        self.search_var.trace_add("write", self.refresh_books)
        self.refresh_books()

    def _create_widgets(self) -> None:
        controls = ttk.Frame(self.root, padding=12)
        controls.pack(fill="x")

        ttk.Label(controls, text="Search title or author:").grid(
            row=0, column=0, sticky="w"
        )
        search_entry = ttk.Entry(controls, textvariable=self.search_var, width=30)
        search_entry.grid(row=1, column=0, padx=(0, 12), sticky="ew")

        ttk.Label(controls, text="Reading status:").grid(
            row=0, column=1, sticky="w"
        )
        read_filter = ttk.Combobox(
            controls,
            textvariable=self.read_var,
            values=("All", "Read", "Unread"),
            state="readonly",
            width=10,
        )
        read_filter.grid(row=1, column=1, padx=(0, 12), sticky="ew")
        read_filter.bind("<<ComboboxSelected>>", self.refresh_books)

        ttk.Label(controls, text="Year range:").grid(
            row=0, column=2, sticky="w"
        )
        year_range = ttk.Frame(controls)
        year_range.grid(row=1, column=2, sticky="ew")
        ttk.Entry(year_range, textvariable=self.min_year_var, width=8).pack(
            side="left"
        )
        ttk.Label(year_range, text=" to ").pack(side="left")
        ttk.Entry(year_range, textvariable=self.max_year_var, width=8).pack(
            side="left"
        )
        ttk.Button(
            controls, text="Apply", command=self.refresh_books
        ).grid(row=1, column=3, padx=(8, 0))
        controls.columnconfigure(0, weight=1)

        table_frame = ttk.Frame(self.root, padding=(12, 0, 12, 8))
        table_frame.pack(fill="both", expand=True)
        columns = ("title", "author", "year", "status")
        self.book_table = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        self.book_table.heading("title", text="Title")
        self.book_table.heading("author", text="Author")
        self.book_table.heading("year", text="Year")
        self.book_table.heading("status", text="Status")
        self.book_table.column("title", width=220)
        self.book_table.column("author", width=180)
        self.book_table.column("year", width=70, anchor="center")
        self.book_table.column("status", width=90, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.book_table.yview
        )
        self.book_table.configure(yscrollcommand=scrollbar.set)
        self.book_table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        ttk.Label(
            self.root, textvariable=self.status_var, padding=(12, 0, 12, 12)
        ).pack(anchor="w")

    def _get_year(self, value: str, label: str) -> Optional[int]:
        if not value.strip():
            return None
        try:
            return int(value)
        except ValueError as error:
            raise ValueError(f"{label} must be a whole number.") from error

    def refresh_books(self, *_args: object) -> None:
        try:
            min_year = self._get_year(self.min_year_var.get(), "Minimum year")
            max_year = self._get_year(self.max_year_var.get(), "Maximum year")
            read_filter = {
                "All": None,
                "Read": True,
                "Unread": False,
            }[self.read_var.get()]
            books = self.collection.filter_books(
                query=self.search_var.get(),
                read=read_filter,
                min_year=min_year,
                max_year=max_year,
            )
        except ValueError as error:
            self.status_var.set(str(error))
            return

        for item in self.book_table.get_children():
            self.book_table.delete(item)
        for book in books:
            self.book_table.insert("", "end", values=self._book_values(book))
        self.status_var.set(f"{len(books)} book(s) found.")

    @staticmethod
    def _book_values(book: Book) -> tuple[str, str, int, str]:
        return (
            book.title,
            book.author,
            book.year,
            "Read" if book.read else "Unread",
        )


def main() -> None:
    root = tk.Tk()
    BookBrowser(root, BookCollection())
    root.mainloop()


if __name__ == "__main__":
    main()
