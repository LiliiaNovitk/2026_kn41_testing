# Звіт до лабораторної роботи
### Дисципліна: «Тестування ПС та К»
## Тема: Автоматизація запуску тестів через GitHub Actions
### Мета роботи: навчитися створювати Workflow з шаблону та вручну, запускати їх при push, вручну з параметрами і за розкладом, використовувати кілька завдань (jobs), умови `if`, баджі статусу та перевірку покриття в CI.

Виконала: студентка групи КН-41 Новіткевич Лілія  
Перевірив: Богдан Бугиль

---
### Що лежить у репозиторії

GitHub бачить Workflow тільки в папці `.github/workflows` у корені репозиторію, тому файли лежать там, а не в папці цієї лабораторної:
```text
2026_kn41_testing/
├── .github/workflows/
│   ├── python-app.yml   <- Workflow з шаблону "Python application"
│   ├── tests.yml        <- тести всіх лабораторних, 4 jobs
│   └── manual.yml       <- ручний запуск з параметрами + cron
├── README.md            <- баджі статусу
└── testing/
    ├── 1_lab ... 4_lab  <- попередні лабораторні, які запускає CI
    └── 5_lab/           <- цей звіт і скріншоти
```
Посилання на файли: [python-app.yml](../../.github/workflows/python-app.yml), [tests.yml](../../.github/workflows/tests.yml), [manual.yml](../../.github/workflows/manual.yml).

---
### Виконання роботи

#### 1. Workflow з шаблону

У вкладці `Actions` вибрала `New workflow`, знайшла шаблон `Python application` і натиснула `Configure`. Шаблон робить таке:
- `on: push / pull_request` для гілки `main` — коли запускати;
- `runs-on: ubuntu-latest` — на якій віртуальній машині;
- `actions/checkout` — завантажує код репозиторію на цю машину;
- `actions/setup-python` — встановлює потрібну версію Python;
- `Install dependencies` — `pip install flake8 pytest` і `requirements.txt`, якщо він є;
- `Lint with flake8` — перше правило зупиняє збірку при синтаксичних помилках, друге (`--exit-zero`) лише виводить попередження;
- `Test with pytest` — запускає тести.

Що змінила в шаблоні:
- Python `3.10` на `3.13`, версії дій на новіші;
- `pytest` у корені не працював би, бо в кожній лабораторній своя папка `tests`, тому вказала `working-directory: ./testing/2_lab`;
- додала крок, який запускає програму з попередньої роботи :star::
```yaml
    - name: Run Python
      run: |
        python ./testing/2_lab/src/lab2/grades.py
```

![Workflow Python application](./pictures/python_app.png)

#### 2. Тести всіх лабораторних: кілька jobs

У [tests.yml](../../.github/workflows/tests.yml) кожна лабораторна — окреме завдання (job):

| Job | Що робить |
|---|---|
| `lab_1` | `python -m unittest -v` для першої роботи |
| `lab_2` | `pytest -v`, одразу на Python 3.12 і 3.13 через `matrix` |
| `lab_3` | `pytest` з coverage, поріг 90%, завантажує `coverage.xml` як артефакт |
| `lab_4` | інтеграційні тести з Flask |

```yaml
  lab_2:
    name: "ЛР2: pytest (Python ${{ matrix.python-version }})"
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.12", "3.13"]
```
`lab_3` має `needs: lab_2`, тому запускається тільки після успішного `lab_2`. Решта jobs ідуть паралельно. Workflow запускається при push у `main`, якщо змінилось щось у `testing/`, а також вручну (`workflow_dispatch`).

![Jobs у tests.yml](./pictures/tests_jobs.png)

#### 3. Перевірка coverage у CI :fire:

Це продовження [лабораторної 3](../3_lab/README.md):
```yaml
      - name: Run tests with coverage
        working-directory: ./testing/3_lab
        run: pytest --cov=lab3 --cov-branch --cov-report=term-missing --cov-report=xml --cov-fail-under=90
      - name: Upload coverage.xml
        uses: actions/upload-artifact@v6
        with:
          name: coverage-report
          path: testing/3_lab/coverage.xml
```
Якщо покриття менше 90%, `pytest` завершується з кодом `1` і job стає червоним. Локально це перевірено в лабораторній 3 ([fail_under.txt](../3_lab/results/fail_under.txt)). Файл `coverage.xml` можна завантажити зі сторінки запуску в розділі `Artifacts`.

![Coverage у CI](./pictures/coverage_ci.png)

#### 4. Ручний запуск з параметрами та запуск за розкладом :star:

У [manual.yml](../../.github/workflows/manual.yml) є два параметри: ім'я (рядок) та номер лабораторної (вибір зі списку):
```yaml
on:
  workflow_dispatch:
    inputs:
      name:
        description: "Ваше ім'я"
        required: true
        default: "Executer"
        type: string
      lab:
        description: "Яку лабораторну запустити"
        required: true
        default: "2_lab"
        type: choice
        options: ["1_lab", "2_lab", "3_lab", "4_lab"]
  schedule:
    - cron: "30 10 * * 3"
```
Cron `30 10 * * 3` означає щосереди о 10:30. Час у GitHub Actions за UTC, тобто за Києвом це 12:30 взимку. Розклад підібрала на [crontab.guru](https://crontab.guru/#30_10_*_*_3). Щоб не витрачати безкоштовні хвилини, після одного запуску за розкладом цей рядок можна закоментувати.

![Ручний запуск з параметрами](./pictures/manual_inputs.png)

#### 5. Умови `if` :star:

Привітання виводиться тільки тоді, коли ім'я передали вручну і воно не дорівнює значенню за замовчуванням:
```yaml
      - name: Send greeting
        if: github.event_name == 'workflow_dispatch' && github.event.inputs.name != 'Executer'
        run: echo "Привіт, ${{ github.event.inputs.name }}!"
      - name: Default greeting
        if: github.event.inputs.name == 'Executer' || github.event_name == 'schedule'
        run: echo "Ім'я не передали, запуск від ${{ github.event_name }}"
```
Друга умова: для першої лабораторної запускається `unittest`, для інших `pytest`:
```yaml
      - name: Run unittest (тільки для 1_lab)
        if: env.LAB == '1_lab'
        ...
      - name: Run pytest
        if: env.LAB != '1_lab'
```
Перевірку `github.event_name` додала тому, що при запуску за розкладом параметрів немає, порожнє ім'я не дорівнює `'Executer'`, і без неї виводилось би `Привіт, !`.

![Пропущений крок](./pictures/if_skipped.png)

#### 6. Кілька Workflow :star:

У репозиторії три файли в `.github/workflows`, кожен має свою назву `name`, тому у вкладці `Actions` зліва видно три окремі Workflow: `Python application`, `Тести лабораторних`, `Ручний запуск`.

![Workflow у вкладці Actions](./pictures/actions_list.png)

#### 7. Баджі

Для кожного Workflow через `...` → `Create status badge` скопіювала бадж і вставила на початок [README.md](../../README.md) репозиторію:
```markdown
[![Тести лабораторних](https://github.com/LiliiaNovitk/2026_kn41_testing/actions/workflows/tests.yml/badge.svg)](https://github.com/LiliiaNovitk/2026_kn41_testing/actions/workflows/tests.yml)
```

![Баджі в README](./pictures/badges.png)

#### 8. Перевірка файлів перед завантаженням

Щоб не шукати помилки вже на GitHub, перевірила Workflow локально:
- синтаксис усіх трьох файлів через `actionlint`, помилок немає;
- виконала команди з кроків на чистій копії репозиторію: `flake8` (0 помилок), `grades.py`, `unittest` (30 тестів), `pytest` у 2_lab (57), 3_lab з порогом 90% (21, покриття 100%), 4_lab (29). Усе пройшло.

---
### Висновок

- **Що зроблено:** створила Workflow з шаблону і два власні, налаштувала запуск при push, вручну з двома параметрами та за розкладом, розбила тести на окремі jobs з `matrix` і `needs`, додала умови `if`, перевірку покриття з порогом і баджі.
- **Чи досягнуто мети:** так, тести всіх попередніх лабораторних тепер запускаються автоматично після кожного push.
- **Нові знання:** структура `on` / `jobs` / `steps`, різниця між Workflow, job і step, як передати параметри у `workflow_dispatch`, що cron у GitHub працює за UTC, як зробити залежність між jobs.
- **Чи вдалося відповісти на всі питання і виконати всі завдання:** так, усі пункти з :star:, перевірку coverage в CI з :fire: зроблено. Codecov (додаткове завдання) не підключала, замість нього `coverage.xml` зберігається як артефакт.
- **Складності:** шаблонний крок `pytest` у корені не підходив для кількох проєктів в одному репозиторії, довелося задати `working-directory`. Також привітання при запуску за розкладом виводилось з порожнім ім'ям, поки не додала перевірку `github.event_name`.
- **Feedback:** зручно, що після push одразу видно, чи нічого не зламалось.
- **Suggestions:** в описі роботи у шляху написано `./github/workflows`, а правильно `.github/workflows` (без `/` після крапки).

---
