import pygame

import config
from online import DEFAULT_PORT, OnlineConnection, get_local_ip
from oanquan import OAnQuan, stop_music


MODE_MENU = 0
MODE_BOARD = 2
MODE_HELP = 3
MODE_RPS = 4
MODE_LEVEL = 5
MODE_ONLINE = 6
MODE_SETTINGS = 7
MODE_PVP3_INFO = 8


class Game:
    def __init__(self, screen, background=None):
        self.clock = pygame.time.Clock()
        self.screen = screen
        self.background = background
        self.game = None
        self.mode = MODE_MENU
        self.menu_rects = []
        self.level_rects = []
        self.rps_rects = []
        self.online_rects = []
        self.settings_rects = []
        self.pvp3_rects = []
        self.level = "medium"
        self.rps_result = ""
        self.rps_wait_time = 0
        self.rps_mode = "pve"
        self.rps_player_one_choice = None
        self.rps_player_two_choice = None
        self.online_input_rect = pygame.Rect(config.SCREEN_WIDTH // 2 - 210, 250, 420, 52)
        self.online_input = f"127.0.0.1:{DEFAULT_PORT}"
        self.online_status = ""
        self.online_connection = None
        self.online_player_index = None
        self.online_local_ip = get_local_ip()

    def cleanup_online(self, clear_status=True):
        if self.online_connection:
            self.online_connection.close()
        self.online_connection = None
        self.online_player_index = None
        if clear_status:
            self.online_status = ""

    def reset_rps_state(self, mode):
        self.rps_mode = mode
        self.rps_result = ""
        self.rps_wait_time = 0
        self.rps_player_one_choice = None
        self.rps_player_two_choice = None

    def get_rps_prompt(self):
        if self.rps_mode == "pvp":
            if self.rps_player_one_choice is None:
                return "Người chơi 1 chọn" if config.get_language() == "vi" else "Player 1 chooses"
            if self.rps_player_two_choice is None:
                return "Người chơi 2 chọn" if config.get_language() == "vi" else "Player 2 chooses"
            return "Chờ kết quả..." if config.get_language() == "vi" else "Waiting for result..."
        return ""

    def get_player_two_name(self):
        if not self.game:
            return config.tr("player_2")
        if self.game.game_mode == "pve":
            return config.tr("player_ai")
        if self.game.game_mode == "online":
            return config.tr("player_opponent")
        return config.tr("player_2")

    def get_player_three_name(self):
        return "Người chơi 3" if config.get_language() == "vi" else "Player 3"

    def get_three_player_menu_label(self):
        return "Chơi 3 người" if config.get_language() == "vi" else "Three Players"

    def get_three_player_intro_title(self):
        return "LUẬT CHƠI 3 NGƯỜI" if config.get_language() == "vi" else "THREE-PLAYER RULES"

    def get_three_player_rules(self):
        if config.get_language() == "vi":
            return [
                "Đây là biến thể 3 người trên cùng bàn cờ hiện tại.",
                "Người chơi 1 dùng ô 1-3, người chơi 2 dùng ô 4-6.",
                "Người chơi 3 dùng ô 7-10.",
                "Điểm ăn quân tính riêng cho từng người, lần lượt theo vòng 1 -> 2 -> 3.",
                "Nếu hết quân ở vùng mình, game sẽ tự rải lại 1 quân mỗi ô và trừ điểm tương ứng.",
                "Khi hai ô quan đều hết, điểm còn lại trên bàn được cộng cho chủ mỗi vùng ô.",
            ]
        return [
            "This is a custom three-player variant on the current board.",
            "Player 1 uses pits 1-3, player 2 uses pits 4-6.",
            "Player 3 uses pits 7-10.",
            "Captured stones are scored separately and turns rotate 1 -> 2 -> 3.",
            "If a player runs out of stones, the game refills one per owned pit and deducts points.",
            "When both big pits are empty, remaining stones are added to each player's score.",
        ]

    def get_three_player_start_label(self):
        return "Bắt đầu" if config.get_language() == "vi" else "Start"

    def create_new_game(self, notify_online=True):
        stop_music()
        game_mode = "pve" if self.game and self.game.game_mode == "pve" else "pvp"
        if self.game and self.game.game_mode == "online":
            game_mode = "online"
        elif self.game and self.game.game_mode == "pvp3":
            game_mode = "pvp3"

        if game_mode == "pve":
            self.game = OAnQuan("pve", level=self.level)
        elif game_mode == "online":
            self.game = OAnQuan("online")
            if notify_online and self.online_connection and self.online_connection.connected:
                self.online_connection.send({"type": "restart"})
        elif game_mode == "pvp3":
            self.game = OAnQuan("pvp3")
        else:
            self.game = OAnQuan("pvp")
        self.sync_keyboard_selection()

    def get_winner_text(self):
        if not self.game:
            return ""
        if self.game.scores[0] == self.game.scores[1]:
            return config.tr("draw")
        if self.game.game_mode == "online":
            winner_index = 0 if self.game.scores[0] > self.game.scores[1] else 1
            return config.tr("you_win") if winner_index == self.online_player_index else config.tr(
                "opponent_win"
            )
        if self.game.game_mode == "pvp3":
            best_score = max(self.game.scores)
            winners = [index for index, score in enumerate(self.game.scores) if score == best_score]
            if len(winners) > 1:
                return config.tr("draw")
            labels = [
                config.tr("player_1"),
                config.tr("player_2"),
                self.get_player_three_name(),
            ]
            suffix = " THẮNG" if config.get_language() == "vi" else " WINS"
            return labels[winners[0]].upper() + suffix
        if self.game.scores[0] > self.game.scores[1]:
            return config.tr("player_1_win")
        return config.tr("ai_win") if self.game.game_mode == "pve" else config.tr("player_2_win")

    def sync_keyboard_selection(self):
        if not self.game or self.game.animating or self.game.game_over:
            return
        if self.game.game_mode == "pve" and self.game.current_player == 1:
            return
        if self.game.game_mode == "online" and self.online_player_index != self.game.current_player:
            return

        valid_pits = self.game.get_valid_pits()
        if not valid_pits:
            self.game.selected_pit = -1
            return
        if self.game.selected_pit not in valid_pits:
            self.game.selected_pit = valid_pits[0]

    def is_local_turn(self):
        if not self.game:
            return False
        if self.game.game_mode == "pve":
            return self.game.current_player == 0
        if self.game.game_mode == "online":
            return self.online_player_index == self.game.current_player
        return True

    def start_online_game(self):
        self.game = OAnQuan("online")
        self.mode = MODE_BOARD
        self.sync_keyboard_selection()

    def parse_online_address(self):
        text = self.online_input.strip()
        if not text:
            return None, None
        if ":" not in text:
            return text, DEFAULT_PORT
        host, port_text = text.rsplit(":", 1)
        try:
            return host.strip(), int(port_text.strip())
        except ValueError:
            return None, None

    def start_online_host(self):
        stop_music()
        self.cleanup_online()
        self.online_connection = OnlineConnection()
        self.online_status = config.tr("online_opening")
        _host, port = self.parse_online_address()
        if port is None:
            port = DEFAULT_PORT
        if self.online_connection.host_game(port):
            self.online_status = config.tr("online_waiting", address=f"{self.online_local_ip}:{port}")
        else:
            self.online_status = config.tr("online_host_error", error=self.online_connection.error)

    def start_online_join(self):
        stop_music()
        self.cleanup_online()
        host, port = self.parse_online_address()
        if not host or port is None:
            self.online_status = config.tr("online_invalid")
            return

        self.online_connection = OnlineConnection()
        if self.online_connection.join_game(host, port):
            self.online_status = config.tr("online_connected_to", address=f"{host}:{port}")
        else:
            self.online_status = config.tr("online_join_error", error=self.online_connection.error)

    def update_online(self):
        if not self.online_connection:
            return

        for message in self.online_connection.poll_messages():
            message_type = message.get("type")
            if message_type == "connected":
                self.online_player_index = self.online_connection.player_index
                self.online_status = (
                    config.tr("online_connected_first")
                    if self.online_player_index == 0
                    else config.tr("online_connected_wait")
                )
                self.start_online_game()
            elif message_type == "move" and self.game and self.game.game_mode == "online":
                pit = message.get("pit", -1)
                direction = message.get("direction", 0)
                self.game.direction = direction
                self.game.make_move(pit)
            elif message_type == "restart" and self.game and self.game.game_mode == "online":
                self.create_new_game(notify_online=False)
            elif message_type == "disconnect":
                message_text = config.tr("online_lost")
                self.mode = MODE_ONLINE
                self.game = None
                self.cleanup_online(clear_status=False)
                self.online_status = message_text

        if self.online_connection and self.online_connection.error and self.mode != MODE_BOARD:
            self.online_status = config.tr("online_join_error", error=self.online_connection.error)

    def draw_background(self):
        theme = config.get_theme()
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill(theme["background"])

    def draw_button(self, text, rect, fill=config.WHITE):
        hover = rect.collidepoint(pygame.mouse.get_pos())
        color = tuple(min(255, c + 20) for c in fill) if hover else fill
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        pygame.draw.rect(self.screen, config.BLACK, rect, 2, border_radius=8)
        label = config.font_score.render(text, True, config.BLACK)
        self.screen.blit(label, label.get_rect(center=rect.center))

    def draw_menu(self):
        self.draw_background()
        title = config.font_title.render(config.tr("title"), True, config.GOLD)
        self.screen.blit(title, title.get_rect(center=(config.SCREEN_WIDTH // 2, 120)))

        items = [
            config.tr("menu_pvp"),
            config.tr("menu_ai"),
            self.get_three_player_menu_label(),
            config.tr("menu_online"),
            config.tr("menu_settings"),
            config.tr("menu_help"),
            config.tr("menu_exit"),
        ]
        self.menu_rects = []
        for i, text in enumerate(items):
            rect = pygame.Rect(config.SCREEN_WIDTH // 2 - 170, 215 + i * 70, 340, 54)
            self.draw_button(text, rect)
            self.menu_rects.append(rect)

    def draw_level_select(self):
        self.draw_background()
        title = config.font_title.render(config.tr("difficulty_title"), True, config.GOLD)
        self.screen.blit(title, title.get_rect(center=(config.SCREEN_WIDTH // 2, 140)))

        items = [("EASY", config.GREEN), ("MEDIUM", config.AI_COLOR), ("HARD", config.RED), (config.tr("back"), config.WHITE)]
        self.level_rects = []
        for i, (text, color) in enumerate(items):
            rect = pygame.Rect(config.SCREEN_WIDTH // 2 - 160, 240 + i * 80, 320, 56)
            self.draw_button(text, rect, color)
            self.level_rects.append((rect, text))

    def draw_help(self):
        self.draw_background()
        title = config.font_title.render(config.tr("help_title"), True, config.GOLD)
        self.screen.blit(title, title.get_rect(center=(config.SCREEN_WIDTH // 2, 100)))

        panel = pygame.Rect(110, 155, config.SCREEN_WIDTH - 220, 390)
        shadow = panel.move(8, 10)
        pygame.draw.rect(self.screen, (70, 45, 20), shadow, border_radius=26)
        pygame.draw.rect(self.screen, (252, 242, 214), panel, border_radius=26)
        pygame.draw.rect(self.screen, config.DARK_WOOD, panel, 4, border_radius=26)

        lines = [
            config.tr("help_1"),
            config.tr("help_2"),
            config.tr("help_3"),
            config.tr("help_4"),
            config.tr("help_5"),
            config.tr("help_6"),
        ]
        for i, line in enumerate(lines):
            text = config.font_score.render(line, True, config.BLACK)
            self.screen.blit(text, (155, 190 + i * 55))

    def draw_rps(self):
        self.draw_background()
        title = config.font_title.render(config.tr("rps_title"), True, config.GOLD)
        self.screen.blit(title, title.get_rect(center=(config.SCREEN_WIDTH // 2, 120)))

        prompt = self.get_rps_prompt()
        if prompt:
            prompt_text = config.font_score.render(prompt, True, config.BLACK)
            self.screen.blit(prompt_text, prompt_text.get_rect(center=(config.SCREEN_WIDTH // 2, 205)))

        choices = [config.tr("rps_rock"), config.tr("rps_paper"), config.tr("rps_scissors")]
        icons = ["O", "[]", "V"]
        self.rps_rects = []

        for i, text in enumerate(choices):
            rect = pygame.Rect(330 + i * 210, 280, 150, 150)
            self.draw_button("", rect)
            icon = config.font_symbol.render(icons[i], True, config.BLACK)
            label = config.font_score.render(text, True, config.BLACK)
            self.screen.blit(icon, icon.get_rect(center=(rect.centerx, rect.centery - 18)))
            self.screen.blit(label, label.get_rect(center=(rect.centerx, rect.centery + 50)))
            self.rps_rects.append(rect)

        if self.rps_result:
            color = config.RED if config.tr("player_ai") in self.rps_result or "AI" in self.rps_result else config.GREEN
            result = config.font_score.render(self.rps_result, True, color)
            self.screen.blit(result, result.get_rect(center=(config.SCREEN_WIDTH // 2, 520)))

    def draw_settings_menu(self):
        self.draw_background()
        title = config.font_title.render(config.tr("settings_title"), True, config.GOLD)
        self.screen.blit(title, title.get_rect(center=(config.SCREEN_WIDTH // 2, 110)))

        sound_label = (
            f"{config.tr('settings_sound')}: "
            f"{config.tr('settings_status_on') if config.is_sound_enabled() else config.tr('settings_status_off')}"
        )
        language_label = f"{config.tr('settings_language')}: {config.tr(f'language_{config.get_language()}')}"
        theme_label = f"{config.tr('settings_theme')}: {config.get_theme_label()}"

        items = [
            ("sound", sound_label, config.WHITE),
            ("language", language_label, config.WHITE),
            ("theme", theme_label, config.WHITE),
            ("back", config.tr("back"), config.GREEN),
        ]
        self.settings_rects = []
        for i, (setting_key, text, color) in enumerate(items):
            rect = pygame.Rect(config.SCREEN_WIDTH // 2 - 220, 220 + i * 90, 440, 60)
            self.draw_button(text, rect, color)
            self.settings_rects.append((rect, setting_key))

    def draw_three_player_intro(self):
        self.draw_background()
        title = config.font_title.render(self.get_three_player_intro_title(), True, config.GOLD)
        self.screen.blit(title, title.get_rect(center=(config.SCREEN_WIDTH // 2, 100)))

        panel = pygame.Rect(110, 145, config.SCREEN_WIDTH - 220, 390)
        pygame.draw.rect(self.screen, (250, 239, 210), panel, border_radius=28)
        pygame.draw.rect(self.screen, config.DARK_WOOD, panel, 4, border_radius=28)

        for index, line in enumerate(self.get_three_player_rules()):
            text = config.font_score.render(line, True, config.BLACK)
            self.screen.blit(text, (145, 185 + index * 48))

        self.pvp3_rects = []
        start_rect = pygame.Rect(config.SCREEN_WIDTH // 2 - 170, 565, 160, 54)
        back_rect = pygame.Rect(config.SCREEN_WIDTH // 2 + 10, 565, 160, 54)
        self.draw_button(self.get_three_player_start_label(), start_rect, config.GREEN)
        self.draw_button(config.tr("back"), back_rect, config.WHITE)
        self.pvp3_rects.append((start_rect, "start"))
        self.pvp3_rects.append((back_rect, "back"))

    def draw_game_over_overlay(self):
        if not self.game:
            return

        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((20, 20, 20, 190))
        self.screen.blit(overlay, (0, 0))

        panel = pygame.Rect(config.SCREEN_WIDTH // 2 - 260, 150, 520, 320)
        pygame.draw.rect(self.screen, (247, 228, 186), panel, border_radius=24)
        pygame.draw.rect(self.screen, config.DARK_WOOD, panel, 4, border_radius=24)

        title = config.font_title.render(config.tr("game_over"), True, config.RED)
        winner = config.font_score.render(self.get_winner_text(), True, config.BLACK)
        score_1 = config.font_score.render(
            f"{config.tr('player_1')}: {self.game.scores[0]}", True, config.P1_COLOR
        )
        score_2 = config.font_score.render(
            f"{self.get_player_two_name()}: {self.game.scores[1]}", True, config.P2_COLOR
        )
        replay = config.font_score.render(config.tr("replay_hint"), True, config.BLACK)
        menu = config.font_score.render(config.tr("menu_hint"), True, config.BLACK)

        self.screen.blit(title, title.get_rect(center=(config.SCREEN_WIDTH // 2, 210)))
        self.screen.blit(winner, winner.get_rect(center=(config.SCREEN_WIDTH // 2, 275)))
        self.screen.blit(score_1, score_1.get_rect(center=(config.SCREEN_WIDTH // 2, 335)))
        self.screen.blit(score_2, score_2.get_rect(center=(config.SCREEN_WIDTH // 2, 375)))
        if self.game.game_mode == "pvp3":
            score_3 = config.font_score.render(
                f"{self.get_player_three_name()}: {self.game.scores[2]}", True, (120, 90, 220)
            )
            self.screen.blit(score_3, score_3.get_rect(center=(config.SCREEN_WIDTH // 2, 415)))
            replay_y = 460
            menu_y = 495
        else:
            replay_y = 430
            menu_y = 468
        self.screen.blit(replay, replay.get_rect(center=(config.SCREEN_WIDTH // 2, replay_y)))
        self.screen.blit(menu, menu.get_rect(center=(config.SCREEN_WIDTH // 2, menu_y)))

    def draw_online_menu(self):
        self.draw_background()
        title = config.font_title.render(config.tr("online_title"), True, config.GOLD)
        self.screen.blit(title, title.get_rect(center=(config.SCREEN_WIDTH // 2, 110)))

        local_ip = config.font_score.render(
            config.tr("host_ip", address=f"{self.online_local_ip}:{DEFAULT_PORT}"), True, config.BLACK
        )
        prompt = config.font_score.render(config.tr("join_prompt"), True, config.BLACK)
        input_text = config.font_score.render(self.online_input, True, config.BLACK)

        self.screen.blit(local_ip, local_ip.get_rect(center=(config.SCREEN_WIDTH // 2, 180)))
        self.screen.blit(prompt, prompt.get_rect(center=(config.SCREEN_WIDTH // 2, 225)))

        pygame.draw.rect(self.screen, config.WHITE, self.online_input_rect, border_radius=10)
        pygame.draw.rect(self.screen, config.BLACK, self.online_input_rect, 2, border_radius=10)
        self.screen.blit(input_text, (self.online_input_rect.x + 12, self.online_input_rect.y + 11))

        items = [
            (config.tr("host"), config.GREEN),
            (config.tr("join"), config.AI_COLOR),
            (config.tr("back"), config.WHITE),
        ]
        self.online_rects = []
        for i, (text, color) in enumerate(items):
            rect = pygame.Rect(config.SCREEN_WIDTH // 2 - 160, 340 + i * 80, 320, 56)
            self.draw_button(text, rect, color)
            self.online_rects.append((rect, text))

        if self.online_status:
            status = config.font_small.render(self.online_status, True, config.RED)
            self.screen.blit(status, status.get_rect(center=(config.SCREEN_WIDTH // 2, 610)))

    def draw_board(self):
        self.draw_background()
        if not self.game:
            return

        theme = config.get_theme()
        board_rect = pygame.Rect(95, 180, 1010, 290)
        pygame.draw.rect(self.screen, theme["board_fill"], board_rect, border_radius=32)
        pygame.draw.rect(self.screen, theme["board_border"], board_rect, 5, border_radius=32)

        for i, (x, y) in enumerate(self.game.positions):
            if i in [0, 11]:
                rect = pygame.Rect(x - 70, y - 95, 140, 190)
                pygame.draw.ellipse(self.screen, theme["quan_fill"], rect)
                pygame.draw.ellipse(self.screen, theme["board_border"], rect, 4)
            else:
                rect = pygame.Rect(x - 58, y - 48, 116, 96)
                color = theme["selected_fill"] if i == self.game.selected_pit else theme["pit_fill"]
                pygame.draw.ellipse(self.screen, color, rect)
                pygame.draw.ellipse(self.screen, theme["board_border"], rect, 3)

            count = config.font_small.render(str(self.game.board[i]), True, config.BLACK)
            self.screen.blit(count, count.get_rect(center=(x, y + 62)))

        for stone in self.game.stone_list:
            stone.draw(self.screen)

        p1 = config.font_score.render(f"{config.tr('player_1')}: {self.game.scores[0]}", True, config.P1_COLOR)
        p2 = config.font_score.render(f"{self.get_player_two_name()}: {self.game.scores[1]}", True, config.P2_COLOR)
        if self.game.game_mode == "online":
            turn_label = config.tr("you") if self.online_player_index == self.game.current_player else config.tr(
                "player_opponent"
            )
            turn = config.font_score.render(f"{config.tr('turn')}: {turn_label}", True, config.BLACK)
        elif self.game.game_mode == "pvp3":
            turn_labels = [config.tr("player_1"), config.tr("player_2"), self.get_player_three_name()]
            turn = config.font_score.render(
                f"{config.tr('turn')}: {turn_labels[self.game.current_player]}", True, config.BLACK
            )
        else:
            turn = config.font_score.render(
                f"{config.tr('turn')}: {self.game.current_player + 1}", True, config.BLACK
            )
        direction_color = (
            config.CLOCKWISE_COLOR if self.game.direction == 0 else config.COUNTER_CLOCKWISE_COLOR
        )
        direction = config.font_score.render(
            f"{config.tr('direction')}: {self.game.get_direction_name()}", True, direction_color
        )

        self.screen.blit(p1, (80, 35))
        self.screen.blit(p2, (820, 35))
        if self.game.game_mode == "pvp3":
            p3 = config.font_score.render(f"{self.get_player_three_name()}: {self.game.scores[2]}", True, (120, 90, 220))
            self.screen.blit(p3, p3.get_rect(center=(config.SCREEN_WIDTH // 2, 35)))
        self.screen.blit(turn, (80, 600))
        self.screen.blit(direction, (820, 600))

        if self.game.game_over:
            self.draw_game_over_overlay()

    def handle_rps_logic(self, player_idx):
        if self.rps_mode == "pvp":
            if self.rps_player_one_choice is None:
                self.rps_player_one_choice = player_idx
                self.rps_result = ""
                return

            self.rps_player_two_choice = player_idx
            if self.rps_player_one_choice == self.rps_player_two_choice:
                self.rps_result = config.tr("rps_draw")
                self.rps_player_one_choice = None
                self.rps_player_two_choice = None
                return

            player_one_wins = (
                (self.rps_player_one_choice == 0 and self.rps_player_two_choice == 2)
                or (self.rps_player_one_choice == 1 and self.rps_player_two_choice == 0)
                or (self.rps_player_one_choice == 2 and self.rps_player_two_choice == 1)
            )
            self.game = OAnQuan("pvp")
            self.game.current_player = 0 if player_one_wins else 1
            self.sync_keyboard_selection()
            self.rps_result = (
                "NGƯỜI CHƠI 1 ĐI TRƯỚC"
                if player_one_wins and config.get_language() == "vi"
                else "NGƯỜI CHƠI 2 ĐI TRƯỚC"
                if config.get_language() == "vi"
                else "PLAYER 1 GOES FIRST"
                if player_one_wins
                else "PLAYER 2 GOES FIRST"
            )
            self.rps_wait_time = pygame.time.get_ticks()
            return

        ai_choice = pygame.time.get_ticks() % 3

        if player_idx == ai_choice:
            self.rps_result = config.tr("rps_draw")
            return

        player_wins = (
            (player_idx == 0 and ai_choice == 2)
            or (player_idx == 1 and ai_choice == 0)
            or (player_idx == 2 and ai_choice == 1)
        )
        self.rps_result = config.tr("rps_win") if player_wins else config.tr("rps_lose")
        self.game = OAnQuan("pve", level=self.level)
        self.game.current_player = 0 if player_wins else 1
        self.sync_keyboard_selection()
        self.rps_wait_time = pygame.time.get_ticks()

    def handle_game_click(self, pos):
        if not self.game or self.game.animating or self.game.game_over:
            return
        if not self.is_local_turn():
            return

        for pit in self.game.get_valid_pits():
            x, y = self.game.positions[pit]
            if pygame.Rect(x - 60, y - 50, 120, 100).collidepoint(pos):
                self.game.selected_pit = pit
                direction = self.game.direction
                if self.game.make_move(pit) and self.game.game_mode == "online" and self.online_connection:
                    self.online_connection.send({"type": "move", "pit": pit, "direction": direction})
                return

    def handle_settings_click(self, pos):
        for rect, setting_key in self.settings_rects:
            if not rect.collidepoint(pos):
                continue
            if setting_key == "sound":
                config.toggle_sound()
                if not config.is_sound_enabled():
                    stop_music()
            elif setting_key == "language":
                config.cycle_language()
            elif setting_key == "theme":
                config.cycle_board_theme()
            elif setting_key == "back":
                self.mode = MODE_MENU
            return

    def handle_key(self, event):
        if event.key == pygame.K_ESCAPE:
            stop_music()
            if self.mode in (MODE_BOARD, MODE_ONLINE) and self.game and self.game.game_mode == "online":
                self.cleanup_online()
            elif self.mode == MODE_ONLINE:
                self.cleanup_online()
            self.mode = MODE_MENU
            self.game = None
        elif self.mode == MODE_ONLINE:
            if event.key == pygame.K_BACKSPACE:
                self.online_input = self.online_input[:-1]
            elif event.key == pygame.K_RETURN:
                self.start_online_join()
            else:
                char = event.unicode
                if char and char in "0123456789.:abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-":
                    self.online_input += char
        elif self.mode == MODE_BOARD and self.game:
            if self.game.game_over:
                if event.key in (pygame.K_RETURN, pygame.K_r):
                    self.create_new_game()
                return
            if self.game.animating or not self.is_local_turn():
                return

            self.sync_keyboard_selection()

            if event.key in (pygame.K_a, pygame.K_d):
                self.game.select_next_pit(move_right=event.key == pygame.K_d)
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                self.game.direction = 1 if event.key == pygame.K_LEFT else 0
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                self.sync_keyboard_selection()
                pit = self.game.selected_pit
                direction = self.game.direction
                if self.game.make_move() and self.game.game_mode == "online" and self.online_connection:
                    self.online_connection.send({"type": "move", "pit": pit, "direction": direction})
            elif event.key == pygame.K_u and self.game.can_use_undo():
                self.game.undo()
            elif event.key == pygame.K_r:
                self.game.redo()

    def handle_mouse_click(self, pos):
        if self.mode == MODE_MENU:
            for i, rect in enumerate(self.menu_rects):
                if not rect.collidepoint(pos):
                    continue
                if i == 0:
                    stop_music()
                    self.reset_rps_state("pvp")
                    self.mode = MODE_RPS
                elif i == 1:
                    stop_music()
                    self.mode = MODE_LEVEL
                elif i == 2:
                    self.mode = MODE_PVP3_INFO
                elif i == 3:
                    self.mode = MODE_ONLINE
                    self.online_status = ""
                elif i == 4:
                    self.mode = MODE_SETTINGS
                elif i == 5:
                    self.mode = MODE_HELP
                elif i == 6:
                    return False
        elif self.mode == MODE_LEVEL:
            for rect, level_name in self.level_rects:
                if rect.collidepoint(pos):
                    if level_name == config.tr("back"):
                        self.mode = MODE_MENU
                    else:
                        self.level = level_name.lower()
                        self.reset_rps_state("pve")
                        self.mode = MODE_RPS
        elif self.mode == MODE_RPS:
            for i, rect in enumerate(self.rps_rects):
                if rect.collidepoint(pos):
                    self.handle_rps_logic(i)
        elif self.mode == MODE_ONLINE:
            for rect, action in self.online_rects:
                if not rect.collidepoint(pos):
                    continue
                if action == config.tr("host"):
                    self.start_online_host()
                elif action == config.tr("join"):
                    self.start_online_join()
                elif action == config.tr("back"):
                    self.cleanup_online()
                    self.mode = MODE_MENU
        elif self.mode == MODE_PVP3_INFO:
            for rect, action in self.pvp3_rects:
                if not rect.collidepoint(pos):
                    continue
                if action == "start":
                    stop_music()
                    self.game = OAnQuan("pvp3")
                    self.sync_keyboard_selection()
                    self.mode = MODE_BOARD
                elif action == "back":
                    self.mode = MODE_MENU
        elif self.mode == MODE_SETTINGS:
            self.handle_settings_click(pos)
        elif self.mode == MODE_BOARD:
            self.handle_game_click(pos)
        return True

    def run(self):
        running = True
        while running:
            pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    self.handle_key(event)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    running = self.handle_mouse_click(pos)
                    if running is False:
                        break

            if self.mode == MODE_RPS and self.rps_wait_time:
                if pygame.time.get_ticks() - self.rps_wait_time > 1200:
                    self.mode = MODE_BOARD
                    self.rps_wait_time = 0
                    self.rps_result = ""

            if self.mode == MODE_MENU:
                self.draw_menu()
            elif self.mode == MODE_BOARD:
                if self.game:
                    self.update_online()
                    self.game.update_animation()
                    self.sync_keyboard_selection()
                self.draw_board()
            elif self.mode == MODE_HELP:
                self.draw_help()
            elif self.mode == MODE_RPS:
                self.draw_rps()
            elif self.mode == MODE_LEVEL:
                self.draw_level_select()
            elif self.mode == MODE_ONLINE:
                self.update_online()
                self.draw_online_menu()
            elif self.mode == MODE_SETTINGS:
                self.draw_settings_menu()
            elif self.mode == MODE_PVP3_INFO:
                self.draw_three_player_intro()

            pygame.display.flip()
            self.clock.tick(60)
