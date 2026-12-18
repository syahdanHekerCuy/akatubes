"""Dua implementasi Fibonacci untuk analisis kompleksitas AKA."""

def _validate_n(n: int) -> None:
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n harus berupa bilangan bulat.")
    if n < 0:
        raise ValueError("n tidak boleh negatif.")


def fibonacci_iterative(n: int) -> int:
    """Menghitung F(n) secara iteratif: O(n) waktu dan O(1) ruang tambahan."""
    _validate_n(n)
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous


def fibonacci_recursive(n: int) -> int:
    """Fibonacci rekursif naif (tanpa memoization), dengan waktu eksponensial."""
    _validate_n(n)
    if n < 2:
        return n
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)
