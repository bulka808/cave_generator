import json
from colorama import Fore, Back, Style, init



with open("testmap.json", "r", encoding="UTF-8") as f:
    map: dict = json.load(f)

# print(map)
width, height = map["size"]


init(autoreset=True)

def time_decorator(func):
    def wrapper(*args, **kwargs):
        from time import time
        start = time()
        res = func(*args, **kwargs)
        stop = time()
        print(stop-start)
        return res
    return wrapper

@time_decorator
def print_1(*args, **kwargs):
    print(*args, **kwargs)

buff = ""
for y in range(height):
    for x in range(width):
        key = f"{x},{y}"
        c = map["data"].get(key)
        match c:
            case None:
                buff += (Back.WHITE+"#"+Style.RESET_ALL)
            case 1:
                buff += " "
            case _:
                buff += f"{c}"
    buff+="\n"

print_1(buff)
