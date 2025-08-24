"""
修改
類型指定
時間處理抽象
狀態機
將不安全的字典換掉

表驅動
線性變換
"""
from Constants import *

from enum import Enum
from enum import auto

class RoleImages(Enum):
    NORMAL = auto()
    HAPPY  = auto()
    SCARED = auto()
    PUSH   = auto()

class RoleState(Enum):
    IDLE    = auto()
    MOVE    = auto()
    RETURN  = auto()
    CONTROL = auto()
    DROP1   = auto()
    DROP2   = auto()
    BOOM    = auto()

class SelfData:
    def __init__(self, x: float, y: float, size: float, angle: float):
        self.x = x
        self.y = y
        self.s = size
        self.a = angle
    
    def is_same(
        self, 
        x: float | None = None,
        y: float | None = None,
        s: float | None = None,
        a: float | None = None,
        rel_tol: float = 1e-9,  # 相對誤差容忍
        abs_tol: float = 0.0,   # 絕對誤差容忍
    ) -> bool:
        
        x = self.x if x is None else x
        y = self.y if y is None else y
        s = self.s if s is None else s
        a = self.a if a is None else a
    
        return all((
            math.isclose(self.x, x, rel_tol=rel_tol, abs_tol=abs_tol),
            math.isclose(self.y, y, rel_tol=rel_tol, abs_tol=abs_tol),
            math.isclose(self.s, s, rel_tol=rel_tol, abs_tol=abs_tol),
            math.isclose(self.a, a, rel_tol=rel_tol, abs_tol=abs_tol),
        ))

class RoleAnime:

    ALLOWED_TRANSITIONS: dict[RoleState, list[RoleState]] = {
        RoleState.IDLE:    [RoleState.CONTROL, RoleState.DROP1, RoleState.BOOM],
        RoleState.MOVE:    [RoleState.IDLE],
        RoleState.RETURN:  [RoleState.IDLE],
        RoleState.CONTROL: [RoleState.IDLE],
        RoleState.DROP1:   [RoleState.DROP2],
        RoleState.DROP2:   [],
        RoleState.BOOM:    [],
    }

    def __init__(self, father) -> None:
        self.father = father

        self.states: dict[RoleState, AnimationState] = {
            RoleState.IDLE:    IdleState(father),
            RoleState.MOVE:    MoveState(father),
            RoleState.RETURN:  IdleState(father),
            RoleState.CONTROL: ControlState(father),
            RoleState.DROP1:   Drop1State(father),
            RoleState.DROP2:   Drop2State(father),
            RoleState.BOOM:    BoomState(father),
        }

        self.img: dict[RoleImages, pygame.Surface] = {
            RoleImages.NORMAL: pygame.image.load(IMG_ROLE_NORMAL_PATH).convert_alpha(),
            RoleImages.HAPPY : pygame.image.load(IMG_ROLE_HAPPY_PATH).convert_alpha(),
            RoleImages.SCARED: pygame.image.load(IMG_ROLE_SCARED_PATH).convert_alpha(),
            RoleImages.PUSH  : pygame.image.load(IMG_ROLE_PUSH_PATH).convert_alpha(),
        }
    
    def enter(self, x, y, size, tile_size, offset_x, offset_y):
        self.self_data: SelfData = SelfData(x, y, size, 0)

        self.tile_size  : int = tile_size
        self.offset_x   : int = offset_x
        self.offset_y   : int = offset_y

        self.remain_time : float = 0

        self.current_state : AnimationState = self.states[RoleState.IDLE]

    def set_state(self, new_state : RoleState) -> None:
        if self.can_go_to(self.current_state.name, new_state):
            if self.current_state:
                self.current_state.exit()
            self.current_state = self.states[new_state]
            self.current_state.enter()
        else:
            print(f"stage: {self.current_state.name} can't change to {new_state}")
    
    def can_go_to(self, current: RoleState, target: RoleState) -> bool:
        return target in self.ALLOWED_TRANSITIONS[current]
    
    def update(self, dt: float) -> None: self.current_state.update(dt)

    def get_role_data(self, x: int, y: int, size: int) -> RoleDrawData: 
        return self.current_state.get_role_data(x, y, size)
    
    @property
    def is_anime(self): return self.current_state.name == RoleState.IDLE

class AnimationState:
    name    : RoleState
    
    def __init__(self, role: RoleAnime) -> None:
        self.role   : RoleAnime = role
        self.timer  : float = 0

        self.tile_size = role.tile_size
        self.offset_x = role.offset_x
        self.offset_y = role.offset_y
        self.self_data = role.self_data

        self.current_img = self.role.img[RoleImages.NORMAL]

    def enter(self) -> None: pass
    def update(self, dt : float) -> None: pass
    def exit(self) -> None: pass

    def get_role_data(self, x: int, y: int, size: int) -> RoleDrawData:
        draw_x = (x - math.ceil(size) // 2) * self.tile_size
        draw_y = (y - math.ceil(size) // 2) * self.tile_size
        return RoleDrawData(
            self.current_img, 
            draw_x + self.offset_x, 
            draw_y + self.offset_y, 
            size * self.tile_size,
            size * self.tile_size,
            0
        )
    
    def timer_tick(self, dt: float) -> bool:
        self.remain_time = max(self.remain_time - dt, 0)
        return self.remain_time == 0
    
    def get_axis_draw_info(self, target: float, current: float, size: float) -> tuple[float, float]:
        delta = min(abs(target - current), 1.0)
        scale = 1 - abs(delta - 0.5) * 2
        visual_scale = 1.0 + (0.5 * scale / size)

        draw_pos = (current - math.ceil(size) // 2) * self.tile_size
        return draw_pos, visual_scale

class IdleState(AnimationState):
    name = RoleState.IDLE

class MoveState(AnimationState):
    ROLE_MOVE_SMOOTHING = 0.3
    ROLE_MOVE_SNAP = 0.01

    name = RoleState.MOVE

    def get_role_data(self, x: int, y: int, size: int) -> RoleDrawData:

        self.self_data.x = self.smooth_to(self.self_data.x, x)
        self.self_data.y = self.smooth_to(self.self_data.y, y)

        if self.self_data.is_same(x, y): self.role.set_state(RoleState.IDLE)
        
        draw_x, scale_x = self.get_axis_draw_info(x, self.self_data.x, size)
        draw_y, scale_y = self.get_axis_draw_info(y, self.self_data.y, size)

        return RoleDrawData(
            self.current_img, 
            draw_x + self.offset_x, 
            draw_y + self.offset_y, 
            size * self.tile_size * scale_x,
            size * self.tile_size * scale_y,
            0
        )
    
    def smooth_to(self, current, target, smoothing=ROLE_MOVE_SMOOTHING, snap=ROLE_MOVE_SNAP) -> float:
        current += (target - current) * smoothing
        if abs(current - target) < snap:
            return target
        return current

class ReturnState(AnimationState):
    name = RoleState.RETURN

    def enter(self) -> None:
        self.current_img = self.role.img[RoleImages.HAPPY]

    def get_role_data(self, x: int, y: int, size: int) -> RoleDrawData:

        self.self_data.x = self.smooth_to(self.self_data.x, x)
        self.self_data.y = self.smooth_to(self.self_data.y, y)
        self.self_data.s = self.smooth_to(self.self_data.s, size)

        draw_x, scale_x = self.get_axis_draw_info(x, self.self_data.x, size)
        draw_y, scale_y = self.get_axis_draw_info(y, self.self_data.y, size)

        if self.self_data.is_same(x, y, size): self.role.set_state(RoleState.IDLE)

        return RoleDrawData(
            self.current_img, 
            draw_x + self.offset_x, 
            draw_y + self.offset_y, 
            self.self_data.s * self.tile_size * scale_x,
            self.self_data.s * self.tile_size * scale_y,
            0
        )
    
    ROLE_MOVE_SMOOTHING = 0.1
    ROLE_MOVE_SNAP = 0.01

    def smooth_to(self, current, target) -> float:
        current += (target - current) * self.ROLE_MOVE_SMOOTHING
        if abs(current - target) < self.ROLE_MOVE_SNAP:
            return target
        return current
    
class ControlState(AnimationState):
    name = RoleState.CONTROL

    def enter(self) -> None:
        self.current_img = RoleImages.PUSH
        self.remain_time = 0.2

    def update(self, dt: float) -> None:
        if self.timer_tick(dt): 
            self.role.set_state(RoleState.IDLE)

class Drop1State(AnimationState):
    name = RoleState.DROP1

    def enter(self) -> None:
        self.current_img = RoleImages.SCARED
        self.remain_time = 0.5

    def update(self, dt: float) -> None:
        if self.timer_tick(dt): 
            self.role.set_state(RoleState.DROP2)

class Drop2State(AnimationState):
    name = RoleState.DROP2

    def enter(self) -> None:
        self.role.img[RoleImages.PUSH]
        self.remain_time = 2

    def update(self, dt: float) -> None:
        if self.timer_tick(dt): 
            # restart
            pass

    def get_role_data(self, x: int, y: int, size: int) -> RoleDrawData:
        self.self_data.s *= 0.9
        self.self_data.a += 10

        draw_x = (self.self_data.x - math.ceil(size) // 2) * self.tile_size + (size-self.self_data.s)*self.tile_size/2
        draw_y = (self.self_data.y - math.ceil(size) // 2) * self.tile_size + (size-self.self_data.s)*self.tile_size/2

        return RoleDrawData(
            self.current_img, 
            draw_x + self.offset_x, 
            draw_y + self.offset_y, 
            self.self_data.s * self.tile_size,
            self.self_data.s * self.tile_size,
            self.self_data.a
        )

class BoomState(AnimationState):
    name = RoleState.BOOM

    def enter(self) -> None:
        self.role.img[RoleImages.SCARED]
        self.remain_time = 1

    def update(self, dt: float) -> None:
        if self.timer_tick(dt): 
            # restart
            pass
    
    def get_role_data(self, x: int, y: int, size: int) -> RoleDrawData:
        self.self_data.s *= 1.1

        draw_x = (self.self_data.x - math.ceil(size) // 2) * self.tile_size + (size-self.self_data.s)*self.tile_size/2
        draw_y = (self.self_data.y - math.ceil(size) // 2) * self.tile_size + (size-self.self_data.s)*self.tile_size/2

        return RoleDrawData(
            self.current_img, 
            draw_x + self.offset_x, 
            draw_y + self.offset_y, 
            self.self_data.s * self.tile_size,
            self.self_data.s * self.tile_size,
            self.self_data.a
        )