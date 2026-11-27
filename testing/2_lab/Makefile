.PHONY: install test unit collect clean

install:
	poetry install

test:
	poetry run pytest -v

unit:
	poetry run pytest -m unit -v

collect:
	poetry run pytest --collect-only -q

clean:
	rm -rf .pytest_cache tests/__pycache__ src/lab2/__pycache__
