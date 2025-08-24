import timeit
import random

# ---------------------------
# 傳統 if-elif-else 實作
# ---------------------------
def bench_if_else(n):
    state = "state_1"
    for _ in range(n*1000):
        # 隨機切換狀態
        state = random.choice(["state_1", "state_2", "state_3"])
        
        # 判斷動作
        if state == "state_1":
            x = 1+2
        elif state == "state_2":
            x = 2+3
        elif state == "state_3":
            x = 3+4
        else:
            x = 0

# ---------------------------
# 字典 + 多態狀態函式
# ---------------------------
class AnimeState:
    def enter(self) -> None: pass

class StateA(AnimeState):
    def enter(self) -> None:
        x = 1+2

class StateB(AnimeState):
    def enter(self) -> None:
        x = 2+3

class StateC(AnimeState):
    def enter(self) -> None:
        x = 3+4

states = {
    "state_1": StateA(),
    "state_2": StateB(),
    "state_3": StateC(),
}

def bench_dict_objects(n):
    state = states["state_1"]
    for _ in range(n*1000):
        # 隨機切換狀態
        state_key = random.choice(["state_1", "state_2", "state_3"])
        state = states[state_key]
        state.enter()

# ---------------------------
# 執行測試
# ---------------------------
n = 1_000
print("If-elif-else:", timeit.timeit("bench_if_else(n)", globals=globals(), number=1))
print("Dict + object:", timeit.timeit("bench_dict_objects(n)", globals=globals(), number=1))
