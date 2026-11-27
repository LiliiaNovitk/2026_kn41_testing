import os

import lab2.grades as grades


def test_letter_grade_real():
    assert grades.letter_grade(95) == "A"


def test_letter_grade_with_monkeypatch(monkeypatch):
    def fake_letter_grade(score):
        return "OK"

    monkeypatch.setattr(grades, "letter_grade", fake_letter_grade)
    assert grades.letter_grade(5) == "OK"


def test_letter_grade_restored():
    # після попереднього тесту справжня функція повернулась
    assert grades.letter_grade(5) == "F"


def test_env_variable(monkeypatch):
    monkeypatch.setenv("GROUP", "КН-41")
    assert os.environ["GROUP"] == "КН-41"
