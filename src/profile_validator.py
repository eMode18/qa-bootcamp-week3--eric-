"""Profile validator: a Python port of Week 2's profile-validator.ts.

is_notified(user) returns the user's notifications setting, or False when
'settings' or 'notifications' is missing or malformed, without raising an error.
"""

# In TypeScript a Profile was a type with an optional settings object.
# In Python each profile is a plain dictionary, and a missing key is simply absent.

test_user_1 = {
    "id": 1,
    "username": "testuser1",
    "settings": {"notifications": True},
}

# No settings at all
test_user_2 = {
    "id": 2,
    "username": "testuser2",
}

# Has settings, but no notifications key inside it
test_user_3 = {
    "id": 3,
    "username": "testuser3",
    "settings": {},
}


def is_notified(user: dict) -> bool:
    """Python version of: user.settings?.notifications ?? false

    Returns False, without raising, when settings is missing, None or not a dict,
    or when notifications is missing or not a real True/False value.
    """
    settings = user.get("settings")
    if not isinstance(settings, dict):  # missing, None, or a malformed value like "" or []
        return False
    notifications = settings.get("notifications", False)
    # Type hints aren't enforced at run time, so make sure we really return a bool
    return notifications if isinstance(notifications, bool) else False


if __name__ == "__main__":
    for user in [test_user_1, test_user_2, test_user_3]:
        print(f"User {user['username']} is notified: {is_notified(user)}")
