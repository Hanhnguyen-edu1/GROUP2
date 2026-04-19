import math
import pygame
import sys
import os
import random
import time
class Game:
    def __init__(self):
        self.clock = pygame.time.Clock()
        self.game = None
        self.mode = 0  # 0: menu chính, 1: chọn mode, 2: chơi, 3: hướng dẫn
        self.menu_rects = []
        self.game_mode = "pvp"
        self.rule_mode = "normal"
        self.mode = 0  
        # 0: menu, 2: game, 3: hướng dẫn
        # + thêm:
        # 4: oẳn tù tì
        # 5: chọn độ khó
        self.rps_choice = None
        self.ai_choice = None
        self.rps_result = ""
        self.rps_rects = []
        self.level = "medium"
        self.level_rect = []

    def draw_background(self):
        if background:
            screen.blit(background, (0, 0))
        else:
            screen.fill(WOOD)
            for i in range(0, SCREEN_WIDTH, 30):
                pygame.draw.line(screen, DARK_WOOD, (i, 0), (i, SCREEN_HEIGHT), 2)

    def draw_board(self):
        mouse_pos = pygame.mouse.get_pos()
        
        # Ô quan
        pygame.draw.ellipse(screen, GOLD, (50, 250, 150, 150))
        pygame.draw.ellipse(screen, BLACK, (50, 250, 150, 150), 5)
        pygame.draw.ellipse(screen, GOLD, (1050, 250, 150, 150))
        pygame.draw.ellipse(screen, BLACK, (1050, 250, 150, 150), 5)
        
        # Ô chơi
        x_start = 250
        for i in range(5):
            # Player 1 (trên)
            rect = pygame.Rect(x_start + i*150, 150, 120, 120)
            color = SELECTED_COLOR if self.game and self.game.selected_pit == i+1 else P1_COLOR
            pygame.draw.ellipse(screen, color, rect)
            pygame.draw.ellipse(screen, BLACK, rect, 4)
            
            # Player 2/AI (dưới)
            rect2 = pygame.Rect(x_start + i*150, 350, 120, 120)
            p2_color = AI_COLOR if self.game_mode == "pve" else P2_COLOR
            color2 = SELECTED_COLOR if self.game and self.game.selected_pit == i+6 else p2_color
            pygame.draw.ellipse(screen, color2, rect2)
            pygame.draw.ellipse(screen, BLACK, rect2, 4)

    def draw_stones(self):
        if self.game and hasattr(self.game, 'stone_list'):
            for stone in self.game.stone_list:
                stone.draw(screen)

    def draw_main_menu(self):
        self.draw_background()
        title = font_title.render("Ô ĂN QUAN", True, GOLD)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))

        buttons = [
            (u"2 NGƯỜI CHƠI", 150),
            (u"CHẾ ĐỘ AI", 240),
            (u"HƯỚNG DẪN CHƠI",330),
            (u"THOÁT", 420)
        ]
        self.menu_rects = []
        for i, (text, y) in enumerate(buttons):
            rect = pygame.Rect(SCREEN_WIDTH//2 - 180, y, 360, 70)
            colors = [P1_COLOR, AI_COLOR, P2_COLOR, (150, 150, 150)]
            pygame.draw.rect(screen, colors[i], rect, border_radius=20)
            pygame.draw.rect(screen, BLACK, rect, 4, border_radius=20)
            t = font_score.render(text, True, WHITE)
            screen.blit(t, (rect.centerx - t.get_width()//2, rect.y + 15))
            self.menu_rects.append(rect)

    def draw_level_menu(self):
        self.draw_background()

        title = font_title.render("CHỌN ĐỘ KHÓ", True, GOLD)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))

        buttons = [
            ("EASY", 250, (100, 255, 100)),
            ("MEDIUM", 350, (255, 200, 100)),
            ("HARD", 450, (255, 100, 100)),
            ("QUAY LẠI", 550, (180, 180, 180))
        ]

        self.level_rects = []

        for text, y, color in buttons:
            rect = pygame.Rect(SCREEN_WIDTH//2 - 180, y, 360, 70)
            pygame.draw.rect(screen, color, rect, border_radius=20)
            pygame.draw.rect(screen, BLACK, rect, 4, border_radius=20)

            t = font_score.render(text, True, WHITE)
            screen.blit(t, (rect.centerx - t.get_width()//2, rect.y + 15))

            self.level_rects.append((rect, text))

    

    def draw_how_to_play(self):
        self.draw_background()
        title = font_title.render("HƯỚNG DẪN CHƠI", True, GOLD)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        instructions = [
            u"1. Mỗi người chơi có 5 ô dân, mỗi ô 5 viên đá.",
            u"2. Hai ô quan lớn ở hai đầu có 10 viên đá mỗi ô.",
            u"3. Khi đến lượt, chọn 1 ô dân của mình và rải đá.",
            u"4. Rải hết đá, ô tiếp theo có đá -> Lấy rải tiếp.",
            u"5. Nếu ô tiếp theo trống, ô sau đó có đá -> Ăn ô đó.",
            u"6. Bạn dùng phím [<] [>] để chọn ô và [^] [v] để đổi hướng.",
            u"7. Bạn dùng phím SPACE hoặc CLICK để đi.",
            u"8. Trò chơi kết thúc khi một bên không còn hạt nào.",
            u"9. Nhấn R để chơi lại hoặc ESC để về menu."
        ]
        start_y = 200
        line_spacing = 45
        for i, line in enumerate(instructions):
             t = font_small.render(line, True, BLACK)
             line_x = SCREEN_WIDTH//2 - t.get_width()//2
             screen.blit(t, (line_x, start_y + i*line_spacing))   

    def draw_game_ui(self):
        if not self.game: return
        p1_score_text = font_score.render(f"P1 ăn được: {self.game.scores[0]}", True, BLACK)
        screen.blit(p1_score_text, (950, 50))
        p2_label = " AI" if self.game_mode == "pve" else "P2"
        p2_score_text = font_score.render(f"{p2_label} ăn được: {self.game.scores[1]}", True, BLACK)
        screen.blit(p2_score_text, (950, 600))
        level_text = font_small.render(f"Độ khó: {self.level.upper()}", True, BLACK)    
        screen.blit(level_text, (950, 20))
        time_left = max(0, self.game.time_limit - (pygame.time.get_ticks() - self.game.turn_start_time) // 1000)
        time_text = font_score.render(f"Thời gian còn lại: {time_left}s", True, BLACK)
        screen.blit(time_text, (500,20))

        # Lượt chơi
        player_names = ["P1 (bạn)", "P2/AI"]
        if self.game_mode == "pve": player_names[1] = "🤖 AI"
        color = P1_COLOR if self.game.current_player == 0 else AI_COLOR if self.game_mode == "pve" else P2_COLOR
        turn_rect = pygame.Rect(50, 10, 350, 50)
        pygame.draw.rect(screen, color, turn_rect)
        pygame.draw.rect(screen, BLACK, turn_rect, 3)
        turn_text = font_score.render(player_names[self.game.current_player], True, WHITE)
        screen.blit(turn_text, (70, 25))
        
        # Hướng
        if self.game.selected_pit != -1:
            dir_rect = pygame.Rect(50, 70, 300, 45)
            dir_color = self.game.get_direction_color()
            pygame.draw.rect(screen, BLACK, dir_rect)
            pygame.draw.rect(screen, dir_color, dir_rect, 4)
            dir_text = font_score.render(self.game.get_direction_name(), True, WHITE)
            screen.blit(dir_text, (70, 80))
        
        # AI thinking
        if self.game.ai_thinking:
            ai_rect = pygame.Rect(SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT - 80, 300, 50)
            pygame.draw.rect(screen, AI_COLOR, ai_rect)
            pygame.draw.rect(screen, BLACK, ai_rect, 3)
            ai_text = font_score.render("🤖 AI ĐANG SUY NGHĨ...", True, WHITE)
            screen.blit(ai_text, (ai_rect.x + 20, ai_rect.y + 10))
        
        # Điểm số
        score_text = font_small.render(f"P1: {self.game.scores[0]} | P2: {self.game.scores[1]}", True, WHITE)
        screen.blit(score_text, (50, SCREEN_HEIGHT - 30))

    def draw_instructions(self):
        instructions = [
            "← →: Chọn ô | ↑ "
        ]
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        text = font_title.render("GAME OVER", True, (255, 0, 0))
        screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, 200))

        if self.game.scores[0] > self.game.scores[1]:
            winner = "P1 THẮNG!"
        elif self.game.scores[1] > self.game.scores[0]:
            winner = "AI THẮNG!" if self.game_mode == "pve" else "P2 THẮNG!"
        else:
            winner = "HÒA!"

        win_text = font_score.render(winner, True, WHITE)
        screen.blit(win_text, (SCREEN_WIDTH//2 - win_text.get_width()//2, 300))

    def draw_rps(self):
        self.draw_background()
        title = font_title.render("Oẳn Tù Tì", True, GOLD)
        screen.blit(title,(SCREEN_WIDTH//2 - 150,150))
        choice = ["✊", "✋", "✌️"]
        if self.rps_choice is not None:
                player_text = font_score.render(f"Bạn chọn: {choice[self.rps_choice]}", True, BLACK)
                screen.blit(player_text, (SCREEN_WIDTH//2 - 150, 250))
        self.rps_rects = []
        for i, c in enumerate(choice):
            rect = pygame.Rect(350 + i*150, 350, 100,100)
            pygame.draw.rect(screen, WHITE, rect, border_radius = 20)
            pygame.draw.rect(screen, BLACK, rect, 3)
            text = font_symbol.render(c, True, BLACK)
            screen.blit(text, (rect.x + 20, rect.y + 10))
            self.rps_rects.append(rect)
        if self.rps_result:
            result_text = font_score.render(self.rps_result, True, BLACK)
            screen.blit(result_text, (SCREEN_WIDTH//2 - 150, 500))






    def run(self):
        running = True
        while running:
            self.clock.tick(60)
            
            # 1. Xử lý sự kiện (Input)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if event.type == pygame.KEYDOWN:
                    if self.mode == 0: # Menu
                        if event.key == pygame.K_ESCAPE: running = False
                    elif self.mode == 2: # Đang chơi
                        if event.key == pygame.K_ESCAPE: self.mode = 0
                        if event.key == pygame.K_r: self.game.reset_game()
                        # Điều khiển chọn ô
                        if not self.game.animating:
                            if event.key == pygame.K_LEFT: self.game.select_next_pit(False)
                            if event.key == pygame.K_RIGHT: self.game.select_next_pit(True)
                            if event.key == pygame.K_UP or event.key == pygame.K_DOWN: 
                                self.game.toggle_direction()
                            if event.key == pygame.K_SPACE: self.game.make_move()
                            if event.key == pygame.K_z:
                                self.game.undo()
                            if event.key == pygame.K_y:
                                self.game.redo()
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()

                    # MENU
                    if self.mode == 0:
                        for i, rect in enumerate(self.menu_rects):
                            if rect.collidepoint(pos):
                                if i == 0:
                                    self.game_mode = "pvp"
                                    self.game = OAnQuan("pvp")
                                    self.mode = 2
                                elif i == 1:
                                  
                                    self.game_mode = "pve"
                                    self.game = OAnQuan("pve", level = "medium")
                                    self.mode = 5

                                elif i == 2:
                                    self.mode = 3
                                elif i == 3:
                                    running = False
                                

                    # GAME
                    elif self.mode == 2 and self.game:
                        if not self.game.animating:
                            # Player 1
                            if self.game.current_player == 0:
                                for i in range(5):
                                    rect = pygame.Rect(250 + i*150, 150, 120, 120)
                                    if rect.collidepoint(pos):
                                        self.game.selected_pit = i + 1
                                        self.game.make_move()

                    # Player 2
                        elif self.game_mode == "pvp":
                            for i in range(5):
                                rect = pygame.Rect(250 + i*150, 350, 120, 120)
                                if rect.collidepoint(pos):
                                    self.game.selected_pit = i + 6
                                    self.game.make_move()

                    # HƯỚNG DẪN
                    elif self.mode == 3:
                        self.mode = 0

                    elif self.mode == 4:
                        for i, rect in enumerate(self.rps_rects):
                            if rect.collidepoint(pos):
                                self.rps_choice = i
                                self.ai_choice = random.randint(0, 2)
                                # Quy tắc: 0:✊, 1:✋, 2:✌️
                                
                                if self.rps_choice == self.ai_choice:
                                    self.rps_result = "CHỌN LẠI! HÒA!"
                                    continue
                                elif (self.rps_choice == 0 and self.ai_choice == 2) or \
                                        (self.rps_choice == 1 and self.ai_choice == 0) or \
                                        (self.rps_choice == 2 and self.ai_choice == 1):
                                    self.rps_result = "BẠN THẮNG! BAN DI TRUOC!"
                                    first = 0
                                else:
                                    self.rps_result = "AI THẮNG! AI DI TRUOC!"
                                    first = 1
                                #tao game
                                self.game = OAnQuan("pve", level = self.level)
                                self.game.current_player = first
                                if self.rps_choice == self.ai_choice:
                                    self.rps_result = "HÒA! CHỌN LẠI!"
                                    continue
                               
                                pygame.time.delay(800)
                                self.mode = 2
                    elif self.mode == 5:
                         for rect, text in self.level_rects:
                             if rect.collidepoint(pos):
                                if text == "EASY":
                                   self.level = "easy"
                                elif text == "MEDIUM":
                                   self.level = "medium"
                                elif text == "HARD":
                                   self.level = "hard"
                                elif text == "QUAY LẠI":
                                   self.mode = 0
                                   return

                                #sang oan tu ti
                                self.game_mode = "pve"
                                self.game = OAnQuan("pve", level = self.level)
                                self.mode = 4                

            # 2. Cập nhật Logic
            if self.mode == 2 and self.game:
                self.game.update_animation()

            # 3. Vẽ lên màn hình
            if self.mode == 0:
                self.draw_main_menu()
            elif self.mode == 2:
                self.draw_background()
                self.draw_board()
                self.draw_stones()
                self.draw_game_ui()
                if self.game and self.game.game_over:
                    self.draw_game_over()
            elif self.mode == 3:
                self.draw_how_to_play()
            elif self.mode == 4:
                self.draw_rps()
            elif self.mode == 5:
                self.draw_level_menu()
            

            pygame.display.flip()
        pygame.quit()
        sys.exit()
