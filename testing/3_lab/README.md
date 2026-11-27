# Звіт до лабораторної роботи
### Дисципліна: «Тестування ПС та К»
## Тема: Покриття коду (`coverage`, `pytest-cov`)
### Мета роботи: навчитися вимірювати покриття рядків і розгалужень, читати звіт `coverage`, налаштовувати виключення та мінімальний поріг покриття, створювати HTML- і XML-звіти.

Виконала: студентка групи КН-41 Новіткевич Лілія  
Перевірив: Богдан Бугиль

---
### Структура проєкту

```text
3_lab/
├── pyproject.toml       <- залежності та налаштування [tool.coverage]
├── Makefile
├── README.md            <- цей звіт
├── pictures/            <- скріншоти HTML-звіту
├── results/             <- вивід coverage і coverage.xml
├── src/lab3/
│   ├── figure.py        <- Figure з get_angles (кілька гілок) і perimeter
│   └── numbers.py       <- парне/непарне випадкове число (як на парі)
└── tests/
    ├── test_figure.py   <- pytest
    ├── test_numbers.py  <- pytest + monkeypatch для random
    ├── test_no_assert.py
    └── test_unittest.py <- unittest
```

### Встановлення та запуск

```bash
poetry add --group dev coverage pytest pytest-cov
poetry install
```

```bash
poetry run coverage erase
poetry run coverage run -m pytest
poetry run coverage report -m
poetry run coverage html
poetry run coverage xml -o results/coverage.xml
poetry run pytest --cov=lab3 --cov-branch --cov-report=term-missing --cov-fail-under=90 -v
```
Через `Makefile`: `make cov` (pytest), `make cov-unittest` (unittest), `make html`, `make xml`.

---
### Виконання роботи

#### 1. Код для вимірювання

Взяла клас `Figure` з прикладу, де `get_angles` має кілька гілок `if`, і додала метод `perimeter` з ще однією умовою ([figure.py](./src/lab3/figure.py)):
```python
    @property
    def get_angles(self) -> int:
        if self.type in ["квадрат", "прямокутник"]:
            return 4
        if self.type == "трикутник":
            return 3
        return 0
```
На парі розбирали функцію, яка бере випадкове число і каже, парне воно чи ні. Зробила свою версію в [numbers.py](./src/lab3/numbers.py). Щоб тест не залежав від випадковості, у тестах підміняю `random.randint` через `monkeypatch`:
```python
def test_random_number_type(monkeypatch):
    monkeypatch.setattr(random, "randint", lambda a, b: 10)
    assert random_number_type() == "Парне значення: 10"
```

#### 2. Налаштування в `pyproject.toml`

Замість окремого `.coveragerc` налаштування записала в `pyproject.toml`, тоді не треба щоразу писати параметри в командному рядку:
```toml
[tool.coverage.run]
source = ["src"]
branch = true

[tool.coverage.html]
directory = "htmlcov"

[tool.coverage.report]
skip_empty = true
omit = ["*/tests/*", "test_*.py", "*/.venv/*"]
fail_under = 90
```
- `source = ["src"]` означає, що вимірюється тільки мій пакет `src/lab3`;
- `branch = true` вмикає покриття розгалужень;
- `omit` прибирає тести зі звіту. У всіх звітах нижче видно тільки `figure.py` і `numbers.py`, тестових файлів там немає :star:;
- `skip_empty` пропускає порожній `__init__.py` (рядок `1 empty file skipped`).

#### 3. Покриття до і після додавання тестів :star:

Спочатку запустила тільки тест для трикутника ([before.txt](./results/before.txt)):
```text
$ poetry run coverage run -m pytest tests/test_figure.py::test_triangle_angles
$ poetry run coverage report -m
Name                  Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------------------
src/lab3/figure.py       22      8      8      2    53%   13, 16, 19-21, 25-27
src/lab3/numbers.py      11     11      4      0     0%   1-17
-----------------------------------------------------------------
TOTAL                    33     19     12      2    36%

Coverage failure: total of 36 is less than fail-under=90
```
Які рядки пропущені і чому:
- `13` (`return 4`) — не було квадрата чи прямокутника;
- `16` (`return 0`) — запасна гілка для невідомого типу, тест її не викликав;
- `19-21` — метод `perimeter` взагалі не викликався;
- `25-27` — функція `main` не викликалась;
- `BrPart = 2` — на рядках 12 і 14 перевірено тільки одну сторону умови. На HTML-звіті це жовті рядки `12 → 13` і `14 → 16`:

![HTML-звіт до змін](./pictures/html_before.png)

`numbers.py` має 0%, бо тест його навіть не імпортував.

Потім додала тести для квадрата, прямокутника, запасної гілки (`figure.type = "коло"` після створення), периметра, `main` (через `capsys`) і для `numbers.py`. Результат ([after_pytest.txt](./results/after_pytest.txt)):
```text
$ poetry run coverage run -m pytest
21 passed in 0.04s
$ poetry run coverage report -m
Name                  Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------------------
src/lab3/figure.py       22      0      8      0   100%
src/lab3/numbers.py      11      0      4      0   100%
-----------------------------------------------------------------
TOTAL                    33      0     12      0   100%
```

#### 4. Окремі запуски `unittest` і `pytest`

Між запусками роблю `coverage erase`, щоб дані не змішувались. Unittest-тести перевіряють тільки кути та неправильну довжину ([unittest.txt](./results/unittest.txt)):
```text
$ poetry run coverage erase
$ PYTHONPATH=src poetry run coverage run -m unittest discover -s tests -t . -v
...
Ran 4 tests in 0.001s
OK
$ poetry run coverage report -m
Name                  Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------------------
src/lab3/figure.py       22      7      8      1    60%   16, 19-21, 25-27
src/lab3/numbers.py      11      7      4      0    27%   5-7, 11, 15-17
-----------------------------------------------------------------
TOTAL                    33     14     12      1    49%
```
Набір `pytest` дав 100%, а `unittest` 49%. `numbers.py` тут має 27%, хоча unittest-тести його не перевіряють: `unittest discover` імпортує всі файли `test_*.py`, зокрема `test_numbers.py`, і під час імпорту виконуються рядки з `import` і `def`. Тіла функцій при цьому не виконувались.

#### 5. Різниця між покриттям рядків і розгалужень

- **Line coverage** — чи виконався рядок хоча б раз.
- **Branch coverage** — чи тести пройшли обидва напрямки кожної умови.

Приклад з мого звіту: у запуску з одним трикутником рядок 14 `if self.type == "трикутник":` виконався, тобто за рядками він покритий. Але умова була тільки істинною, перехід `14 → 16` (коли це не трикутник) не перевірявся, тому `BrPart = 1` для цього рядка. Без `branch = true` цю дірку не було б видно.

#### 6. `pragma: no cover` :star:

Точку входу позначила так:
```python
if __name__ == "__main__":  # pragma: no cover
    main()
```
Для порівняння прибрала позначку і перезапустила ([without_pragma.txt](./results/without_pragma.txt)):
```text
Name                  Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------------------
src/lab3/figure.py       24      1     10      1    94%   31
src/lab3/numbers.py      11      0      4      0   100%
-----------------------------------------------------------------
TOTAL                    35      1     14      1    96%
```
Без позначки з'являються 2 нові оператори і одна гілка, а рядок `31` (`main()`) пропущений, бо під час тестів файл імпортується і `__name__` не дорівнює `"__main__"`.

Чому це виключення коректне :fire:: рядок `31` лише викликає `main()`, коли файл запускають напряму. Сама функція `main` не виключена і перевіряється тестом `test_main` через `capsys`. Тобто вся логіка залишилась у звіті, прибрано тільки запуск скрипта, який у тестах виконатись не може. На HTML-звіті ці рядки сірі (`2 excluded`).

`pragma` на інші рядки я не ставила: запасну гілку `return 0` можна протестувати, тому для неї написала тест, а не виключення.

#### 7. Мінімальний поріг покриття :fire:

Поріг 90% задала через `fail_under = 90` у `pyproject.toml` і перевірила через `pytest-cov` ([pytest_cov.txt](./results/pytest_cov.txt)):
```text
$ poetry run pytest --cov=lab3 --cov-branch --cov-report=term-missing --cov-fail-under=90 -v
...
Name                  Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------------------
src/lab3/figure.py       22      0      8      0   100%
src/lab3/numbers.py      11      0      4      0   100%
-----------------------------------------------------------------
TOTAL                    33      0     12      0   100%

Required test coverage of 90% reached. Total coverage: 100.00%
============================== 21 passed in 0.11s ==============================
```
Якщо запустити тільки `test_unittest.py`, тести проходять, але команда завершується помилкою ([fail_under.txt](./results/fail_under.txt)):
```text
FAIL Required test coverage of 90% not reached. Total coverage: 40.00%
============================== 4 passed in 0.05s ===============================
$ echo $?
1
```
Код виходу `1` важливий для CI: GitHub Actions позначить такий крок червоним. Цю перевірку я додала у workflow в лабораторній з GitHub Actions ([5_lab](../5_lab/README.md)).

#### 8. HTML- і XML-звіти :star:

```bash
poetry run coverage html                       # створює htmlcov/index.html
poetry run coverage xml -o results/coverage.xml
```
HTML-звіт після всіх тестів:

![HTML-звіт](./pictures/html_index.png)

- **HTML** призначений для людини: відкриваєш у браузері і бачиш код, де непокриті рядки червоні, а частково покриті умови жовті. Ним я користувалась, щоб зрозуміти, яких тестів бракує.
- **XML** ([coverage.xml](./results/coverage.xml)) призначений для програм: CI-системи та сервіси на кшталт Codecov читають з нього відсотки (`line-rate="1"`, `branch-rate="1"`) і будують графіки та баджі.

Папку `htmlcov/` і файл `.coverage` додала в `.gitignore`, як радить завдання, тому в репозиторії є тільки скріншоти.

#### 9. Чого coverage не доводить

У [test_no_assert.py](./tests/test_no_assert.py) є два тести:
```python
def test_angles_without_assert():
    for name in Figure.FIGURES:
        Figure(name, 1).get_angles


def test_angles_with_assert():
    assert Figure("квадрат", 1).get_angles == 4
    assert Figure("прямокутник", 1).get_angles == 4
    assert Figure("трикутник", 1).get_angles == 3
```
Тест без `assert` сам по собі дає для `figure.py` 60%, стільки ж, скільки 4 тести `unittest` ([no_assert.txt](./results/no_assert.txt)):
```text
src/lab3/figure.py      22      7      8      1    60%   16, 19-21, 25-27
```
Потім я навмисно зламала код: для трикутника замінила `return 3` на `return 4`. Тест без `assert` все одно пройшов, а тест з перевіркою впав ([no_assert_bug.txt](./results/no_assert_bug.txt)):
```text
tests/test_no_assert.py::test_angles_without_assert PASSED               [ 50%]
tests/test_no_assert.py::test_angles_with_assert FAILED                  [100%]
E   AssertionError: assert 4 == 3
```
Висновок: coverage показує тільки, що рядок виконався, а не те, що результат правильний. 100% line coverage не означає, що помилок немає: тест може не перевіряти значення, а ще можуть бути вхідні дані, про які я не подумала. Після перевірки повернула правильний код.

---
### Висновок

- **Що зроблено:** виміряла покриття для `Figure` і функції з випадковим числом, підняла його з 36% до 100%, порівняла набори `unittest` і `pytest`, налаштувала `pyproject.toml`, поріг 90%, HTML- і XML-звіти.
- **Чи досягнуто мети:** так.
- **Нові знання:** різниця між line і branch coverage, навіщо `coverage erase`, як читати `BrPart` і `Missing`, коли доречно `pragma: no cover`.
- **Чи вдалося відповісти на всі питання і виконати всі завдання:** так, усі пункти з :star: та :fire:, перевірку в CI зроблено в роботі з GitHub Actions.
- **Складності:** спочатку не зрозуміла, чому `unittest discover` показує частину покриття для `numbers.py`, хоча тестів на нього в unittest немає. Причина в імпорті файлів з тестами.
- **Feedback:** HTML-звіт дуже наочний, одразу видно, що ще не перевірено.
- **Suggestions:** додати в приклад файл з випадковими числами, щоб показати, як фіксувати `random` у тестах.

---
