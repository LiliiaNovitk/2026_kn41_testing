import random

import pytest

from lab3.numbers import number_type, random_number_type, choose


@pytest.mark.parametrize(("number", "text"), [(2, "Парне значення: 2"), (7, "Непарне значення: 7")])
def test_number_type(number, text):
    assert number_type(number) == text


def test_random_number_type(monkeypatch):
    # фіксую "випадкове" число, щоб результат був однаковим
    monkeypatch.setattr(random, "randint", lambda a, b: 10)
    assert random_number_type() == "Парне значення: 10"


def test_choose_true(monkeypatch):
    monkeypatch.setattr(random, "randint", lambda a, b: 3)
    assert choose(True) == "Непарне значення: 3"


def test_choose_false():
    assert choose(False) == "Дефолтне значення"
