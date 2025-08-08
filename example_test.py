#!/usr/bin/env python3
"""
Example Python file for testing the Code Complexity & Performance Analyzer.

This file contains various algorithms with different complexity characteristics
to demonstrate the analyzer's capabilities.
"""


def bubble_sort(arr):
    """
    Bubble sort algorithm - O(n²) time complexity.
    Demonstrates a quadratic algorithm with nested loops.
    """

    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr


def binary_search(arr, target):
    """
    Binary search algorithm - O(log n) time complexity.
    Demonstrates an efficient logarithmic algorithm.
    """

    left, right = 0, len(arr) - 1

    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1

    return -1


def fibonacci_recursive(n):
    """
    Recursive Fibonacci - O(2^n) time complexity.
    Demonstrates exponential complexity (inefficient).
    """

    if n <= 1:
        return n
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)


def fibonacci_iterative(n):
    """
    Iterative Fibonacci - O(n) time complexity.
    Demonstrates linear complexity (efficient).
    """

    if n <= 1:
        return n

    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def matrix_multiply(A, B):
    """
    Matrix multiplication - O(n³) time complexity.
    Demonstrates cubic complexity with triple nested loops.
    """

    rows_A, cols_A = len(A), len(A[0])
    rows_B, cols_B = len(B), len(B[0])

    if cols_A != rows_B:
        raise ValueError("Cannot multiply matrices")

    result = [[0 for _ in range(cols_B)] for _ in range(rows_A)]

    for i in range(rows_A):
        for j in range(cols_B):
            for k in range(cols_A):
                result[i][j] += A[i][k] * B[k][j]

    return result


def memory_intensive_function(size):
    """
    Memory-intensive function to test memory analysis.
    Creates large data structures.
    """

    # Create a large list
    large_list = [i for i in range(size)]

    # Create a dictionary
    large_dict = {i: i * i for i in range(size)}

    # Create nested lists
    nested_list = [[j for j in range(100)] for i in range(size // 100)]

    # Simulate some processing
    total = sum(large_list) + sum(large_dict.values())

    return total


def complex_algorithm(data):
    """
    Complex algorithm with high cyclomatic complexity.
    Demonstrates multiple decision points and nested conditions.
    """

    result = []

    for item in data:
        if isinstance(item, int):
            if item > 0:
                if item % 2 == 0:
                    if item > 100:
                        result.append(item * 2)
                    else:
                        result.append(item + 10)
                else:
                    if item > 50:
                        result.append(item // 2)
                    else:
                        result.append(item * 3)
            elif item < 0:
                result.append(abs(item))
            else:
                result.append(1)
        elif isinstance(item, str):
            if len(item) > 5:
                result.append(len(item))
            else:
                result.append(0)
        elif isinstance(item, list):
            if len(item) > 0:
                result.append(
                    sum(item) if all(isinstance(x, int)
                                     for x in item) else len(item))
            else:
                result.append(-1)
        else:
            result.append(None)

    return result


def cpu_intensive_task():
    """
    CPU-intensive task for testing CPU usage analysis.
    """

    total = 0
    for i in range(1000000):
        total += i * i
    return total


class ExampleClass:
    """
    Example class to test class complexity analysis.
    """

    def __init__(self, size=1000):
        self.data = list(range(size))
        self.processed = False

    def simple_method(self):
        """Simple method with O(1) complexity."""

        return len(self.data)

    def linear_method(self):
        """Method with O(n) complexity."""

        return sum(self.data)

    def quadratic_method(self):
        """Method with O(n²) complexity."""

        total = 0
        for i in self.data:
            for j in self.data:
                if i < j:
                    total += 1
        return total

    def complex_method(self, threshold=500):
        """Method with high cyclomatic complexity."""

        result = []

        for i, value in enumerate(self.data):
            if value > threshold:
                if i % 2 == 0:
                    if value % 3 == 0:
                        result.append(value * 2)
                    elif value % 3 == 1:
                        result.append(value + 1)
                    else:
                        result.append(value - 1)
                else:
                    if value > threshold * 1.5:
                        result.append(value // 2)
                    else:
                        result.append(value)
            elif value < 0:
                result.append(0)
            else:
                if i < len(self.data) // 2:
                    result.append(value * 3)
                else:
                    result.append(value + 10)

        self.processed = True
        return result


def main():
    """
    Main function that exercises various algorithms.
    This function will be executed when the file is analyzed.
    """

    print("Running example algorithms...")

    # Test sorting
    test_data = [64, 34, 25, 12, 22, 11, 90]
    sorted_data = bubble_sort(test_data.copy())
    print(f"Sorted data: {sorted_data}")

    # Test binary search
    index = binary_search(sorted_data, 25)
    print(f"Index of 25: {index}")

    # Test Fibonacci (small number to avoid long execution)
    fib_recursive = fibonacci_recursive(10)
    fib_iterative = fibonacci_iterative(10)
    print(
        f"Fibonacci(10): recursive={fib_recursive}, iterative={fib_iterative}")

    # Test matrix multiplication
    A = [[1, 2], [3, 4]]
    B = [[5, 6], [7, 8]]
    result = matrix_multiply(A, B)
    print(f"Matrix multiplication result: {result}")

    # Test memory-intensive function
    memory_result = memory_intensive_function(1000)
    print(f"Memory test result: {memory_result}")

    # Test complex algorithm
    test_complex_data = [1, -5, "hello", [1, 2, 3], 150, "hi", [], 75]
    complex_result = complex_algorithm(test_complex_data)
    print(f"Complex algorithm result: {complex_result}")

    # Test CPU-intensive task
    cpu_result = cpu_intensive_task()
    print(f"CPU-intensive result: {cpu_result}")

    # Test class methods
    example_obj = ExampleClass(100)
    print(f"Simple method: {example_obj.simple_method()}")
    print(f"Linear method: {example_obj.linear_method()}")
    print(f"Quadratic method: {example_obj.quadratic_method()}")
    complex_method_result = example_obj.complex_method()
    print(f"Complex method processed {len(complex_method_result)} items")

    print("Example execution completed!")


if __name__ == "__main__":
    main()
