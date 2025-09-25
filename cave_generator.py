import numpy as np
import noise
import matplotlib.pyplot as plt
import json
from random import randint, choice
from scipy.ndimage import gaussian_filter
from typing import Any

DEBUG = True
SAVE_MAP = True
N = 1


def time_decorator(func=None, *, prec: int = 2):
    def decorator(func):
        def wrapper(*args, **kwargs):
            from time import time

            start = time()
            res = func(*args, **kwargs)
            stop = time()
            print(f"{stop-start:.{prec}f}")
            return res

        return wrapper

    if func is None:
        return decorator
    else:
        return decorator(func)


@time_decorator(prec=3)
def generate_cave(
    size: tuple[int, int],
    generate_ore: bool = False,
    ores_info: str | dict[str, Any] | None = None,
):
    """
    Args:
        size:
            (x,y)
        generate_ore:
            bool
        ores_info:
            json string or dict. "(ORE_NAME)": {"id": int, "size": int}\n
            {"iron":{"id":2, "size": 15},"gold":{"id":3, "size": 7}}\n
            IDs 0 and 1 are reserved.
    """
    types = {"air": 1, "wall": 0}

    width, height = size
    scale = 40
    octaves = 4
    persistence = 0.5
    lacunarity = 2.0
    # менять не буду
    # scale = 5
    # octaves = 4
    # persistence = 0.7
    # lacunarity = 3.0
    #
    # scale = 5
    # octaves = 2
    # persistence = 0.8
    # lacunarity = 5.0

    threshold = 0  # 0 , 0,15
    K = 1.4  # просто коэф. на который умножаются все значения
    sigma = 0.2  # 0.2 , 0.001
    seed = randint(0, 1000)
    ore_chance = 0.01

    x = np.linspace(0, width, width)
    y = np.linspace(0, height, height)
    X, Y = np.meshgrid(x, y)

    Z = np.zeros_like(X)
    for i in range(height):
        for j in range(width):
            nx = X[i, j] / scale
            ny = Y[i, j] / scale
            Z[i, j] = K * noise.snoise2(
                nx,
                ny,
                octaves=octaves,
                persistence=persistence,
                lacunarity=lacunarity,
                base=seed,
            )

    Z_smooth = gaussian_filter(Z, sigma=sigma)
    cave = (Z_smooth > threshold).astype(int)
    # Z_smooth = Z
    # cave = (Z_smooth > threshold).astype(int)
    if generate_ore and ores_info is not None:
        # генерация руды "муравьем"
        cave_with_ores = cave.copy()
        if isinstance(ores_info, str):
            ores_info = json.loads(ores_info)

        for ore_name, ore_info in ores_info.items():
            types[ore_name] = ore_info["id"]

            iters = ore_info["size"]
            wall_pos = np.where(cave_with_ores == types["wall"])
            wall_coords = list(zip(wall_pos[0], wall_pos[1]))
            num_seeds = int(len(wall_coords) * ore_chance / len(ores_info.items()))
            seeds = [choice(wall_coords) for _ in range(num_seeds)]
            for seed in seeds:
                cave_with_ores[seed] = types[ore_name]
                ay, ax = seed
                directions = [(0, 1), (0, -1), (-1, 0), (1, 0)]
                for i in range(iters):
                    dx, dy = choice(directions)
                    nx, ny = ax + dx, ay + dy
                    if 0 <= nx < width and 0 <= ny < height:
                        cave_with_ores[ny, nx] = types[ore_name]
                        ax, ay = nx, ny

    if SAVE_MAP:
        y_coords, x_coords = np.where(cave_with_ores != types["wall"])
        types_ids = cave_with_ores[y_coords, x_coords]
        # data = [
        #     {"x": int(x), "y": int(y), "id": int(tid)}
        #     for x, y, tid in zip(x_coords, y_coords, types_ids)
        # ]
        data = {
            f"{x},{y}": int(tid) for x, y, tid in zip(x_coords, y_coords, types_ids)
        }
        result = {"size": size, "types": types, "data": data}
        with open("testmap.json", "w") as f:
            json.dump(result, f, separators=(",", ":"))

    if DEBUG:
        # region для отладки
        print("Z min:", Z.min())
        print("Z max:", Z.max())
        print("Z mean:", Z.mean())
        print("Z_smooth min:", Z_smooth.min())
        print("Z_smooth max:", Z_smooth.max())
        print("Z_smooth mean:", Z_smooth.mean())
        print("cave sum:", cave.sum())
        # endregion
        plt.figure(figsize=(12, 6))

        # пещера (бинарная карта)
        # гаусом прошлись по шуму
        plt.subplot(1, 3, 1)
        plt.imshow(Z_smooth, cmap="binary", interpolation="nearest")
        plt.colorbar()
        plt.title("Cave(gauss)")
        #  Пещера (гаусс + обрезка всего что ниже threshold)
        # нормально регулируется через threshold и частично сигмой , остальное не дало видимого результата
        plt.subplot(1, 3, 2)
        plt.imshow(cave, cmap="binary", interpolation="nearest")
        plt.colorbar()
        plt.title("Cave 2(gauss+threshold)")
        # пещера с рудами
        plt.subplot(1, 3, 3)
        plt.imshow(cave_with_ores, cmap="terrain")
        plt.colorbar()
        plt.title("Cave 3(cave2+ores)")

        plt.tight_layout()
        plt.show()


for i in range(N):
    generate_cave(
        (400, 400),
        True,
        {
            "iron": {"id": 2, "size": 10},
            "gold": {"id": 3, "size": 5},
            "diamond": {"id": 4, "size": 3},
        },
    )

# region
# noise.pnoise2(
# x/scale, y/scale,
# octaves=octaves,
# persistence=persistence,
# lacunarity=lacunarity,
# repeatx=256,
# repeaty=256,
# base=0)

# iters = 150
# maxlen = 50
# ax, ay = 0,0
# for i in range(iters):

#     f = choice([1,2,3,4])
#     l = randint(1, maxlen)
#     if f == 1:
#         if ay + l < height:
#             for j in range(l):
#                 cave[ay+j, ax] = 1
#             ay+=l
#     if f == 2:
#         if ay - l >= 0:
#             for j in range(l):
#                 cave[ay-j, ax] = 1
#             ay-=l
#     if f == 3:
#         if ax + l < width:
#             for j in range(l):
#                 cave[ay, ax+j] = 1
#             ax+=l
#     if f == 4:
#         if ax - l >= 0:
#             for j in range(l):
#                 cave[ay, ax-j] = 1
#             ax-=l
# for i in range(height):
#     for j in range(width):
#         print(cave[i, j], end=" ")
#     print()
# endregion
