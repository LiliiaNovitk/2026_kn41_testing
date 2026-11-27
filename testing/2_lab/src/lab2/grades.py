def validate_score(score: float) -> None:
    if not isinstance(score, (int, float)) or isinstance(score, bool):
        raise TypeError("Оцінка має бути числом")
    if score < 0 or score > 100:
        raise ValueError("Оцінка має бути від 0 до 100")


def calculate_average(scores: list[float]) -> float:
    if not scores:
        raise ValueError("Немає оцінок")
    for score in scores:
        validate_score(score)
    return sum(scores) / len(scores)


def letter_grade(score: float) -> str:
    validate_score(score)
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    return "F"


class GradeBook:
    def __init__(self) -> None:
        self.grades: dict[str, list[float]] = {}

    def add_grade(self, student: str, score: float) -> None:
        name = student.strip()
        if not name:
            raise ValueError("Ім'я не може бути порожнім")
        validate_score(score)
        self.grades.setdefault(name, []).append(score)

    def get_average(self, student: str) -> float:
        if student not in self.grades:
            raise KeyError(f"Студента не знайдено: {student}")
        return calculate_average(self.grades[student])

    def get_letter_grade(self, student: str) -> str:
        return letter_grade(self.get_average(student))

    def students(self) -> list[str]:
        return sorted(self.grades)

    def save(self, path) -> None:
        lines = []
        for name in self.students():
            lines.append(f"{name};{self.get_average(name):.1f}")
        path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    book = GradeBook()
    book.add_grade("Лілія", 95)
    book.add_grade("Лілія", 88)
    book.add_grade("Віктор", 70)
    for name in book.students():
        print(name, book.get_average(name), book.get_letter_grade(name))
