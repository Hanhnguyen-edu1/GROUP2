import pygame      # Thư viện chính để làm game (vẽ màn hình, xử lý sự kiện)
import sys         # Dùng để thoát chương trình (sys.exit)
import os          # Dùng để xử lý đường dẫn file (nếu bạn có load ảnh, âm thanh)
import random      # Dùng cho AI (chọn ngẫu nhiên) và Oẳn tù tì
import time        # Dùng để xử lý các khoảng trễ hoặc tính thời gian
import math        # Dùng để tính toán tọa độ (nếu vẽ các hạt theo vòng tròn)
import copy        # CỰC KỲ QUAN TRỌNG: Dùng để sao chép bàn cờ cho AI tính toán
class AI:
    @staticmethod
    def simulate(board, pit, direction):
        temp = board.copy()
        stones = temp[pit]
        temp[pit] = 0
        current = pit
        score = 0

        # RẢI QUÂN
        while stones > 0:
            step = 1 if direction == 0 else -1
            current = (current + step) % 12
            temp[current] += 1
            stones -= 1

        # XỬ LÝ SAU KHI RẢI
        while True:
            # Ô tiếp theo sau ô vừa rải viên cuối cùng
            next_pit = (current + (1 if direction == 0 else 11)) % 12

            # TRƯỜNG HỢP 1: Gặp ô Quan có quân -> Dừng lại
            if next_pit in [0, 11] and temp[next_pit] > 0:
                break

            # TRƯỜNG HỢP 2: Ô tiếp theo có dân -> Bốc lên rải tiếp
            if temp[next_pit] > 0 and next_pit not in [0, 11]:
                stones = temp[next_pit]
                temp[next_pit] = 0
                current = next_pit
                while stones > 0:
                    current = (current + (1 if direction == 0 else 11)) % 12
                    temp[current] += 1
                    stones -= 1
                continue # Sau khi rải xong lại quay lại vòng while kiểm tra tiếp

            # TRƯỜNG HỢP 3: Ô tiếp theo là ô trống -> Xét ăn
            if temp[next_pit] == 0:
                # Ô mục tiêu để ăn
                target = (next_pit + (1 if direction == 0 else 11)) % 12
                
                # Nếu ô mục tiêu có quân -> ĂN
                if temp[target] > 0:
                    while temp[target] > 0 and temp[next_pit] == 0:
                        score += temp[target]
                        # Thưởng thêm nếu ăn được Quan
                        if target in [0, 11]: score += 10 
                        
                        temp[target] = 0
                        # Kiểm tra ăn liên hoàn: cách 1 ô trống ăn tiếp ô sau
                        next_pit = (target + (1 if direction == 0 else 11)) % 12
                        target = (next_pit + (1 if direction == 0 else 11)) % 12
                    break
                else:
                    # 2 ô trống liên tiếp -> Dừng
                    break
        return temp, score

    @staticmethod
    def evaluate(board, score_gain):
        ai_side = sum(board[6:11])
        player_side = sum(board[1:6])
        
        # Điểm số dựa trên: Quân ăn được + Quân trên hàng mình - Quân hàng đối phương
        # Hệ số 5 cho score_gain để AI ưu tiên việc ăn quân hơn là giữ quân trên hàng
        score = score_gain * 5 + ai_side - player_side
        
        # Nếu AI hết quân ở hàng (phải refill -5) -> Trừ điểm nặng
        if ai_side == 0 and (board[0] > 0 or board[11] > 0):
            score -= 10
            
        # Ưu tiên làm trống ô Quan (để kết thúc game khi đang thắng)
        if board[0] == 0: score += 15
        if board[11] == 0: score += 15
        
        return score

    @staticmethod
    def minimax(board, depth, maximizing, alpha, beta):
        if depth == 0 or (board[0] == 0 and board[11] == 0):
            return AI.evaluate(board, 0)

        if maximizing:
            max_eval = -float('inf')
            for pit in range(6, 11):
                if board[pit] == 0: continue
                for direction in [0, 1]:
                    new_board, gain = AI.simulate(board, pit, direction)
                    eval = AI.minimax(new_board, depth - 1, False, alpha, beta)
                    eval += gain * 4 # Cộng dồn lợi thế ăn quân
                    max_eval = max(max_eval, eval)
                    alpha = max(alpha, eval)
                    if beta <= alpha: break
            return max_eval
        else:
            min_eval = float('inf')
            for pit in range(1, 6):
                if board[pit] == 0: continue
                for direction in [0, 1]:
                    new_board, gain = AI.simulate(board, pit, direction)
                    eval = AI.minimax(new_board, depth - 1, True, alpha, beta)
                    eval -= gain * 4
                    min_eval = min(min_eval, eval)
                    beta = min(beta, eval)
                    if beta <= alpha: break
            return min_eval

    @staticmethod
    def choose_minimax_move(board, depth=3): # Tăng depth lên 3 để AI tính xa hơn
        best_score = -float('inf')
        best_move = (6, 0) # Mặc định

        for pit in range(6, 11):
            if board[pit] == 0: continue
            for direction in [0, 1]:
                new_board, gain = AI.simulate(board, pit, direction)
                # Nếu nước đi này ăn hết Quan và đang thắng -> Ưu tiên số 1
                if new_board[0] == 0 and new_board[11] == 0:
                    return (pit, direction)

                score = AI.minimax(new_board, depth - 1, False, -float('inf'), float('inf'))
                score += gain * 4

                if score > best_score:
                    best_score = score
                    best_move = (pit, direction)
        return best_move

    @staticmethod
    def choose_best_move(board):
        best_score = -float('inf')
        best_move = (6, 0)

        for pit in range(6, 11):
            if board[pit] == 0:
                continue
            for direction in [0, 1]:
                new_board, gain = AI.simulate(board, pit, direction)
                score = AI.evaluate(new_board, gain)
                if score > best_score:
                    best_score = score
                    best_move = (pit, direction)

        return best_move
