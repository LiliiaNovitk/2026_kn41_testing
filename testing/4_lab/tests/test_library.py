import pytest

from lab4.library import Book, Library, Student


# юніт-тест: перевіряємо тільки клас Book
def test_new_book_is_available():
    assert Book("Кобзар", "Т. Шевченко").is_available


@pytest.fixture
def book():
    return Book("Кобзар", "Т. Шевченко")


@pytest.fixture
def other_book():
    return Book("Лісова пісня", "Леся Українка")


@pytest.fixture
def library(book, other_book):
    lib = Library()
    lib.add_book(book)
    lib.add_book(other_book)
    yield lib
    lib.books.clear()
    lib.students.clear()


@pytest.fixture
def lilia(library):
    student = Student("Лілія")
    library.register(student)
    return student


@pytest.fixture
def viktor(library):
    student = Student("Віктор")
    library.register(student)
    return student


@pytest.mark.parametrize("name", ["", "   "])
def test_student_without_name(name):
    with pytest.raises(ValueError):
        Student(name)


# інтеграційні тести: Library + Book + Student разом
def test_lend_book_changes_all_objects(library, book, lilia):
    assert library.lend_book(book, lilia) is True

    assert book.taken_by == "Лілія"
    assert book in lilia.books
    assert book not in library.available_books


def test_book_cannot_be_lent_twice(library, book, lilia, viktor):
    library.lend_book(book, lilia)

    assert library.lend_book(book, viktor) is False
    assert book.taken_by == "Лілія"
    assert viktor.books == []


def test_return_and_lend_again(library, book, lilia, viktor):
    library.lend_book(book, lilia)
    assert library.return_book(book, lilia) is True
    assert book in library.available_books

    assert library.lend_book(book, viktor) is True
    assert book.taken_by == "Віктор"


def test_return_book_not_taken(library, book, lilia):
    assert library.return_book(book, lilia) is False


def test_unknown_book(library, lilia):
    assert library.lend_book(Book("Інша", "Автор"), lilia) is False


def test_unregistered_student(library, book):
    assert library.lend_book(book, Student("Марія")) is False
    assert book.is_available


def test_history(library, book, lilia):
    library.lend_book(book, lilia)
    library.return_book(book, lilia)
    library.lend_book(book, lilia)
    assert lilia.history == ["Кобзар", "Кобзар"]


def test_messages(library, book, lilia, viktor, capsys):
    library.lend_book(book, lilia)
    library.lend_book(book, viktor)
    out = capsys.readouterr().out
    assert "Книгу 'Кобзар' видано: Лілія" in out
    assert "Книгу 'Кобзар' вже взяв Лілія" in out
