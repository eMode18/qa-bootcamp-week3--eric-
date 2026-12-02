from python_basics.get_weather import get_weather

def test_get_weather_warm():
    assert get_weather(25) == "It's warm outside."

def test_get_weather_chilly():
    assert get_weather(15) == "It's a bit chilly."

def test_get_weather_cold():
    assert get_weather(5) == "It's quite cold."