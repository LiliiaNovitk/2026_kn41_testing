[![Тести лабораторних](https://github.com/LiliiaNovitk/2026_kn41_testing/actions/workflows/tests.yml/badge.svg)](https://github.com/LiliiaNovitk/2026_kn41_testing/actions/workflows/tests.yml)
[![Python application](https://github.com/LiliiaNovitk/2026_kn41_testing/actions/workflows/python-app.yml/badge.svg)](https://github.com/LiliiaNovitk/2026_kn41_testing/actions/workflows/python-app.yml)
[![Ручний запуск](https://github.com/LiliiaNovitk/2026_kn41_testing/actions/workflows/manual.yml/badge.svg)](https://github.com/LiliiaNovitk/2026_kn41_testing/actions/workflows/manual.yml)

# Тестування ПС та К

Новіткевич Лілія, група КН-41. Викладач: Богдан Бугиль.

| № | Тема | Папка |
|---|---|---|
| 1 | Загальне тестування та юніт-тести (`unittest`) | [testing/1_lab](./testing/1_lab) |
| 2 | Тестування з бібліотекою `pytest` | [testing/2_lab](./testing/2_lab) |
| 3 | Покриття коду (`coverage`) | [testing/3_lab](./testing/3_lab) |
| 4 | Інтеграційне тестування | [testing/4_lab](./testing/4_lab) |
| 5 | Автоматизація запуску тестів через GitHub Actions | [testing/5_lab](./testing/5_lab), [.github/workflows](./.github/workflows) |

Кожна лабораторна — окремий Poetry-проєкт. Запуск тестів з папки лабораторної:
```bash
poetry install
poetry run pytest -v          # 2, 3, 4
poetry run python -m unittest -v   # 1
```
