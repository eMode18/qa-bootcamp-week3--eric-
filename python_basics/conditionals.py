# Conditionals: if / elif / else. No brackets around the condition, a colon after it,
# and the body is whatever is indented underneath.

x = 50
y = 50

# Comparison operators: ==, !=, >, <, >=, <=
if x > y:
    print(f"{x} is greater than {y}")
elif x == y:
    print(f"{x} is equal to {y}")
else:
    print(f"{y} is greater than {x}")

# Nested if
if x > 2:
    if x <= 10:
        print(f"{x} is greater than 2 and less than or equal to 10")
    else:
        print(f"{x} is greater than 10")

# Logical operators are words: and, or, not  (not &&, ||, !)
if x > 2 and x <= 100:
    print(f"{x} is greater than 2 and less than or equal to 100")

if x > 2 or x <= 10:
    print(f"{x} is greater than 2 or less than or equal to 10")

if not x == y:
    print(f"{x} is not equal to {y}")
else:
    print(f"not (x == y) is False, so {x} equals {y}")

# Membership operators: in, not in
numbers = [1, 2, 3, 4, 5]
if x in numbers:
    print(f"{x} is in {numbers}")
if x not in numbers:
    print(f"{x} is not in {numbers}")

# Identity operators: is, is not (same object, not just equal values)
if x is y:
    print("x is the same object as y")
if x is not y:
    print("x is not the same object as y")
