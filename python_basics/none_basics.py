# None: Python's single "no value", replacing both null and undefined.
# It is not the same as False, even though both are "falsy".

nothing = None
print("nothing is None:", nothing is None)          # True. Always compare with 'is', not ==
print("None == False:", None == False)              # False: they are different values
print("bool(None):", bool(None))                    # False: None is falsy in an if

# A function with no return statement returns None
def no_return():
    pass

print("no_return() gives:", no_return())

# Reading a missing dict key safely
user = {"name": "Amina"}
print("user.get('settings'):", user.get("settings"))  # None, no error

# Watch out: a falsy check cannot tell None from 0, "" or False
for value in [None, 0, "", False, "hi"]:
    print(f"{value!r:6} -> falsy: {not value}, is None: {value is None}")
