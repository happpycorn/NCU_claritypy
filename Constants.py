import math
import pygame
from dataclasses import dataclass
from typing import ClassVar
from enum import Enum

import os
import sys

def resource_path(relative_path):
    base_path = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(base_path, relative_path)

IMG_ROLE_NORMAL_PATH : str = resource_path("assets/images/Role_Normal.png")
IMG_ROLE_HAPPY_PATH : str = resource_path("assets/images/Role_Happy.png")
IMG_ROLE_SCARED_PATH : str = resource_path("assets/images/Role_Scared.png")
IMG_ROLE_PUSH_PATH : str = resource_path("assets/images/Role_Push.png")

@dataclass
class RoleDrawData:
    img: pygame.Surface
    x: float
    y: float
    w: float
    h: float
    angle: float