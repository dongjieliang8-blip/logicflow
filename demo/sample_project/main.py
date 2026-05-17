"""Sample project for LogicFlow verification demo."""

from typing import List, Optional


def binary_search(arr: List[int], target: int) -> Optional[int]:
    """Search for target in sorted array. Returns index or None."""
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return None


def factorial(n: int) -> int:
    """Compute n! recursively."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return 1
    return n * factorial(n - 1)


def safe_divide(a: float, b: float) -> float:
    """Divide a by b with zero check."""
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b


def find_max(lst: List[int]) -> int:
    """Find maximum element in a non-empty list."""
    if not lst:
        raise ValueError("List must not be empty")
    max_val = lst[0]
    for item in lst:
        if item > max_val:
            max_val = item
    return max_val
