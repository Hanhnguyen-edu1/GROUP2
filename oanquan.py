import math
from tkinter import SE
import pygame
import sys
import os
import random
import time

import config
from ai import AI
from stone import Stone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

move_sound = None
eat_sound = None
win_sound = None
win_music_path = None


def load_sound(filename):
    path = os.path.join(BASE_DIR, "assets", filename)
    if not os.path.exists(path):
        return None
    return pygame.mixer.Sound(path)


def get_asset_path(filename):
    path = os.path.join(BASE_DIR, "assets", filename)
    return path if os.path.exists(path) else None


def play_win_music():
    if not pygame.mixer.get_init() or not config.is_sound_enabled():
        return
    if not win_music_path:
        if win_sound:
            win_sound.play()
        return

    try:
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
        pygame.mixer.music.load(win_music_path)
        pygame.mixer.music.play(-1)
    except pygame.error:
        if win_sound:
            win_sound.play()


def stop_music():
    if not pygame.mixer.get_init():
        return
    try:
        pygame.mixer.music.stop()
    except pygame.error:
        pass


def play_sound(sound):
    if not config.is_sound_enabled():
        return
    if sound:
        sound.play()


try:
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    move_sound = load_sound("move.wav")
    eat_sound = load_sound("eat.wav")
    win_sound = load_sound("win.wav")
    win_music_path = get_asset_path("win.wav")
except pygame.error:
    pass

# ================= GAME CORE =================
class OAnQuan:
    def __init__(self, game_mode, level = "medium"):
        self.game_mode = game_mode
        self.level = level
        self.player_count = 3 if game_mode == "pvp3" else 2
        self.reset_game()
        self.last_update = pygame.time.get_ticks()
        self.move_delay = 80
        self.last_action_time = 0 # Quan trọng để update_animation chạy
        self.ai_thinking = False
        self.ai_thinking_delay = 500  # Delay suy nghĩ của AI (ms)
        self.last_ai_time = 0
        self.history = [] #undo stack
        self.redo_stack = [] # redo stack
        self.max_redo = 3 #gioi han redo de tranh loi logic
        
    def save_state(self):
        self.history.append({
            "board": self.board.copy(),
            "scores": self.scores.copy(),
            "player": self.current_player
        })
        

        # mỗi lần đi mới → reset redo
        self.redo_stack.clear()

    def undo(self):
        if not self.history or self.animating:
            return

        # lưu vào redo
        self.redo_stack.append({
            "board": self.board.copy(),
            "scores": self.scores.copy(),
            "player": self.current_player
        })
        

        prev = self.history.pop()

        self.board = prev["board"].copy()
        self.scores = prev["scores"].copy()
        self.current_player = prev["player"]
        #reset trang thai
        self.animating = False
        self.hand_stones = 0
        self.current_pit = -1
        self.selected_pit = -1

        # reset time


        self.turn_start_time = pygame.time.get_ticks() # reset time khi undo
        self.update_stones()


    def redo(self):
        if not self.redo_stack or self.animating:
           return

        self.history.append({
            "board": self.board.copy(),
            "scores": self.scores.copy(),
            "player": self.current_player,
            "direction": self.direction
        })

        next_state = self.redo_stack.pop()

        self.board = next_state["board"].copy()
        self.scores = next_state["scores"].copy()
        self.current_player = next_state["player"]
        self.direction = next_state.get("direction", 0)  # Lưu direction nếu cần

        # reset trang thai
        self.animating = False
        self.hand_stones = 0
        self.current_pit = -1
        self.selected_pit = -1

        self.turn_start_time = pygame.time.get_ticks() # reset time khi redo
        self.update_stones()



    def can_use_undo(self):
        return self.game_mode in ("pvp", "pvp3") or (self.game_mode == "pve" and self.level == "easy")

    def reset_game(self):
        if self.game_mode == "pvp3":
            self.board = [10, 6, 6, 6, 6, 6, 6, 5, 5, 4, 4, 10]
            self.scores = [0, 0, 0]
        else:
            self.board = [10, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 10]
            self.scores = [0, 0]
        self.positions = [
            (125, 325), (310, 210), (460, 210), (610, 210), (760, 210), (910, 210),
            (910, 410), (760, 410), (610, 410), (460, 410), (310, 410), (1125, 325)
        ]
        self.stone_offsets = []
        for _ in range(12):
            offsets = []
            for i in range(20):
                off_x = random.randint(-40, 40)
                off_y = random.randint(-30, 30)
                offsets.append((off_x, off_y))
            self.stone_offsets.append(offsets)
        self.current_player = 0
        self.selected_pit = -1
        self.direction = 0
        self.game_over = False
        self.animating = False
        self.hand_stones = 0
        self.ai_thinking = False
        self.update_stones()
        self.last_action_time = pygame.time.get_ticks()
        self.current_pit = -1
        self.turn_start_time = pygame.time.get_ticks()
        self.time_limit = 10 # 10 giay cho moi luot

    def update_stones(self):
        self.stone_list = []

        
        for i, count in enumerate(self.board):
            base_x, base_y = self.positions[i]
            offsets = self.stone_offsets[i]

            if i in [0, 11]:  # ô quan
                if count >= 10:
                    self.stone_list.append(Stone(base_x, base_y, True))
                    for j in range(count - 10):
                        off_x, off_y = offsets[j % len(offsets)]
                        self.stone_list.append(Stone(base_x, base_y, False, off_x, off_y))
                else:
                    for j in range(count):
                        off_x, off_y = offsets[j % len(offsets)]
                        self.stone_list.append(Stone(base_x, base_y, False, off_x, off_y))
            else:
                for j in range(count):
                    off_x, off_y = offsets[j % len(offsets)]
                    self.stone_list.append(Stone(base_x, base_y, False, off_x, off_y))

    def get_valid_pits(self):
        if self.game_mode == "pvp3":
            player_pits = {
                0: [1, 2, 3],
                1: [4, 5, 6],
                2: [7, 8, 9, 10],
            }
            return [i for i in player_pits[self.current_player] if self.board[i] > 0]
        if self.current_player == 0:
            return [i for i in range(1, 6) if self.board[i] > 0]
        return [i for i in range(6, 11) if self.board[i] > 0]

    def start_move(self, pit_index, direction):
        if self.animating or self.board[pit_index] == 0: return
        self.animating = True
        self.hand_stones = self.board[pit_index]
        self.board[pit_index] = 0
        self.current_pit = pit_index
        self.direction = direction
        self.selected_pit = -1
        return True

    def select_next_pit(self, move_right):
        valid_pits = self.get_valid_pits()
        if not valid_pits: return
        if self.selected_pit == -1: self.selected_pit = valid_pits[0]
        else:
            idx = valid_pits.index(self.selected_pit) if self.selected_pit in valid_pits else 0
            self.selected_pit = valid_pits[(idx + (1 if move_right else -1)) % len(valid_pits)]

    def toggle_direction(self):
        self.direction = 1 - self.direction

    def get_direction_name(self):
        return config.tr("direction_right") if self.direction == 0 else config.tr("direction_left")

    def get_direction_color(self):
        return config.CLOCKWISE_COLOR if self.direction == 0 else config.COUNTER_CLOCKWISE_COLOR

    def make_move(self, pit=None):
        if pit is None: pit = self.selected_pit
        if self.animating or pit == -1 or self.board[pit] == 0: return False
        self.save_state()
        self.animating = True
        
        self.hand_stones = self.board[pit]
        self.board[pit] = 0
        self.current_pit = pit
        self.selected_pit = -1
       
        return True

    def ai_move(self):
        valid_moves = [i for i in range(6, 11) if self.board[i] > 0]
        if not valid_moves:
            self.check_must_refill()
            return
        self.ai_thinking = True
        # easy
        if self.level == "easy":
            pit = random.choice(valid_moves)
            direction = random.choice([0, 1])
        # medium
        elif self.level == "medium":
            pit, direction = AI.choose_best_move(self.board)
        # hard
        else:
            pit, direction = AI.choose_minimax_move(self.board, depth=2)    
        self.direction = direction
        self.make_move(pit)
        self.ai_thinking = False

    def update_animation(self):
        if not self.animating:
            if self.game_mode == "pve" and self.current_player == 1 and not self.ai_thinking:
                now = pygame.time.get_ticks()
                if (now - self.turn_start_time) > self.time_limit * 1000:
                    #het gio -> doi luot
                    self.current_player = 1 - self.current_player
                    self.ai_thinking = False
                    self.turn_start_time = now
                if now - self.last_ai_time > self.ai_thinking_delay:
                    self.last_ai_time = now
                    self.ai_move()
            return
     

        current_time = pygame.time.get_ticks()
        if current_time - self.last_action_time > self.move_delay: 
            self.last_action_time = current_time

            if self.hand_stones > 0:
                play_sound(move_sound)
                self.current_pit = (self.current_pit + (1 if self.direction == 0 else 11)) % 12
                self.board[self.current_pit] += 1
                self.hand_stones -= 1
                self.update_stones()
            else:
                next_pit = (self.current_pit + (1 if self.direction == 0 else 11)) % 12

               

                #  Nếu ô tiếp theo có quân bốc đi tiếp
                if self.board[next_pit] > 0 and next_pit not in [0, 11]:    
                    self.hand_stones = self.board[next_pit]
                    self.board[next_pit] = 0
                    self.current_pit = next_pit
                    self.update_stones()
                #truong hop tiep theo la o quan -> ket thuc luot
                elif next_pit in [0,11]:
                    self.animating = False
                    self.finish_turn()

                # Nếu ô trống  xét ăn
                else:
                    self.process_eating(next_pit)

                    # # Nếu 2 ô trống liên tiếp dừng
                    # if self.board[target_pit] == 0:
                    #     self.animating = False
                    #     self.finish_turn()
                    #     return

                    # if next_pit in [0, 11] and self.board[next_pit] > 0:
                    #     self.animating = False
                    #     self.finish_turn()
                    #     return

                    # # ĂN quân
                    # self.scores[self.current_player] += self.board[target_pit]
                    # if eat_sound:
                    #     eat_sound.play()
                    # if target_pit == 0:
                    #     self.quan1_eat_effect = 30
                    # elif target_pit == 11:
                    #     self.quan2_eat_effect = 30
                        
                    # self.board[target_pit] = 0
                    # self.update_stones()

                    # #Check game over ngay
                    # if self.board[0] == 0 and self.board[11] == 0:
                    #     self.game_over = True
                    #     if win_sound:
                    #         win_sound.play()
                    #     return

                    # # pipSau khi ăn →dừng luôn (đúng luật bạn)
                    # next_check = (target_pit + (1 if self.direction == 0 else 11)) % 12
                    # next_check = (next_check + (1 if self.direction == 0 else 11)) % 12
                    # if self.board[next_check] == 0:
                    #     self.animating = False
                    #     self.finish_turn()
                    #     return
                    # else:
                    #     self.animating = False
                    #     self.finish_turn()
    
    def undo(self):
        if not self.history or self.animating:
            return

        # Lưu trạng thái hiện tại vào redo trước khi quay lại
        self.redo_stack.append({
            "board": self.board.copy(),
            "scores": self.scores.copy(),
            "player": self.current_player,
            "direction": self.direction
        })

        prev = self.history.pop()
        self.board = prev["board"].copy()
        self.scores = prev["scores"].copy()
        self.current_player = prev["player"]
        self.direction = prev.get("direction", 0)

        # Reset trạng thái về bình thường
        self.animating = False
        self.hand_stones = 0
        self.current_pit = -1
        self.selected_pit = -1
        self.turn_start_time = pygame.time.get_ticks()
        self.update_stones()

    def process_eating(self, empty_pit):
        """Hàm xử lý ăn quân liên hoàn chuẩn luật"""
        target_pit = (empty_pit + (1 if self.direction == 0 else 11)) % 12
        
        # Nếu ô mục tiêu có quân thì ăn
        if self.board[target_pit] > 0:
            self.scores[self.current_player] += self.board[target_pit]
            self.board[target_pit] = 0
            
            play_sound(eat_sound)
            
            self.update_stones()
            
            # Sau khi ăn, kiểm tra ô tiếp theo để xem có ăn liên hoàn được không
            next_empty_check = (target_pit + (1 if self.direction == 0 else 11)) % 12
            
            # LUẬT: Nếu sau ô vừa ăn lại là một ô trống, tiếp tục xét ăn ô tiếp theo
            if self.board[next_empty_check] == 0:
                self.process_eating(next_empty_check)
            else:
                # Nếu ô tiếp theo có quân -> Dừng lượt theo luật
                self.animating = False
                self.finish_turn()
        else:
            # Gặp 2 ô trống liên tiếp hoặc ô quan trống -> Dừng lượt
            self.animating = False
            self.finish_turn() 

    def finish_turn(self):
        if self.check_game_over():
            self.game_over = True
            play_win_music()
            print(f"Game over! Scores: {self.scores}")
        else:
            self.current_player = (self.current_player + 1) % self.player_count
            self.check_must_refill()
            self.last_ai_time = pygame.time.get_ticks()
            self.turn_start_time = pygame.time.get_ticks()

    def check_game_over(self):
        if self.board[0] == 0 and self.board[11] == 0:
            if self.game_mode == "pvp3":
                self.scores[0] += sum(self.board[i] for i in [1, 2, 3])
                self.scores[1] += sum(self.board[i] for i in [4, 5, 6])
                self.scores[2] += sum(self.board[i] for i in [7, 8, 9, 10])
            else:
                self.scores[0] += sum(self.board[1:6])
                self.scores[1] += sum(self.board[6:11])
            for i in range(1, 11):
                self.board[i] = 0
            self.update_stones()
            return True
        return False

    def check_must_refill(self):
        if self.game_mode == "pvp3":
            player_pits = {
                0: [1, 2, 3],
                1: [4, 5, 6],
                2: [7, 8, 9, 10],
            }
            pits = player_pits[self.current_player]
        else:
            pits = range(1, 6) if self.current_player == 0 else range(6, 11)
        if sum(self.board[i] for i in pits) == 0:
            if self.board[0] > 0 or self.board[11] > 0:
                for i in pits: 
                    self.board[i] = 1
                self.scores[self.current_player] -= len(list(pits))
                self.update_stones()
