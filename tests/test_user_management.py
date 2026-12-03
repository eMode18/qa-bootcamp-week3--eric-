import pytest
from python_basics.user_management import UserManagement

@pytest.fixture
def user_manager():
    """Fixture to create a UserManagement instance for testing."""
    return UserManagement()

def test_add_user(user_manager):
    """Test adding a new user."""
    assert user_manager.add_user("john_doe", "john.doe@example.com") == True

def test_get_user(user_manager):
    """Each test gets a fresh manager, so add the user before reading it back."""
    user_manager.add_user("john_doe", "john.doe@example.com")
    assert user_manager.get_user("john_doe") == "john.doe@example.com"

def test_add_existing_user(user_manager):
    """Test adding a user that already exists."""
    user_manager.add_user("jane_doe", "jane.doe@example.com")
    with pytest.raises(ValueError):
        user_manager.add_user("jane_doe", "jane.doe2@example.com")