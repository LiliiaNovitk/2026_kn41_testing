# Звіт до лабораторної роботи
### Дисципліна: «Тестування ПС та К»
## Тема: Інтеграційне тестування
### Мета роботи: навчитися перевіряти спільну роботу кількох частин програми (HTTP-маршрути Flask, база SQLite, JSON-файл, кілька класів), використовуючи тимчасові ресурси замість робочих даних.

Виконала: студентка групи КН-41 Новіткевич Лілія  
Перевірив: Богдан Бугиль

---
### Структура проєкту

```text
4_lab/
├── pyproject.toml          <- flask у залежностях, pytest у dev
├── Makefile
├── README.md               <- цей звіт
├── results/                <- вивід pytest і ручна перевірка через curl
├── src/lab4/
│   ├── app.py              <- Flask-застосунок із завданнями (SQLite + JSON)
│   ├── library.py          <- Book, Student, Library (як на парі)
│   └── library_db.py       <- студенти бібліотеки в SQLite (як на парі)
└── tests/
    ├── test_app.py
    ├── test_library.py
    └── test_library_db.py
```

### Встановлення та запуск

```bash
poetry add flask
poetry add --group dev pytest
poetry install
```
Або без Poetry: `pip install flask pytest`.

```bash
poetry run pytest -v
poetry run pytest tests/test_app.py::test_create_task -v
make app        # тільки тести Flask-застосунку
make library    # тільки бібліотека
make db         # тільки бібліотека з SQLite
make run        # запуск сервера http://127.0.0.1:5000
```

---
### Виконання роботи

#### 1. Застосунок із завданнями

За основу взяла приклад з `example/testing/04_integration_testing` ([app.py](./src/lab4/app.py)). Користувач надсилає `POST /tasks`, застосунок записує завдання в SQLite і після цього експортує всі завдання в JSON-файл. Що я змінила:
- винесла читання всіх завдань у функцію `get_all_tasks`, бо воно повторювалось у двох місцях;
- додала `load_tasks`, яка читає JSON-файл і для пошкодженого файла видає зрозумілу помилку `ValueError`;
- додала маршрут `DELETE /tasks/<int:task_id>` (завдання :fire:). Якщо такого id немає, повертається `404`;
- `ensure_ascii=False` у `json.dumps` і `app.json.ensure_ascii = False`, бо без цього українські назви у файлі та у відповіді виглядали як `Зр...`.

```python
@app.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cursor.rowcount
    if deleted == 0:
        return jsonify({"error": "Завдання не знайдено"}), 404
    export_tasks(db_path, export_path)
    return jsonify({"deleted": task_id}), 200
```

#### 2. Тимчасові ресурси для тестів

Тести не чіпають справжню базу. Fixture створює базу і JSON-файл у `tmp_path`, тому кожен тест отримує свою порожню базу ([test_app.py](./tests/test_app.py)):
```python
@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path
```
`app.test_client()` надсилає запити до Flask без запуску справжнього сервера. Щоб не повторювати код, зробила дві допоміжні функції `read_db` і `read_json`, які читають фактичний вміст бази та файла.

#### 3. Тести HTTP + SQLite + JSON

Головний тест перевіряє всі три компоненти одразу:
```python
def test_create_task(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    assert read_db(db_path) == [(1, "Вивчити pytest")]
    assert read_json(export_path) == [{"id": 1, "title": "Вивчити pytest"}]
```

Які компоненти взаємодіють у кожному тесті:

| Тест | Що перевіряє | Компоненти |
|---|---|---|
| `test_create_task` | статус `201`, відповідь, запис у таблиці, вміст JSON | HTTP → Flask → SQLite → JSON-файл |
| `test_get_tasks` | статус `200`, порядок у відповіді | HTTP → Flask → SQLite |
| `test_get_tasks_empty` | порожня база дає `[]` | HTTP → Flask → SQLite |
| `test_two_tasks_order_in_db` :star: | id і порядок двох записів у таблиці | HTTP → Flask → SQLite |
| `test_create_task_requires_title` :star: | `400` для `{}`, порожнього title, пробілів, іншого поля; база порожня, файла немає | HTTP → Flask, SQLite і файл не змінились |
| `test_create_task_not_json` | `400` для звичайного тексту замість JSON | HTTP → Flask |
| `test_delete_task` :fire: | `200`, запис зник з таблиці, з JSON і з `GET /tasks` | HTTP → Flask → SQLite → JSON-файл |
| `test_delete_unknown_task` | `404`, база і файл не змінились | HTTP → Flask → SQLite |
| `test_export_empty_list` :star: | експорт порожньої таблиці дає `[]` | SQLite → JSON-файл |
| `test_load_corrupted_json` :star: | пошкоджений файл дає `ValueError` | файлова система → JSON |
| `test_export_and_load` | що записав застосунок, те й читається з файла | HTTP → Flask → SQLite → JSON → `load_tasks` |

Тест POST без `title` параметризований на 4 варіанти тіла запиту. Окрім статусу, він перевіряє, що в базі нічого не з'явилось і файл навіть не створився:
```python
@pytest.mark.parametrize("body", [{}, {"title": ""}, {"title": "   "}, {"name": "Без title"}])
def test_create_task_requires_title(resources, body):
    client, db_path, export_path = resources

    response = client.post("/tasks", json=body)

    assert response.status_code == 400
    assert "title" in response.get_json()["error"]
    assert read_db(db_path) == []
    assert not export_path.exists()
```

Тест видалення перевіряє запис і в базі, і у файлі, і через `GET`:
```python
def test_delete_task(resources):
    client, db_path, export_path = resources
    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})

    response = client.delete("/tasks/1")

    assert response.status_code == 200
    assert read_db(db_path) == [(2, "Друге")]
    assert read_json(export_path) == [{"id": 2, "title": "Друге"}]
    assert client.get("/tasks").get_json() == [{"id": 2, "title": "Друге"}]
```

Пошкоджений JSON: записую у файл обрізаний рядок `[{"id": 1, "title": ` і чекаю `ValueError`:
```python
def test_load_corrupted_json(tmp_path):
    export_path = tmp_path / "tasks.json"
    export_path.write_text('[{"id": 1, "title": ', encoding="utf-8")

    with pytest.raises(ValueError, match="пошкоджений"):
        load_tasks(export_path)
```

#### 4. Ручна перевірка через справжній сервер

Крім тестів, запустила сервер (`make run`) і відправила ті самі запити через `curl` ([manual_curl.txt](./results/manual_curl.txt)):
```text
$ curl -s -X POST localhost:5000/tasks -H 'Content-Type: application/json' -d '{"title": "Зробити звіт"}'
{ "id": 1, "title": "Зробити звіт"}  -> HTTP 201
$ curl -s -X POST localhost:5000/tasks -H 'Content-Type: application/json' -d '{}'
{ "error": "Поле title є обов'язковим"}  -> HTTP 400
$ curl -s localhost:5000/tasks
[ { "id": 1, "title": "Зробити звіт" }, { "id": 2, "title": "Здати лабу" }]  -> HTTP 200
$ curl -s -X DELETE localhost:5000/tasks/1
{ "deleted": 1}  -> HTTP 200
$ curl -s -X DELETE localhost:5000/tasks/1
{ "error": "Завдання не знайдено"}  -> HTTP 404
$ cat tasks.json
[{"id": 2, "title": "Здати лабу"}]
```
Це вже майже системна перевірка: програма працює так, як нею користувалася б людина. Після цього видалила `tasks.db` і `tasks.json` (`make clean`), а `*.db` додала в `.gitignore`.

#### 5. Матеріали з пари: бібліотека

На парі писали бібліотеку з книгами та студентами. Я зробила спрощену версію ([library.py](./src/lab4/library.py)): `Book` знає, хто її взяв, `Student` має список книг та історію, `Library` видає і приймає книги.

Тести в [test_library.py](./tests/test_library.py) інтеграційні, бо перевіряють три класи разом: після `lend_book` змінюється і книга (`taken_by`), і студент (`books`), і бібліотека (`available_books`):
```python
def test_lend_book_changes_all_objects(library, book, lilia):
    assert library.lend_book(book, lilia) is True

    assert book.taken_by == "Лілія"
    assert book in lilia.books
    assert book not in library.available_books
```
Ще перевірила: одну книгу не можна видати двом студентам, після повернення книгу можна видати іншому, незареєстрований студент книгу не отримає, історія запам'ятовує повторні видачі, повідомлення в консоль (`capsys`).

Для порівняння там же є юніт-тест `test_new_book_is_available`. Він перевіряє тільки клас `Book` і нічого не знає про бібліотеку.

#### 6. Бібліотека з базою SQLite і чому база має бути тимчасова

[library_db.py](./src/lab4/library_db.py) зберігає студентів у SQLite. Тест додавання, видалення і пошуку виконує кілька кроків поспіль і після кожного перевіряє стан бази ([test_library_db.py](./tests/test_library_db.py)):
```python
def test_add_and_delete_student(db_with_students):
    db = db_with_students
    assert len(db.list_students()) == 3      # 1. у базі 3 студенти

    new_id = db.add_student("Лілія")         # 2. додаємо
    assert len(db.list_students()) == 4
    assert db.get_student(new_id) == "Лілія"

    db.delete_student(new_id)                # 3. видаляємо
    assert len(db.list_students()) == 3

    assert db.get_student(new_id) is None    # 4. такого id більше немає
```

Щоб побачити, навіщо `tmp_path`, тимчасово змінила fixture на один спільний файл `LibraryDatabase("library_test.db")` ([shared_db.txt](./results/shared_db.txt)):
```text
tests/test_library_db.py::test_add_students[names0] PASSED               [ 25%]
tests/test_library_db.py::test_add_students[names1] FAILED               [ 50%]
tests/test_library_db.py::test_add_and_delete_student FAILED             [ 75%]
tests/test_library_db.py::test_data_saved_in_file PASSED                 [100%]

E   AssertionError: assert 9 == 3
E    +  where 9 = len(['Дмитро', 'Олена', 'Богдан', 'Марія', 'Ірина', 'Сергій', ...])
```
Перший тест пройшов, а наступні впали, бо в базі залишились студенти з попередніх тестів: замість 3 їх 9. Тобто тести почали залежати один від одного та від порядку запуску. З `tmp_path` кожен тест отримує окрему базу, і всі 4 тести проходять. Тому робочу базу в тестах використовувати не можна.

#### 7. Підсумковий запуск

```bash
poetry run pytest -v
```
```text
tests/test_app.py::test_create_task PASSED                               [  3%]
tests/test_app.py::test_get_tasks PASSED                                 [  6%]
tests/test_app.py::test_get_tasks_empty PASSED                           [ 10%]
tests/test_app.py::test_two_tasks_order_in_db PASSED                     [ 13%]
tests/test_app.py::test_create_task_requires_title[body0] PASSED         [ 17%]
...
tests/test_app.py::test_delete_task PASSED                               [ 34%]
tests/test_app.py::test_delete_unknown_task PASSED                       [ 37%]
tests/test_app.py::test_export_empty_list PASSED                         [ 41%]
tests/test_app.py::test_load_corrupted_json PASSED                       [ 44%]
...
tests/test_library_db.py::test_add_and_delete_student PASSED             [ 96%]
tests/test_library_db.py::test_data_saved_in_file PASSED                 [100%]

============================== 29 passed in 0.22s ==============================
```
Повний вивід у файлі [pytest_v.txt](./results/pytest_v.txt).

#### 8. Юніт-тест, інтеграційний і системний

- **юніт-тест** перевіряє одну частину окремо, наприклад `test_new_book_is_available` або `letter_grade` з минулої роботи;
- **інтеграційний** перевіряє, як частини працюють разом: маршрут Flask + SQLite + JSON-файл, або `Library` + `Book` + `Student`;
- **системний** перевіряє програму так, як нею користується людина. Найближче до нього моя ручна перевірка через `curl` до запущеного сервера.

---
### Висновок

- **Що зроблено:** доповнила Flask-застосунок маршрутом `DELETE` і читанням JSON, написала 29 тестів для застосунку, бібліотеки з пари та бази SQLite, перевірила застосунок вручну через `curl`.
- **Чи досягнуто мети:** так, усі тести проходять.
- **Нові знання:** як тестувати Flask через `test_client`, як перевіряти не тільки відповідь, а й фактичні дані в базі та файлі, навіщо кожному тесту окрема тимчасова база.
- **Чи вдалося відповісти на всі питання і виконати всі завдання:** так, усі пункти з :star: та :fire:.
- **Складності:** у відповідях і в JSON-файлі кирилиця спочатку була у вигляді `\u...`, довелося вимкнути `ensure_ascii`.
- **Feedback:** цікаво було побачити, як тести ламаються від спільної бази.
- **Suggestions:** у прикладі можна одразу показати маршрут `DELETE`, бо в завданні він є, а в коді ні.

---
