import timeit
import random
from typing import Dict

# 模擬動畫狀態
class AnimeState:
    def update(self):
        pass

class StateA(AnimeState): pass

# =========================
# Version with type annotations
# =========================
class VersionTyped:
    def __init__(self, x: float, y: float):
        self.x: float = x
        self.y: float = y
        self.states: Dict[str, AnimeState] = {"A": StateA()}

    @property
    def is_anime(self) -> bool:
        return True
    
    def for_tick(self): 
        for _ in range(10000): self.tick()

    def tick(self):
        _ = self.states["A"]
        _ = self.x
        _ = self.y
        _ = self.is_anime

# =========================
# Version without type annotations
# =========================
class VersionUntyped:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.states = {"A": StateA()}

    @property
    def is_anime(self):
        return True
    
    def for_tick(self): 
        for _ in range(10000): self.tick()

    def tick(self):
        _ = self.states["A"]
        _ = self.x
        _ = self.y
        _ = self.is_anime

# =========================
# 效能測試
# =========================
typed = VersionTyped(1.0, 2.0)
untyped = VersionUntyped(1.0, 2.0)

n = 1_000

print("Typed:", timeit.timeit("typed.for_tick()", globals=globals(), number=n))
print("Untyped:", timeit.timeit("untyped.for_tick()", globals=globals(), number=n))
