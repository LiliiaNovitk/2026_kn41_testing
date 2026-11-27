.PHONY: install test app library db run clean

install:
	poetry install

test:
	poetry run pytest -v

app:
	poetry run pytest tests/test_app.py -v

library:
	poetry run pytest tests/test_library.py -v

db:
	poetry run pytest tests/test_library_db.py -v

run:
	poetry run python src/lab4/app.py

clean:
	rm -rf .pytest_cache tests/__pycache__ src/lab4/__pycache__ tasks.db tasks.json
