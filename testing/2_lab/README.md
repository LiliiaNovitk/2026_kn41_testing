# Звіт до лабораторної роботи
### Дисципліна: «Тестування ПС та К»
## Тема: Тестування з бібліотекою `pytest`
### Мета роботи: навчитися писати тести у вигляді функцій `pytest`, використовувати параметризацію, fixtures (`scope`, `yield`, `conftest.py`, вбудовані `tmp_path`, `capsys`, `monkeypatch`) та маркери.

Виконала: студентка групи КН-41 Новіткевич Лілія  
Перевірив: Богдан Бугиль

---
### Структура проєкту

```text
2_lab/
├── pyproject.toml       <- залежність pytest, маркери, шлях до src
├── Makefile
├── README.md            <- цей звіт
├── results/             <- збережений вивід pytest
├── src/lab2/
│   ├── figure.py        <- клас Figure з прикладу
│   ├── grades.py        <- журнал оцінок GradeBook (як на парі)
│   └── counter.py       <- простий лічильник для fixtures з yield
└── tests/
    ├── conftest.py      <- спільна fixture grade_book
    ├── test_compare.py  <- однаковий тест на unittest і на pytest
    ├── test_figure.py
    ├── test_fixtures.py
    ├── test_grades.py
    └── test_monkeypatch.py
```

### Встановлення та запуск

`pytest` встановлюється як залежність для розробки (з папки `testing/2_lab`):
```bash
poetry add --group dev pytest
poetry install
```
Або без Poetry:
```bash
pip install pytest
```

Команди запуску:
```bash
poetry run pytest -v                                   # усі тести
poetry run pytest tests/test_figure.py::test_triangle_type -v   # один тест
poetry run pytest -m unit -v                           # тільки з маркером unit
poetry run pytest --collect-only -q                    # список знайдених тестів
poetry run pytest -x --tb=short                        # зупинка після першої помилки
```
Те саме через `Makefile`: `make install`, `make test`, `make unit`, `make collect`.

У `pyproject.toml` додала `pythonpath = ["src"]`, щоб тести бачили пакет `lab2` і без `poetry install`.

---
### Виконання роботи

#### 1. Основи: тест як звичайна функція

Скопіювала клас `Figure` з прикладу ([figure.py](./src/lab2/figure.py)) і залишила властивість `get_angles` з минулої роботи. Тест у `pytest` — це функція, назва якої починається з `test_`, а перевірка робиться звичайним `assert`:
```python
def test_triangle_type():
    assert Figure("трикутник", 4).type == "трикутник"
```
Виняток перевіряється через `pytest.raises`. Параметр `match` додатково перевіряє текст повідомлення:
```python
def test_invalid_length(length):
    with pytest.raises(AssertionError, match="Довжина"):
        Figure("квадрат", length)
```

#### 2. Параметризація для всіх дозволених фігур :star:

```python
@pytest.mark.parametrize("figure_type", Figure.FIGURES)
def test_allowed_figure(figure_type):
    assert Figure(figure_type, 1).type == figure_type
```
Один тест запускається тричі, для кожної фігури. Окремо зробила параметризацію з двома аргументами, щоб перевірити кількість кутів:
```python
@pytest.mark.parametrize(
    ("figure_type", "angles"),
    [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)],
)
def test_angles(figure_type, angles):
    assert Figure(figure_type, 5).get_angles == angles
```
У виводі `-v` pytest показує кирилицю в дужках як `кв...`, бо він екранує не-ASCII символи в назвах тестів. На роботу тестів це не впливає.

#### 3. Fixture з довжиною 10 :star:

Fixture `square` залежить від іншої fixture `length`, pytest сам викликає їх у правильному порядку ([test_figure.py](./tests/test_figure.py)):
```python
@pytest.fixture
def length():
    return 10

@pytest.fixture
def square(length):
    return Figure("квадрат", length)

def test_square_properties(square):
    assert square.type == "квадрат"
    assert square.get_angles == 4
```

#### 4. Неправильні типи та довжини :fire:

Кожне неправильне значення — окремий тест завдяки параметризації:
```python
@pytest.mark.parametrize("figure_type", ["коло", "ромб", "Квадрат", "", " квадрат"])
def test_invalid_figure(figure_type):
    with pytest.raises(AssertionError, match="Невідомий тип фігури"):
        Figure(figure_type, 1)

@pytest.mark.parametrize("length", [0, -1, -100])
def test_invalid_length(length):
    ...
```
Додала `"Квадрат"` з великої літери та `" квадрат"` з пробілом, бо це типові помилки при введенні, і клас їх справді не приймає.

#### 5. Матеріали з пари: журнал оцінок `GradeBook`

На парі писали журнал оцінок з функціями `validate_score`, `calculate_average`, `letter_grade` і класом `GradeBook`. Я зробила свою спрощену версію ([grades.py](./src/lab2/grades.py)) і написала до неї тести ([test_grades.py](./tests/test_grades.py)):
- параметризовані перевірки правильних оцінок, оцінок поза межами 0–100 (`ValueError`) і неправильного типу: рядок, `None`, `True` (`TypeError`);
- `pytest.approx` для дробового середнього;
- граничні значення для літерної оцінки: 90/89, 75/74, 60/59.

```text
$ PYTHONPATH=src python src/lab2/grades.py
Віктор 70.0 C
Лілія 91.5 A
```

Спільна fixture з журналом лежить у [conftest.py](./tests/conftest.py). Її використовують тести з `test_grades.py`, і імпортувати її не потрібно:
```python
@pytest.fixture
def grade_book():
    book = GradeBook()
    book.add_grade("Лілія", 95)
    book.add_grade("Лілія", 85)
    book.add_grade("Віктор", 70)
    return book
```

Метод `save` записує середні бали у файл. Для тесту використала вбудовану fixture `tmp_path`, тому файл створюється у тимчасовій папці, а не в проєкті:
```python
def test_grade_book_save(grade_book, tmp_path):
    path = tmp_path / "grades.txt"
    grade_book.save(path)
    assert path.read_text(encoding="utf-8") == "Віктор;70.0\nЛілія;90.0"
```

#### 6. `scope`, `yield` і вбудовані fixtures

Усе це зібрала в [test_fixtures.py](./tests/test_fixtures.py).

**`scope="module"`** :star:. Щоб побачити, скільки разів створюється fixture, вона додає елемент у список `calls`. Обидва тести бачать `len(calls) == 1`, тобто fixture виконалась один раз на весь файл:
```python
@pytest.fixture(scope="module")
def allowed_figures():
    calls.append(1)
    return Figure.FIGURES

def test_module_fixture_second(allowed_figures):
    assert len(allowed_figures) == 3
    assert len(calls) == 1
```

**`yield`**. Код після `yield` виконується після тесту. Fixture `counter_after_increment` збільшує лічильник, а після тесту зменшує його назад. Тест `test_counter_is_new_for_each_test` показує, що зі `scope="function"` кожен тест отримує новий лічильник зі значенням 0.

**`capsys`** перехоплює `print`, а **`monkeypatch`** тимчасово підміняє функцію або змінну середовища ([test_monkeypatch.py](./tests/test_monkeypatch.py)):
```python
def test_letter_grade_with_monkeypatch(monkeypatch):
    def fake_letter_grade(score):
        return "OK"

    monkeypatch.setattr(grades, "letter_grade", fake_letter_grade)
    assert grades.letter_grade(5) == "OK"

def test_letter_grade_restored():
    assert grades.letter_grade(5) == "F"
```
Другий тест підтверджує, що після завершення першого справжня функція повернулась на місце.

#### 7. Маркер `unit` :star:

Маркер `unit` поставила на два тести: `test_triangle_type` і `test_square_length`. Щоб pytest не видавав попередження, зареєструвала маркери в `pyproject.toml`:
```toml
[tool.pytest.ini_options]
markers = [
    "unit: швидкі юніт-тести",
    "slow: повільні тести"
]
```
Результат ([pytest_unit.txt](./results/pytest_unit.txt)):
```text
$ poetry run pytest -m unit -v
collecting ... collected 57 items / 55 deselected / 2 selected

tests/test_figure.py::test_triangle_type PASSED                          [ 50%]
tests/test_figure.py::test_square_length PASSED                          [100%]

======================= 2 passed, 55 deselected in 0.02s =======================
```

#### 8. Навмисно зламаний тест і `-x --tb=short` :fire:

У `test_square_length` замінила очікуване значення 10 на 5 і запустила ([broken_x.txt](./results/broken_x.txt)):
```text
$ poetry run pytest -x --tb=short
collected 57 items

tests/test_compare.py ....                                               [  7%]
tests/test_figure.py .F

=================================== FAILURES ===================================
______________________________ test_square_length ______________________________
tests/test_figure.py:23: in test_square_length
    assert square.get_figure_length == 5
E   assert 10 == 5
E    +  where 10 = <lab2.figure.Figure object at 0x7f9a03f69f20>.get_figure_length
=========================== short test summary info ============================
FAILED tests/test_figure.py::test_square_length - assert 10 == 5
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
========================= 1 failed, 5 passed in 0.03s ==========================
```
Що тут видно:
- `-x` зупинив запуск на першій помилці: з 57 тестів виконалось лише 6 (5 пройшли, 1 впав), решту pytest навіть не запускав;
- `--tb=short` показав тільки рядок, де впала перевірка, без повного traceback;
- pytest сам розписав `assert`: фактичне значення `10` береться з `get_figure_length`, а очікувалось `5`. У `unittest` для такого повідомлення треба було б викликати `assertEqual`, а тут достатньо звичайного `assert`.

Після перевірки повернула правильне значення.

#### 9. `--collect-only`

Команда показує, які тести pytest знайшов, але не запускає їх ([collect_only.txt](./results/collect_only.txt)). Наприкінці: `57 tests collected`. Так зручно перевіряти, чи правильно названі файли (`test_*.py`) і функції (`test_`).

#### 10. Різниця між `unittest.TestCase` і функцією `pytest`

Для порівняння написала однакові тести двома способами ([test_compare.py](./tests/test_compare.py)):
```python
class TestFigureUnittest(unittest.TestCase):
    def setUp(self):
        self.square = Figure("квадрат", 10)

    def test_length(self):
        self.assertEqual(10, self.square.get_figure_length)


@pytest.fixture
def square():
    return Figure("квадрат", 10)

def test_length(square):
    assert square.get_figure_length == 10
```

| | `unittest` | `pytest` |
|---|---|---|
| Де пишемо тест | метод класу, що наслідує `TestCase` | звичайна функція `test_...` |
| Перевірки | `assertEqual`, `assertTrue`, `assertRaises`... | звичайний `assert`, `pytest.raises` |
| Підготовка даних | `setUp` / `setUpClass` | fixtures, які тест просить аргументом |
| Набори даних | `subTest` у циклі | `@pytest.mark.parametrize`, кожен набір окремий тест |
| Встановлення | входить у Python | окрема бібліотека |

Pytest запускає і тести `unittest` теж: обидва класи з `test_compare.py` пройшли в одному запуску.

#### 11. Підсумковий запуск

```bash
poetry run pytest -v
```
```text
tests/test_compare.py::TestFigureUnittest::test_invalid PASSED           [  1%]
tests/test_compare.py::TestFigureUnittest::test_length PASSED            [  3%]
tests/test_compare.py::test_length PASSED                                [  5%]
tests/test_compare.py::test_invalid PASSED                               [  7%]
tests/test_figure.py::test_triangle_type PASSED                          [  8%]
tests/test_figure.py::test_square_length PASSED                          [ 10%]
...
tests/test_fixtures.py::test_module_fixture_first PASSED                 [ 38%]
tests/test_fixtures.py::test_module_fixture_second PASSED                [ 40%]
...
tests/test_monkeypatch.py::test_letter_grade_restored PASSED             [ 98%]
tests/test_monkeypatch.py::test_env_variable PASSED                      [100%]

============================== 57 passed in 0.07s ==============================
```
Повний вивід у файлі [pytest_v.txt](./results/pytest_v.txt).

---
### Висновок

- **Що зроблено:** переписала тести для `Figure` на `pytest`, додала журнал оцінок з пари і написала 57 тестів з параметризацією, fixtures, `conftest.py`, маркерами та `monkeypatch`.
- **Чи досягнуто мети:** так, усі тести проходять.
- **Нові знання:** fixture просять аргументом, а не викликають; `scope` змінює, як часто fixture створюється; код після `yield` виконується як прибирання; `-x` і `--tb=short` зручні, коли падає багато тестів.
- **Чи вдалося відповісти на всі питання і виконати всі завдання:** так, виконала всі пункти з :star: та :fire:.
- **Складності:** спочатку не зрозуміла, чому тести не бачать пакет `lab2` без `poetry install`. Допомогло `pythonpath = ["src"]` у налаштуваннях pytest.
- **Feedback:** pytest зручніший за `unittest`, тестів виходить менше за обсягом.
- **Suggestions:** додати приклад, як дати параметрам зрозумілі назви через `ids`, бо кирилиця у виводі екранується.

---
