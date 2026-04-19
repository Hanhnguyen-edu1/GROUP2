import math
import pygame
import sys
import os
import random
import time

pygame.init()
pygame.mixer.init()

# Màn hình
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Ô Ăn Quan")

# Màu
WOOD = (210, 180, 140)
DARK_WOOD = (139, 69, 19)
STONE = (60,60,60)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GOLD = (218,165,32)
P1_COLOR = (100, 150, 255)  # Player 1 (trên)
P2_COLOR = (255, 100, 100)  # Player 2 (dưới) 
AI_COLOR = (255, 200, 100)  # AI
SELECTED_COLOR = (255, 255, 100)
CLOCKWISE_COLOR = (255, 100, 100)
COUNTER_CLOCKWISE_COLOR = (100, 255, 100)

# Font
font_path = "BeVietnamPro-Black.ttf"
try:
    font_title = pygame.font.Font(font_path, 60)
    font_score = pygame.font.Font(font_path, 30)
    font_small = pygame.font.Font(font_path, 20)
    font_symbol = pygame.font.SysFont("Segoe UI Symbol", 20)
    print("Đã load font!")
except:
    font_title = pygame.font.SysFont("arial", 60, bold=True)
    font_score = pygame.font.SysFont("arial", 30, bold=True)
    font_small = pygame.font.SysFont("arial", 20, bold=True)
    font_symbol = pygame.font.SysFont("Segoe UI Symbol", 20)
    print("Đã load font!")

# Load background
background = None
if os.path.exists("background.jpg"):
    try:
        background = pygame.image.load("background.jpg")
        background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))
        print("Đã load ảnh nền!")
    except:
        print("Không load được background.jpg")


# Load sound
def load_sound(path):
    if os.path.exists(path):
        return pygame.mixer.Sound(path)
    return None
move_sound = load_sound("move.wav")
eat_sound = load_sound("eat.wav")
win_sound = load_sound("win.wav")

# ================= AI THÔNG MINH =================
class AI:
    @staticmethod
    def simulate(board, pit, direction):
        temp = board.copy()
        stones = temp[pit]
        temp[pit] = 0
        current = pit
        score = 0

        # RẢI
        while stones > 0:
            step = 1 if direction == 0 else -1
            current = (current + step) % 12
            temp[current] += 1
            stones -= 1

        #  Xử lý sau khi rải
        while True:
            next_pit = (current + (1 if direction == 0 else 11)) % 12

            # Gặp ô quan có quân → dừng
            if next_pit in [0, 11] and temp[next_pit] > 0:
                break

            # Nếu có quân → bốc đi tiếp
            if temp[next_pit] > 0:
                stones = temp[next_pit]
                temp[next_pit] = 0
                current = next_pit

                while stones > 0:
                    current = (current + (1 if direction == 0 else 11)) % 12
                    temp[current] += 1
                    stones -= 1
                continue

            #  Nếu ô trống → xét ăn
            target = (next_pit + (1 if direction == 0 else 11)) % 12

            #  2 ô trống → dừng
            if temp[target] == 0:
                break

            #  Nếu là ô quan → dừng
            if target in [0, 11] and temp[target] > 0:
                break

            #  ĂN (1 lần rồi dừng)
            score += temp[target]
            if target in [0,11]:
                score += 20
            temp[target] = 0
            break

        return temp, score

    @staticmethod
    def evaluate(board, score_gain):
        ai_side = sum(board[6:11])
        player_side = sum(board[1:6])
        score = score_gain * 3 + ai_side - player_side
        #uu tien lam rong o quan
        if board[0] == 0:
            score += 15
        if board[11] == 0:
            score += 15
        return score

    @staticmethod
    def choose_best_move(board):
        best_score = -999
        best_move = None

        for pit in range(6, 11):
            if board[pit] == 0:
                continue

            for direction in [0, 1]:
                new_board, gain = AI.simulate(board, pit, direction)
                if new_board[0] == 0 and new_board[11] == 0:
                    return (pit, direction)  # Đi ngay nếu ăn hết quan)

                score = AI.evaluate(new_board, gain)

                #  Né bị ăn ngược
                worst_case = 999
                for p_pit in range(1, 6):
                    if new_board[p_pit] == 0:
                        continue
                    for p_dir in [0, 1]:
                        _, p_gain = AI.simulate(new_board, p_pit, p_dir)
                        worst_case = min(worst_case, p_gain)

                score -= worst_case * 2

                if score > best_score:
                    best_score = score
                    best_move = (pit, direction)

        if best_move:
            return best_move

        valid = [i for i in range(6, 11) if board[i] > 0]
        if valid:
            return random.choice(valid), random.choice([0, 1])
        return 6, 0
        
    @staticmethod
    def minimax(board, depth, maximizing, alpha, beta):
        # Điều kiện dừng
        if depth == 0 or (board[0] == 0 and board[11] == 0):
            return AI.evaluate(board, 0)

        if maximizing:
            max_eval = -9999
            for pit in range(6, 11):  # AI
                if board[pit] == 0:
                    continue
                for direction in [0, 1]:
                    new_board, gain = AI.simulate(board, pit, direction)
                    eval = AI.minimax(new_board, depth - 1, False, alpha, beta)
                    eval += gain * 3

                    max_eval = max(max_eval, eval)
                    alpha = max(alpha, eval)
                    if beta <= alpha:
                        break
            return max_eval

        else:
            min_eval = 9999
            for pit in range(1, 6):  # Player
                if board[pit] == 0:
                    continue
                for direction in [0, 1]:
                    new_board, gain = AI.simulate(board, pit, direction)
                    eval = AI.minimax(new_board, depth - 1, True, alpha, beta)
                    eval -= gain * 3

                    min_eval = min(min_eval, eval)
                    beta = min(beta, eval)
                    if beta <= alpha:
                        break
            return min_eval

    # tao ham nuoc di bang minimax (dung cho level hard)
    @staticmethod
    def choose_minimax_move(board, depth=2):
        best_score = -9999
        best_move = None

        for pit in range(6, 11):
            if board[pit] == 0:
                continue

            for direction in [0, 1]:
                new_board, gain = AI.simulate(board, pit, direction)

                score = AI.minimax(new_board, depth - 1, False, -9999, 9999)
                score += gain * 3

                if score > best_score:
                    best_score = score
                    best_move = (pit, direction)

        return best_move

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






