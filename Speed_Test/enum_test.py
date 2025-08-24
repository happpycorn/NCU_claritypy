import timeit
import random
from enum import Enum, auto

# ---------------------------
# 定義 Enum 與字典
# ---------------------------
class RoleState(Enum):
    IDLE    = auto()
    MOVE    = auto()
    RETURN  = auto()
    CONTROL = auto()
    DROP1   = auto()
    DROP2   = auto()
    BOOM    = auto()

# 模擬值
dummy_value = 123

states_enum = {
    RoleState.IDLE:    dummy_value,
    RoleState.MOVE:    dummy_value,
    RoleState.RETURN:  dummy_value,
    RoleState.CONTROL: dummy_value,
    RoleState.DROP1:   dummy_value,
    RoleState.DROP2:   dummy_value,
    RoleState.BOOM:    dummy_value,
}

states_str = {
    "IDLE":    dummy_value,
    "MOVE":    dummy_value,
    "RETURN":  dummy_value,
    "CONTROL": dummy_value,
    "DROP1":   dummy_value,
    "DROP2":   dummy_value,
    "BOOM":    dummy_value,
}

# ---------------------------
# 隨機輸入生成
# ---------------------------
def random_enum_input():
    return random.choice(list(RoleState))

def random_str_input():
    return random.choice(list(states_str.keys()))

# ---------------------------
# 只測字典查找
# ---------------------------
def bench_enum():
    for _ in range(1000):
        _ = states_enum[random_enum_input()]

def bench_str():
    for _ in range(1000):
        _ = states_str[random_str_input()]

# ---------------------------
# 執行測試
# ---------------------------
n = 1000
print("Enum dict:", timeit.timeit("bench_enum()", globals=globals(), number=n))
print("Str dict: ", timeit.timeit("bench_str()", globals=globals(), number=n))
