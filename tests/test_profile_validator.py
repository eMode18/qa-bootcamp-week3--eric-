"""Tests for is_notified in src/profile_validator.py.

Cases (input -> expected):
1. settings.notifications is True                  -> True
2. no settings at all                              -> False
3. settings, but no notifications key inside it    -> False
4. settings.notifications is False (turned off)    -> False
5. settings is None                                -> False, no error
6. notifications is "yes" (a string, not a bool)   -> False
"""

import pytest

from profile_validator import is_notified


@pytest.mark.parametrize(
    "user, expected",
    [
        ({"id": 1, "username": "testuser1", "settings": {"notifications": True}}, True),
        ({"id": 2, "username": "testuser2"}, False),
        ({"id": 3, "username": "testuser3", "settings": {}}, False),
        ({"id": 4, "username": "testuser4", "settings": {"notifications": False}}, False),
        ({"id": 5, "username": "testuser5", "settings": None}, False),
        ({"id": 6, "username": "testuser6", "settings": {"notifications": "yes"}}, False),
    ],
    ids=[
        "notifications_on",
        "no_settings",
        "settings_without_notifications",
        "notifications_off",
        "settings_none",
        "notifications_not_a_bool",
    ],
)
def test_is_notified(user, expected):
    assert is_notified(user) == expected
