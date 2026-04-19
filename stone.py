import math
import pygame
import sys
import os
import random
import time
# ================= ĐÁ =================
class Stone:
    def __init__(self, x, y, is_big=False, off_x=0, off_y=0):
        self.x = x
        self.y = y
        self.is_big = is_big
        self.off_x = off_x
        self.off_y = off_y

    def draw(self, surface):
        draw_x = self.x + self.off_x
        draw_y = self.y + self.off_y

        if self.is_big:
            pygame.draw.ellipse(surface, DARK_WOOD, (self.x-30, self.y-25, 60, 50))
            pygame.draw.ellipse(surface, BLACK, (self.x-35, self.y-30, 70, 60), 3)
        else:
            pygame.draw.circle(surface, (245, 245, 245), (draw_x, draw_y), 11)
            pygame.draw.circle(surface, BLACK, (draw_x, draw_y), 11, 1)




