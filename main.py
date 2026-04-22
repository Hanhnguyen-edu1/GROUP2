import os
import sys

import pygame

from config import SCREEN_HEIGHT, SCREEN_WIDTH
from game import Game


def load_background(screen):
    for path in (
        os.path.join("assets", "background.jpg"),
        os.path.join("assets", "hinhnen.jpg"),
        "background.jpg",
    ):
        if not os.path.exists(path):
            continue

        try:
            image = pygame.image.load(path).convert()
            return pygame.transform.scale(image, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except pygame.error as exc:
            print(f"Khong the load anh nen {path}: {exc}")

    return None


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("O An Quan")

    background = load_background(screen)
    Game(screen, background).run()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()