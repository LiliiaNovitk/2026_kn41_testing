import random


def number_type(number: int) -> str:
    if number % 2 == 0:
        return f"Парне значення: {number}"
    return f"Непарне значення: {number}"


def random_number_type() -> str:
    return number_type(random.randint(1, 100))


def choose(my_choice: bool) -> str:
    if my_choice:
        return random_number_type()
    return "Дефолтне значення"
