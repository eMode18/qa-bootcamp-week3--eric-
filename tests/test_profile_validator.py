"""Tests for is_notified in src/profile_validator.py.

Cases (input -> expected):
1. settings.notifications is True                  -> True
2. no settings at all                              -> False
3. settings, but no notifications key inside it    -> False
4. settings.notifications is False (turned off)    -> False
5. settings is None                                -> False, no error
6. notifications is "yes" (a string, not a bool)   -> False
"""

from profile_validator import is_notified


def test_notifications_on_returns_true():
    user = {"id": 1, "username": "testuser1", "settings": {"notifications": True}}
    assert is_notified(user) == True


def test_no_settings_returns_false():
    user = {"id": 2, "username": "testuser2"}
    assert is_notified(user) == False


def test_settings_without_notifications_returns_false():
    user = {"id": 3, "username": "testuser3", "settings": {}}
    assert is_notified(user) == False


def test_notifications_off_returns_false():
    user = {"id": 4, "username": "testuser4", "settings": {"notifications": False}}
    assert is_notified(user) == False


def test_settings_none_returns_false():
    user = {"id": 5, "username": "testuser5", "settings": None}
    assert is_notified(user) == False


def test_notifications_not_a_bool_returns_false():
    user = {"id": 6, "username": "testuser6", "settings": {"notifications": "yes"}}
    assert is_notified(user) == False
