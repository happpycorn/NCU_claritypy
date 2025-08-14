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

class RoleImages:
    NORMAL = pygame.image.load(IMG_ROLE_NORMAL_PATH).convert_alpha()
    HAPPY  = pygame.image.load(IMG_ROLE_HAPPY_PATH).convert_alpha()
    SCARED = pygame.image.load(IMG_ROLE_SCARED_PATH).convert_alpha()
    PUSH   = pygame.image.load(IMG_ROLE_PUSH_PATH).convert_alpha()

class RoleState(Enum):
    IDLE    = "idle"
    MOVE    = "move"
    RETURN  = "return"
    CONTROL = "control"
    DROP1   = "drop1"
    DROP2   = "drop2"
    BOOM    = "boom"

class RoleAnime:

    ALLOWED_TRANSITIONS = {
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

        self.states = {
            RoleState.IDLE:    IdleState(father),
            RoleState.MOVE:    MoveState(father),
            RoleState.RETURN:  IdleState(father),
            RoleState.CONTROL: ControlState(father),
            RoleState.DROP1:   Drop1State(father),
            RoleState.DROP2:   Drop2State(father),
            RoleState.BOOM:    BoomState(father),
        }
    
    def enter(self, x, y, size, tile_size, offset_x, offset_y):
        self.self_data = [x, y, size, 0] # angle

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
    
    def update(self, dt): self.current_state.update(dt)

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

        self.current_img = RoleImages.NORMAL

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

        self.self_data[0] = self.smooth_to(self.self_data[0], x)
        self.self_data[1] = self.smooth_to(self.self_data[1], y)

        if self.self_data[0] == x and self.self_data[1] == y: 
            self.role.set_state(RoleState.IDLE)
        
        draw_x, scale_x = self.get_axis_draw_info(x, self.self_data[0], size)
        draw_y, scale_y = self.get_axis_draw_info(y, self.self_data[1], size)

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
    ROLE_MOVE_SMOOTHING = 0.3
    ROLE_MOVE_SNAP = 0.01
    name = RoleState.RETURN

    def enter(self) -> None:
        self.current_img = RoleImages.HAPPY

    def get_role_data(self, x: int, y: int, size: int) -> RoleDrawData:

        transpot_speed = 0.1
        self.self_data[0] = self.smooth_to(self.self_data[0], x, transpot_speed)
        self.self_data[1] = self.smooth_to(self.self_data[1], y, transpot_speed)
        self.self_data[2] = self.smooth_to(self.self_data[2], y, transpot_speed)

        if self.self_data[0] == x and self.self_data[1] == y and self.self_data[2] == size:
            self.role.set_state(RoleState.IDLE)
        
        draw_x, scale_x = self.get_axis_draw_info(x, self.self_data[0], size)
        draw_y, scale_y = self.get_axis_draw_info(y, self.self_data[1], size)

        return RoleDrawData(
            self.current_img, 
            draw_x + self.offset_x, 
            draw_y + self.offset_y, 
            self.self_data[2] * self.tile_size * scale_x,
            self.self_data[2] * self.tile_size * scale_y,
            0
        )
    
    def smooth_to(self, current, target, smoothing=ROLE_MOVE_SMOOTHING, snap=ROLE_MOVE_SNAP) -> float:
        current += (target - current) * smoothing
        if abs(current - target) < snap:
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
        self.current_img = RoleImages.PUSH
        self.remain_time = 2

    def update(self, dt: float) -> None:
        if self.timer_tick(dt): 
            # restart
            pass

    def get_role_data(self, x: int, y: int, size: int) -> RoleDrawData:
        self.self_data[2] *= 0.9
        self.self_data[3] += 10

        draw_x = (self.self_data[0] - math.ceil(size) // 2) * self.tile_size + (size-self.self_data[2])*self.tile_size/2
        draw_y = (self.self_data[1] - math.ceil(size) // 2) * self.tile_size + (size-self.self_data[2])*self.tile_size/2

        return RoleDrawData(
            self.current_img, 
            draw_x + self.offset_x, 
            draw_y + self.offset_y, 
            self.self_data[2] * self.tile_size,
            self.self_data[2] * self.tile_size,
            self.self_data[3]
        )

class BoomState(AnimationState):
    name = RoleState.BOOM

    def enter(self) -> None:
        self.current_img = RoleImages.SCARED
        self.remain_time = 1

    def update(self, dt: float) -> None:
        if self.timer_tick(dt): 
            # restart
            pass
    
    def get_role_data(self, x: int, y: int, size: int) -> RoleDrawData:
        self.self_data[2] *= 1.1

        draw_x = (self.self_data[0] - math.ceil(size) // 2) * self.tile_size + (size-self.self_data[2])*self.tile_size/2
        draw_y = (self.self_data[1] - math.ceil(size) // 2) * self.tile_size + (size-self.self_data[2])*self.tile_size/2

        return RoleDrawData(
            self.current_img, 
            draw_x + self.offset_x, 
            draw_y + self.offset_y, 
            self.self_data[2] * self.tile_size,
            self.self_data[2] * self.tile_size,
            self.self_data[3]
        )