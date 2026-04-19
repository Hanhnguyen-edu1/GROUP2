import math
import pygame
import sys
import os
import random
import time
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np

pygame.init()
pygame.mixer.init()
from game import Game

class Main:
    def __init__(self):
        # tạo game
        self.game = Game()

    def run(self):
        # chạy game
        self.game.run()


if __name__ == "__main__":
    app = Main()
    app.run()




