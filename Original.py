from Constants import *

class RoleAnime:
    ROLE_MOVE_SMOOTHING = 0.3
    ROLE_MOVE_SNAP = 0.01

    def __init__(self, father) -> None:
        self.father = father

        self.role_images = {
            "normal": pygame.image.load(IMG_ROLE_NORMAL_PATH).convert_alpha(),
            "happy" : pygame.image.load(IMG_ROLE_HAPPY_PATH).convert_alpha(),
            "scared": pygame.image.load(IMG_ROLE_SCARED_PATH).convert_alpha(),
            "push"  : pygame.image.load(IMG_ROLE_PUSH_PATH).convert_alpha(),
        }
    
    def enter(self, x, y, size, tile_size, offset_x, offset_y):
        self.draw_x = x
        self.draw_y = y
        self.size = size
        self.angle = 0

        self.tile_size = tile_size
        self.offset_x = offset_x
        self.offset_y = offset_y

        self.is_animes = {
            "move" : False,
            "return" : False,
            "control" : False,
            "drop1" : False,
            "drop2" : False,
            "drop3" : False,
            "boom1" : False,
            "boom2" : False,
        }

        self.img_anime_time = 0

        self.current_img = self.role_images["normal"]
    
    def update(self, dt):
        if self.is_animes["control"]:
            self.img_anime_time = max(self.img_anime_time-dt, 0)
            if self.img_anime_time == 0: 
                self.is_animes["control"] = False
                self.current_img = self.role_images["normal"]
        if self.is_animes["drop1"] and not self.is_animes["drop2"]:
            self.img_anime_time = max(self.img_anime_time-dt, 0)
            if self.img_anime_time == 0: 
                self.is_animes["drop2"] = True
                self.current_img = self.role_images["push"]
                self.img_anime_time = 2
        if self.is_animes["drop2"]:
            self.img_anime_time = max(self.img_anime_time-dt, 0)
            if self.img_anime_time == 0: 
                self.is_animes["drop3"] = True
                self.current_img = self.role_images["push"]
        if self.is_animes["boom1"]:
            self.img_anime_time = max(self.img_anime_time-dt, 0)
            print(self.is_animes["boom1"], self.is_animes["boom2"], self.img_anime_time)
            if self.img_anime_time == 0: 
                self.is_animes["boom2"] = True
                self.current_img = self.role_images["normal"]
    
    def control_anime(self):
        self.is_animes["control"] = True
        self.img_anime_time = 0.2
        self.current_img = self.role_images["push"]
    
    def drop_anime(self) -> bool:
        if self.is_animes["drop1"] and self.is_animes["drop2"] and self.is_animes["drop3"]:
            return True
        elif not self.is_animes["drop1"]:
            self.is_animes["drop1"] = True
            self.img_anime_time = 0.5
            self.current_img = self.role_images["scared"]
            self.is_animes["move"] = True
        return False
    
    def boom_anime(self) -> bool:
        print(self.is_animes["boom1"] and self.is_animes["boom2"])
        if self.is_animes["boom1"] and self.is_animes["boom2"]:
            return True
        elif not self.is_animes["boom1"]:
            self.is_animes["boom1"] = True
            self.img_anime_time = 1
            self.current_img = self.role_images["scared"]
            self.is_animes["move"] = True
        return False

    @property
    def is_anime(self): return any(i for i in self.is_animes.values())

    def get_role_data(self, x: int, y: int, size: int) -> dict:
        size_in_px = self.tile_size * self.size

        if self.is_animes["return"]:
            self.return_anime(x, y, size)

            size_in_px = self.tile_size * self.size
            draw_x, scale_x = self.get_axis_draw_info(x, self.draw_x, self.size, self.offset_x)
            draw_y, scale_y = self.get_axis_draw_info(y, self.draw_y, self.size, self.offset_y)
            draw_w = size_in_px * scale_x
            draw_h = size_in_px * scale_y

        elif self.is_animes["move"]: 
            self.move(x, y)
        
            draw_x, scale_x = self.get_axis_draw_info(x, self.draw_x, self.size, self.offset_x)
            draw_y, scale_y = self.get_axis_draw_info(y, self.draw_y, self.size, self.offset_y)
            draw_w = size_in_px * scale_x
            draw_h = size_in_px * scale_y
        
        elif self.is_animes["drop2"]:
            self.drop()

            draw_x = (self.draw_x - math.ceil(size) // 2) * self.tile_size + self.offset_x + (size-self.size)*self.tile_size/2
            draw_y = (self.draw_y - math.ceil(size) // 2) * self.tile_size + self.offset_y + (size-self.size)*self.tile_size/2
            draw_w = size_in_px
            draw_h = size_in_px

        elif self.is_animes["boom1"]:
            self.boom()

            draw_x = (self.draw_x - math.ceil(size) // 2) * self.tile_size + self.offset_x + (size-self.size)*self.tile_size/2
            draw_y = (self.draw_y - math.ceil(size) // 2) * self.tile_size + self.offset_y + (size-self.size)*self.tile_size/2
            draw_w = size_in_px
            draw_h = size_in_px
        
        else:
            draw_x, scale_x = self.get_axis_draw_info(x, self.draw_x, self.size, self.offset_x)
            draw_y, scale_y = self.get_axis_draw_info(y, self.draw_y, self.size, self.offset_y)
            draw_w = size_in_px * scale_x
            draw_h = size_in_px * scale_y

        return {
            "img" : self.current_img,
            "x" : draw_x, 
            "y" : draw_y, 
            "w" : draw_w, 
            "h" : draw_h,
            "angle" : self.angle,
        }

    def drop(self) -> None:
        self.angle += 10
        self.size *= 0.9

    def boom(self) -> None:
        self.size *= 1.1

    def move(self, x: int, y: int) -> None:
        self.draw_x = self.smooth_to(self.draw_x, x)
        self.draw_y = self.smooth_to(self.draw_y, y)

        if self.draw_x == x and self.draw_y == y:
            self.is_animes["move"] = False
    
    def return_anime(self, x: int, y: int, size: float) -> None:
        transpot_speed = 0.1
        self.draw_x = self.smooth_to(self.draw_x, x, transpot_speed)
        self.draw_y = self.smooth_to(self.draw_y, y, transpot_speed)
        self.size = self.smooth_to(self.size, size, transpot_speed)
        self.current_img = self.role_images["happy"]

        if self.draw_x == x and self.draw_y == y and self.size == size:
            self.is_animes["return"] = False
            self.current_img = self.role_images["normal"]

    def smooth_to(self, current, target, smoothing=ROLE_MOVE_SMOOTHING, snap=ROLE_MOVE_SNAP):
        current += (target - current) * smoothing
        if abs(current - target) < snap:
            return target
        return current
    
    def get_axis_draw_info(self, target: float, current: float, size: float, offset: float) -> tuple[float, float]:
        delta = min(abs(target - current), 1.0)
        scale = 1 - abs(delta - 0.5) * 2
        visual_scale = 1.0 + (0.5 * scale / size)

        draw_pos = (current - math.ceil(size) // 2) * self.tile_size + offset
        return draw_pos, visual_scale