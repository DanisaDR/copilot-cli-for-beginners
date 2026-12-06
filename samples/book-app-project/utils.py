def print_menu() -> None:
    print("\n📚 Book Collection App")
    print("1. Add a book")
    print("2. List books")
    print("3. Mark book as read")
    print("4. Remove a book")
    print("5. Exit")


def get_user_choice() -> str:
    while True:
        choice = input("Choose an option (1-5): ").strip()

        if not choice:
            print("Invalid choice. Please enter a number from 1 to 5.")
            continue

        if not choice.isdigit() or int(choice) not in range(1, 6):
            print("Invalid choice. Please enter a number from 1 to 5.")
            continue

        return choice


def get_book_details() -> tuple[str, str, int]:
    """Solicita al usuario los datos necesarios para registrar un libro.

    Parameters:
        Esta función no recibe parámetros.

    Returns:
        tuple[str, str, int]: Una tupla con el título del libro, el autor
        y el año de publicación. Si el año no puede convertirse a entero,
        se devuelve el valor predeterminado ``0``.

    Ejemplo:
        ``title, author, year = get_book_details()``
    """
    title = input("Enter book title: ").strip()
    author = input("Enter author: ").strip()

    year_input = input("Enter publication year: ").strip()
    try:
        year = int(year_input)
    except ValueError:
        print("Invalid year. Defaulting to 0.")
        year = 0

    return title, author, year


def print_books(books: list) -> None:
    if not books:
        print("No books in your collection.")
        return

    print("\nYour Books:")
    for index, book in enumerate(books, start=1):
        status = "✅ Read" if book.read else "📖 Unread"
        print(f"{index}. {book.title} by {book.author} ({book.year}) - {status}")
