import pytest

from python_basics.more_assertions import add, devide

def test_add():
    assert add(2, 3) == 5
    assert add(-1, 1) == 0
    assert add(0, 0) == 0

def test_devide():
    assert devide(10,5) == 2
    with pytest.raises(ValueError, match="Cannot divide by zero."):
        devide(10, 0)