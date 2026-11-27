import pytest

from lab2.counter import Counter
from lab2.figure import Figure

# --- scope="module": один об'єкт на весь файл ---
calls = []


@pytest.fixture(scope="module")
def allowed_figures():
    calls.append(1)
    return Figure.FIGURES


def test_module_fixture_first(allowed_figures):
    assert "квадрат" in allowed_figures
    assert len(calls) == 1


def test_module_fixture_second(allowed_figures):
    assert len(allowed_figures) == 3
    # fixture не створювалась удруге
    assert len(calls) == 1


# --- yield: код після yield виконується після тесту ---
@pytest.fixture
def counter():
    c = Counter()
    yield c
    c.reset()


@pytest.fixture
def counter_after_increment(counter):
    counter.increment()
    yield counter
    counter.decrement()


def test_counter_start(counter):
    assert counter.value == 0


def test_counter_after_increment(counter_after_increment):
    assert counter_after_increment.value == 1


def test_counter_is_new_for_each_test(counter):
    # scope="function", тому значення з минулого тесту не залишилось
    assert counter.value == 0


# --- вбудовані fixtures ---
@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "result.txt"
    path.write_text("готово", encoding="utf-8")
    yield path
    path.unlink()


def test_text_file(text_file):
    assert text_file.read_text(encoding="utf-8") == "готово"


def test_print_output(capsys):
    print("Привіт, pytest")
    captured = capsys.readouterr()
    assert captured.out == "Привіт, pytest\n"
