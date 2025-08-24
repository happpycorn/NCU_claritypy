import timeit
import random

# 測試數據
def random_input():
    dt = random.uniform(0.01, 0.03)  # 模擬 frame time
    is_animes = {
        "state_1": random.choice([True, False]),
        "state_2": random.choice([True, False]),
        "state_3": random.choice([True, False])
    }
    img_anime_time = random.uniform(0.0, 10.0)
    return dt, is_animes, img_anime_time

# -------------------------
# 寫法 1：原始版本
# -------------------------
def version_1(dt, is_animes, img_anime_time):
    if is_animes["state_1"]:
        img_anime_time = max(img_anime_time - dt, 0)
        if img_anime_time == 0:
            pass
    if is_animes["state_2"]:
        img_anime_time = max(img_anime_time - dt, 0)
        if img_anime_time == 0:
            pass
    if is_animes["state_3"]:
        img_anime_time = max(img_anime_time - dt, 0)
        if img_anime_time == 0:
            pass
    return img_anime_time

# -------------------------
# 寫法 2：函式抽取版本
# -------------------------
def time_tick_control(dt, img_anime_time):
    img_anime_time = max(img_anime_time - dt, 0)
    return img_anime_time, (img_anime_time == 0)

def version_2(dt, is_animes, img_anime_time):
    if is_animes["state_1"]:
        img_anime_time, zero = time_tick_control(dt, img_anime_time)
        if zero:
            pass
    if is_animes["state_2"]:
        img_anime_time, zero = time_tick_control(dt, img_anime_time)
        if zero:
            pass
    if is_animes["state_3"]:
        img_anime_time, zero = time_tick_control(dt, img_anime_time)
        if zero:
            pass
    return img_anime_time

# -------------------------
# 效能測試包裝
# -------------------------
def bench_version_1():
    for _ in range(1000):  # 每次呼叫處理 1000 筆隨機輸入
        dt, is_animes, img_anime_time = random_input()
        version_1(dt, is_animes, img_anime_time)

def bench_version_2():
    for _ in range(1000):
        dt, is_animes, img_anime_time = random_input()
        version_2(dt, is_animes, img_anime_time)

# -------------------------
# 執行測試
# -------------------------
print("Version 1:", timeit.timeit("bench_version_1()", globals=globals(), number=1000))
print("Version 2:", timeit.timeit("bench_version_2()", globals=globals(), number=1000))
