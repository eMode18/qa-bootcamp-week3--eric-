def get_weather(temp):
    if temp > 20:
        return "It's warm outside."
    elif temp > 10:
        return "It's a bit chilly." 
    else:
        return "It's quite cold."