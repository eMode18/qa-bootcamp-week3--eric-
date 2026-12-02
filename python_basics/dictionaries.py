# Dictionaries: Python's version of a JavaScript/TypeScript object.
# Keys are read with person["key"] or person.get("key"), never person.key.

person = {
    "first_name": "Eric",
    "last_name": "Doe",
    "age": 30,
}

# Read values
print(person["first_name"])
print(person.get("age"))

# .get() is the safe way to read a key that might be missing.
# person["phone"] would raise a KeyError; .get() returns None or a default instead.
print(person.get("phone"))
print(person.get("phone", "no phone saved"))

# Add and change keys
person["phone"] = "555-555-5555"
person["age"] = 31

# Keys, values and items
print(person.keys())
print(person.items())

# Copy (a new dict, so changing it does not change the original)
person2 = person.copy()
person2["city"] = "Nairobi"
print("person has city:", "city" in person, "| person2 has city:", "city" in person2)

# Remove keys
del person["age"]
person.pop("phone")

# Clear
person.clear()
print("after clear:", person)

# Length
print("length:", len(person))

# A list of dictionaries (like an array of objects)
people = [
    {"name": "Martha", "age": 30},
    {"name": "Kevin", "age": 25},
]
people.append({"name": "Imani", "age": 28})
print(people[1]["name"])
for p in people:
    print(f"{p['name']} is {p['age']}")
