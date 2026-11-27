# Звіт до лабораторної роботи
### Дисципліна: «Тестування ПС та К»
## Тема: Загальне тестування та юніт-тести (`unittest`)
### Мета роботи: навчитися перевіряти дані за допомогою `assert` і `raise`, писати юніт-тести з модулем `unittest`, використовувати `setUp`/`tearDown`, `subTest` і `unittest.mock`.

Виконала: студентка групи КН-41 Новіткевич Лілія  
Перевірив: Богдан Бугиль

---
### Структура проєкту

```text
1_lab/
├── pyproject.toml
├── Makefile
├── README.md            <- цей звіт
├── results/             <- збережений вивід тестів
│   ├── before_fix.txt
│   └── after_fix.txt
├── src/lab1/
│   ├── figure.py        <- клас Figure з прикладу
│   ├── functions.py     <- функції для завдань
│   └── lecture.py       <- код, який робили на парі
└── tests/
    ├── test_figure.py
    ├── test_functions.py
    └── test_lecture.py
```

### Команди запуску

Встановлення проєкту через Poetry (з папки `testing/1_lab`):
```bash
poetry install
```

Запуск усіх тестів:
```bash
poetry run python -m unittest -v
```

Запуск одного файлу з тестами:
```bash
poetry run python -m unittest tests.test_functions -v
poetry run python tests/test_figure.py
```

Через `Makefile` (як у загальному описі роботи 07):
```bash
make install
make test        # усі тести
make functions   # тільки tests/test_functions.py
make figure      # тільки tests/test_figure.py
make lecture     # тільки tests/test_lecture.py
make clean
```

Без Poetry теж працює:
```bash
PYTHONPATH=src python -m unittest -v
```

---
### Виконання роботи

#### 1. Перевірка даних (`assert` і `raise ValueError`)

Спочатку перевірила, як працює `assert`. Якщо умова хибна, програма зупиняється з `AssertionError`:
```python
number = -1
assert number > 0, "Число має бути більшим за нуль!"
```
```text
AssertionError: Число має бути більшим за нуль!
```

Потім зробила свою перевірку введеного числа ([functions.py](./src/lab1/functions.py)). Функція приймає рядок і пропускає тільки ціле число від 1 до 100, інакше викликає `ValueError`:
```python
def check_number(value: str) -> int:
    if not value.strip().lstrip("-").isdigit():
        raise ValueError("Потрібно ввести ціле число")
    number = int(value)
    if number < 1 or number > 100:
        raise ValueError("Число має бути від 1 до 100")
    return number
```

Результат для правильного й неправильного введення (`python src/lab1/functions.py`):
```text
42 -> 42
0 -> помилка: Число має бути від 1 до 100
abc -> помилка: Потрібно ввести ціле число
```
Тобто правильне число функція повертає як `int`, а для неправильного показує зрозуміле повідомлення. Різниця між ними така: `assert` я використовую як внутрішню перевірку в коді, а `raise ValueError` краще, коли треба сказати, що функції передали неправильний аргумент.

#### 2. Тестування функцій

Для кожної функції написала окремий клас, який наслідує `unittest.TestCase` ([test_functions.py](./tests/test_functions.py)). Перевіряла звичайні, порожні та граничні значення:

- `count_symbols` — `"abc"` дає 3, порожній рядок дає 0, пробіл дає 1;
- `divide` — звичайне ділення та `ZeroDivisionError` при діленні на нуль;
- `check_number` — граничні значення 1 і 100 проходять, а `0`, `101`, `-5`, `abc`, порожній рядок і `3.5` дають `ValueError`;
- `create_name` — порожнє ім'я дає `ValueError`.

```python
class TestDivide(unittest.TestCase):
    def test_divide(self):
        self.assertEqual(5, divide(10, 2))
        self.assertAlmostEqual(0.333, divide(1, 3), places=3)

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            divide(5, 0)
```

#### 3. Функція підрахунку голосних (тест, який спочатку не пройшов)

Написала функцію `count_vowels` і 6 тестів до неї: англійське слово, великі літери, слово без голосних, порожній рядок, рядок з цифрами та рядок з українськими літерами.

Перша версія функції була така:
```python
def count_vowels(text: str) -> int:
    vowels = "aeiou"
    count = 0
    for letter in text:
        if letter in vowels:
            count += 1
    return count
```

Два тести не пройшли ([before_fix.txt](./results/before_fix.txt)):
```text
test_ukrainian (tests.test_functions.TestCountVowels.test_ukrainian) ... FAIL
test_upper_case (tests.test_functions.TestCountVowels.test_upper_case) ... FAIL

FAIL: test_ukrainian (tests.test_functions.TestCountVowels.test_ukrainian)
    self.assertEqual(3, count_vowels("Лілія"))
AssertionError: 3 != 0

FAIL: test_upper_case (tests.test_functions.TestCountVowels.test_upper_case)
    self.assertEqual(2, count_vowels("HELLO"))
AssertionError: 2 != 0

Ran 15 tests in 0.002s
FAILED (failures=2)
```

Причина: у списку голосних були тільки малі англійські літери, тому `HELLO` і `Лілія` давали 0. Виправила так: додала українські голосні та перед перевіркою перевела рядок у нижній регістр:
```python
    vowels = "aeiouаеєиіїоуюя"
    count = 0
    for letter in text.lower():
```

Після виправлення всі тести цього файлу пройшли:
```text
test_ukrainian (tests.test_functions.TestCountVowels.test_ukrainian) ... ok
test_upper_case (tests.test_functions.TestCountVowels.test_upper_case) ... ok
...
Ran 15 tests in 0.001s
OK
```

#### 4. Перший приклад: клас `Figure`

Запустила тести з папки прикладу в репозиторії `it_college`:
```bash
cd example/testing/01_general_and_unittest
python test.py
python -m unittest -v
```
```text
test_figure_length (__main__.TestFigure.test_figure_length) ... ok
test_figure_type (__main__.TestFigure.test_figure_type) ... ok
test_invalid_figure (__main__.TestFigure.test_invalid_figure) ... ok
test_invalid_length (__main__.TestFigure.test_invalid_length) ... ok
Ran 4 tests in 0.000s
OK
```
У поточній версії прикладу тест довжини вже розкоментований і проходить, `get_figure_length` повертає `self.length`, тому виправляти там не було чого.

Скопіювала клас у свій проєкт ([figure.py](./src/lab1/figure.py)), створила кілька фігур і перевірила властивості вручну:
```text
квадрат 5 4
прямокутник 7 4
трикутник 3 3
```

Додала властивість `get_angles` (квадрат і прямокутник мають 4 кути, трикутник 3):
```python
    ANGLES = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}

    @property
    def get_angles(self) -> int:
        return self.ANGLES[self.type]
```

У [test_figure.py](./tests/test_figure.py) є тести для кутів усіх трьох фігур, а також для нульової довжини, від'ємної довжини та невідомого типу фігури (`коло`, `ромб`, порожній рядок). У всіх цих випадках очікується `AssertionError`, бо перевірки в `__init__` зроблені через `assert`.

#### 5. Життєвий цикл тесту

У `TestFigure` використала всі чотири методи:
- `setUpClass` — один раз створює словник з кількістю кутів;
- `setUp` — перед кожним тестом створює новий квадрат, тому тести не впливають один на одного;
- `tearDown` — видаляє об'єкт після тесту;
- `tearDownClass` — видаляє словник наприкінці.

У виводі видно, що `setUpClass` і `tearDownClass` виконались лише по одному разу, на початку і в кінці класу:
```text
=== setUpClass: починаємо тести Figure ===
test_all_figures_subtest (tests.test_figure.TestFigure.test_all_figures_subtest) ... ok
...
test_zero_length (tests.test_figure.TestFigure.test_zero_length) ... ok
=== tearDownClass: тести Figure завершено ===
```

#### 6. `subTest` і `mock`

**subTest.** Тест перебирає всі типи фігур з `Figure.FIGURES`:
```python
def test_all_figures_subtest(self):
    for figure_type in Figure.FIGURES:
        with self.subTest(figure_type=figure_type):
            f = Figure(figure_type, 10)
            self.assertEqual(figure_type, f.get_figure_type)
            self.assertEqual(10, f.get_figure_length)
            self.assertEqual(self.angles[figure_type], f.get_angles)
```
Навіщо це потрібно: без `subTest` тест зупинився б на першій фігурі з помилкою, і не було б видно, що з іншими. З `subTest` перевіряються всі значення, а у звіті про помилку пишеться, на якому саме наборі вона сталася (наприклад `(figure_type='трикутник')`). Так само зробила для неправильних значень у `check_number` та для від'ємних довжин.

**mock.** Функція `ask_age` питає вік через `input()`. Щоб тест не чекав, поки хтось введе число з клавіатури, я підмінила `input` через `patch`:
```python
@patch("builtins.input", return_value="19")
def test_correct_age(self, mock_input):
    self.assertEqual(19, ask_age())
    mock_input.assert_called_once()

@patch("builtins.input", return_value="дев'ятнадцять")
def test_wrong_age(self, mock_input):
    self.assertEqual(-1, ask_age())
```
Тут `input` повертає заготовлене значення, а `assert_called_once()` перевіряє, що функція справді один раз запитала дані. Свою логіку (перетворення рядка на число) я не підмінювала, підмінено тільки введення користувача.

#### 7. Матеріали з пари

Проєкт оформила як окремий Poetry-проєкт, як написано в [загальному описі роботи 07](https://github.com/BobasB/it_college/tree/main/notes/07_testing): `pyproject.toml` з пакетом у `src`, запуск через `poetry run` і `Makefile` з іменованими командами (у `Makefile` відступи зроблені табуляцією). Зовнішніх бібліотек ця частина не потребує, бо `unittest` входить у стандартну бібліотеку Python, тому `pytest` і `coverage` я поки не додавала, вони будуть у наступних частинах.

Також повторила те, що робили на занятті ([lecture.py](./src/lab1/lecture.py), [test_lecture.py](./tests/test_lecture.py)):
- функція `celsius_to_fahrenheit` перевірена трьома способами: звичайним `assert`, методами `unittest` (`assertEqual`, `assertIsInstance`, `assertAlmostEqual`) і через `subTest`. `assertAlmostEqual` потрібен для `36.6`, бо результат з дробовими числами виходить не рівно `97.88`;
- клас `Counter` з методами `increment`, `get_value`, `set_value`: набори правильних і від'ємних значень задаються один раз у `setUpClass`, а новий об'єкт створюється в `setUp`.

#### 8. Підсумковий запуск усіх тестів

```bash
poetry run python -m unittest -v
```
```text
...
test_set_negative_value (tests.test_lecture.TestCounter.test_set_negative_value) ... ok
test_set_value (tests.test_lecture.TestCounter.test_set_value) ... ok
test_with_assert (tests.test_lecture.TestTemperature.test_with_assert) ... ok
test_with_subtest (tests.test_lecture.TestTemperature.test_with_subtest) ... ok
test_with_unittest_methods (tests.test_lecture.TestTemperature.test_with_unittest_methods) ... ok

----------------------------------------------------------------------
Ran 30 tests in 0.003s

OK
```
Повний вивід є у файлі [after_fix.txt](./results/after_fix.txt).

---
### Висновок

- **Що зроблено:** написала власну перевірку введеного числа, функції для підрахунку символів, ділення та голосних, доповнила клас `Figure` методом `get_angles` і написала до всього 30 тестів на `unittest`.
- **Чи досягнуто мети:** так, усі тести проходять.
- **Нові знання:** зрозуміла різницю між `assert` і `raise ValueError`, як перевіряти винятки через `assertRaises`, коли спрацьовують `setUp`/`setUpClass`, чим зручний `subTest` і як підмінити `input()` через `patch`.
- **Чи вдалося відповісти на всі питання і виконати всі завдання:** так, виконала всі пункти з :star: та :fire:.
- **Складності:** тести для `count_vowels` спочатку падали на великих і українських літерах. Саме тест показав, що я забула про регістр і кирилицю.
- **Feedback:** формат зручний, бо одразу видно, що код працює.
- **Suggestions:** було б добре мати приклад, як виглядає вивід тесту, коли падає один з `subTest`.

---
