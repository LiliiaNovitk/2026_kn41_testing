class Book:
    def __init__(self, title: str, author: str) -> None:
        self.title = title
        self.author = author
        self.taken_by = None

    @property
    def is_available(self) -> bool:
        return self.taken_by is None


class Student:
    def __init__(self, name: str) -> None:
        if not name or not name.strip():
            raise ValueError("Ім'я студента не може бути порожнім")
        self.name = name.strip()
        self.books: list[Book] = []
        self.history: list[str] = []

    def take_book(self, book: Book) -> None:
        book.taken_by = self.name
        self.books.append(book)
        self.history.append(book.title)

    def give_back(self, book: Book) -> None:
        book.taken_by = None
        self.books.remove(book)


class Library:
    def __init__(self) -> None:
        self.books: list[Book] = []
        self.students: list[Student] = []

    def add_book(self, book: Book) -> None:
        self.books.append(book)

    def register(self, student: Student) -> None:
        self.students.append(student)

    @property
    def available_books(self) -> list[Book]:
        return [book for book in self.books if book.is_available]

    def lend_book(self, book: Book, student: Student) -> bool:
        if book not in self.books:
            print(f"Такої книги немає: {book.title}")
            return False
        if student not in self.students:
            print(f"Студент {student.name} не зареєстрований")
            return False
        if not book.is_available:
            print(f"Книгу '{book.title}' вже взяв {book.taken_by}")
            return False
        student.take_book(book)
        print(f"Книгу '{book.title}' видано: {student.name}")
        return True

    def return_book(self, book: Book, student: Student) -> bool:
        if book not in student.books:
            return False
        student.give_back(book)
        return True
