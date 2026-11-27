def check_number(value: str) -> int:
    """Перевіряє, що введено ціле число від 1 до 100."""
    if not value.strip().lstrip("-").isdigit():
        raise ValueError("Потрібно ввести ціле число")
    number = int(value)
    if number < 1 or number > 100:
        raise ValueError("Число має бути від 1 до 100")
    return number


def create_name(name: str) -> str:
    if not name:
        raise ValueError("Ім'я не може бути порожнім")
    return name


def count_symbols(text: str) -> int:
    return len(text)


def divide(a: float, b: float) -> float:
    return a / b


def count_vowels(text: str) -> int:
    vowels = "aeiouаеєиіїоуюя"
    count = 0
    for letter in text.lower():
        if letter in vowels:
            count += 1
    return count


def ask_age() -> int:
    """Питає вік у користувача і повертає його як число."""
    age = input("Введіть ваш вік: ")
    if not age.isdigit():
        return -1
    return int(age)


if __name__ == "__main__":
    for value in ["42", "0", "abc"]:
        try:
            print(value, "->", check_number(value))
        except ValueError as e:
            print(value, "-> помилка:", e)
