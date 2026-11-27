def celsius_to_fahrenheit(celsius: float) -> float:
    return celsius * 9 / 5 + 32


class Counter:
    def __init__(self, value: int = 0):
        self.value = value

    def increment(self) -> None:
        self.value += 1

    def get_value(self) -> int:
        return self.value

    def set_value(self, v: int) -> int:
        if v < 0:
            raise ValueError("Не можна передавати від'ємне число!")
        self.value = v
        return v
