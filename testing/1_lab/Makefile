.PHONY: install test figure functions lecture clean

install:
	poetry install

test:
	poetry run python -m unittest -v

figure:
	poetry run python -m unittest tests.test_figure -v

functions:
	poetry run python -m unittest tests.test_functions -v

lecture:
	poetry run python -m unittest tests.test_lecture -v

clean:
	rm -rf .pytest_cache tests/__pycache__ src/lab1/__pycache__
