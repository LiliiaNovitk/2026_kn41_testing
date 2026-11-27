.PHONY: install test cov cov-unittest html xml clean

install:
	poetry install

test:
	poetry run pytest -v

cov:
	poetry run coverage erase
	poetry run coverage run -m pytest
	poetry run coverage report -m

cov-unittest:
	poetry run coverage erase
	PYTHONPATH=src poetry run coverage run -m unittest discover -s tests -t .
	poetry run coverage report -m

html: cov
	poetry run coverage html

xml: cov
	poetry run coverage xml -o results/coverage.xml

clean:
	rm -rf .pytest_cache .coverage htmlcov tests/__pycache__ src/lab3/__pycache__
