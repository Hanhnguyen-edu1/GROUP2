import math
import pygame
import sys
import os
import random
import time

BLACK = (0, 0, 0)

# ================= ĐÁ =================
class Stone:
    def __init__(self, x, y, is_big=False, off_x=None, off_y=None):
        self.x = x
        self.y = y
        self.is_big = is_big
        # Tạo độ lệch ngẫu nhiên nhỏ để các viên đá không đè khít lên nhau
        if not is_big:
            self.off_x = random.randint(-25, 25) if off_x is None else off_x
            self.off_y = random.randint(-25, 25) if off_y is None else off_y
        else:
            self.off_x = 0
            self.off_y = 0

    def draw(self, surface):
        draw_x = self.x + self.off_x
        draw_y = self.y + self.off_y

        if self.is_big:
            # Vẽ quân Quan (Hình elip lớn hơn)
            # Thêm màu vàng đồng hoặc nâu đậm cho sang trọng
            pygame.draw.ellipse(surface, (184, 134, 11), (self.x - 40, self.y - 30, 80, 60))
            pygame.draw.ellipse(surface, BLACK, (self.x - 40, self.y - 30, 80, 60), 3)
        else:
            # Vẽ quân Dân
            # Thêm một chút đổ bóng nhẹ
            pygame.draw.circle(surface, (200, 200, 200), (draw_x + 2, draw_y + 2), 10) 
            pygame.draw.circle(surface, (245, 245, 220), (draw_x, draw_y), 10)
            pygame.draw.circle(surface, BLACK, (draw_x, draw_y), 10, 1)



