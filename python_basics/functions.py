# Functions: def instead of function, and indentation instead of braces.


def say_hello(name="Sam"):
    """Print a greeting. 'Sam' is used when no name is passed."""
    print(f"Hello {name}")


say_hello("John Doe")
say_hello()


def get_sum(num1, num2):
    """Return a value instead of printing it."""
    total = num1 + num2
    return total


num = get_sum(3, 5)
print("get_sum(3, 5) =", num)


# Type hints work like TypeScript types, but Python does not enforce them at run time.
def add_tax(price: float, rate: float = 0.16) -> float:
    return round(price * (1 + rate), 2)


print("add_tax(100) =", add_tax(100))
print("add_tax(100, 0.2) =", add_tax(100, 0.2))


# Lambda: a one-line anonymous function, like a JS arrow function (a, b) => a + b
get_sum_lambda = lambda num1, num2: num1 + num2
print("lambda sum =", get_sum_lambda(10, 3))

add_ten = lambda n: n + 10
print("add_ten(5) =", add_ten(5))
