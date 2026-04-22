import json
import os

import pygame


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700

WOOD = (210, 180, 140)
DARK_WOOD = (139, 69, 19)
STONE = (60, 60, 60)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GOLD = (218, 165, 32)
RED = (220, 60, 60)
GREEN = (60, 150, 80)
P1_COLOR = (100, 150, 255)
P2_COLOR = (255, 100, 100)
AI_COLOR = (255, 200, 100)
SELECTED_COLOR = (255, 255, 100)
CLOCKWISE_COLOR = (255, 100, 100)
COUNTER_CLOCKWISE_COLOR = (100, 255, 100)

DEFAULT_SETTINGS = {
    "sound": True,
    "language": "vi",
    "board_theme": "classic",
}

BOARD_THEMES = {
    "classic": {
        "name": {"vi": "Gỗ cổ điển", "en": "Classic Wood"},
        "background": WOOD,
        "board_fill": (235, 205, 150),
        "board_border": DARK_WOOD,
        "quan_fill": (228, 188, 108),
        "pit_fill": (245, 220, 170),
        "selected_fill": SELECTED_COLOR,
    },
    "ocean": {
        "name": {"vi": "Biển xanh", "en": "Ocean Blue"},
        "background": (190, 220, 235),
        "board_fill": (173, 216, 230),
        "board_border": (32, 92, 140),
        "quan_fill": (126, 181, 214),
        "pit_fill": (210, 237, 247),
        "selected_fill": (255, 244, 163),
    },
    "forest": {
        "name": {"vi": "Rừng lá", "en": "Forest Green"},
        "background": (196, 214, 180),
        "board_fill": (201, 183, 140),
        "board_border": (68, 99, 52),
        "quan_fill": (181, 153, 102),
        "pit_fill": (225, 212, 178),
        "selected_fill": (255, 235, 140),
    },
}

TRANSLATIONS = {
    "vi": {
        "title": "Ô ĂN QUAN",
        "menu_pvp": "Chơi 2 người",
        "menu_ai": "Chơi với máy",
        "menu_online": "Chơi online",
        "menu_settings": "Cài đặt",
        "menu_help": "Hướng dẫn",
        "menu_exit": "Thoát",
        "difficulty_title": "CHỌN ĐỘ KHÓ",
        "back": "QUAY LẠI",
        "help_title": "HƯỚNG DẪN",
        "help_1": "Click vào ô dân bên phía mình để chọn.",
        "help_2": "Nhấn A/D để chọn ô, mũi tên trái/phải để đổi hướng.",
        "help_3": "Nhấn Space/Enter để đi quân đang chọn.",
        "help_4": "Gặp ô trống rồi đến ô có quân thì ăn quân.",
        "help_5": "Online: 1 máy host, 1 máy join bằng IP:PORT.",
        "help_6": "Nhấn Esc để quay về menu.",
        "rps_title": "OẲN TÙ TÌ",
        "rps_rock": "Búa",
        "rps_paper": "Bao",
        "rps_scissors": "Kéo",
        "rps_draw": "HÒA! CHỌN LẠI",
        "rps_win": "BẠN THẮNG! BẠN ĐI TRƯỚC",
        "rps_lose": "MÁY THẮNG! MÁY ĐI TRƯỚC",
        "player_1": "Người chơi 1",
        "player_2": "Người chơi 2",
        "player_ai": "Máy",
        "player_opponent": "Đối thủ",
        "turn": "Lượt",
        "you": "Bạn",
        "direction": "Hướng",
        "direction_right": "PHẢI",
        "direction_left": "TRÁI",
        "game_over": "GAME OVER",
        "draw": "HÒA",
        "you_win": "BẠN THẮNG",
        "opponent_win": "ĐỐI THỦ THẮNG",
        "player_1_win": "NGƯỜI CHƠI 1 THẮNG",
        "player_2_win": "NGƯỜI CHƠI 2 THẮNG",
        "ai_win": "MÁY THẮNG",
        "replay_hint": "Nhấn Enter hoặc R để chơi lại",
        "menu_hint": "Nhấn Esc để quay về menu",
        "online_title": "CHƠI ONLINE",
        "host_ip": "IP máy host: {address}",
        "join_prompt": "Nhập IP:PORT để join",
        "host": "HOST",
        "join": "JOIN",
        "online_opening": "Đang mở phòng online...",
        "online_waiting": "Chờ đối thủ tại {address}",
        "online_invalid": "Địa chỉ IP không hợp lệ",
        "online_connected_to": "Đã kết nối tới {address}",
        "online_connected_first": "Đã kết nối. Bạn đi trước.",
        "online_connected_wait": "Đã kết nối. Đợi lượt.",
        "online_lost": "Mất kết nối với đối thủ",
        "online_host_error": "Lỗi host: {error}",
        "online_join_error": "Lỗi kết nối: {error}",
        "settings_title": "CÀI ĐẶT",
        "settings_sound": "Âm thanh",
        "settings_language": "Ngôn ngữ",
        "settings_theme": "Màu bàn cờ",
        "settings_status_on": "Bật",
        "settings_status_off": "Tắt",
        "language_vi": "Tiếng Việt",
        "language_en": "English",
    },
    "en": {
        "title": "O AN QUAN",
        "menu_pvp": "Two Players",
        "menu_ai": "Play vs Computer",
        "menu_online": "Online Match",
        "menu_settings": "Settings",
        "menu_help": "Help",
        "menu_exit": "Exit",
        "difficulty_title": "SELECT DIFFICULTY",
        "back": "BACK",
        "help_title": "HELP",
        "help_1": "Click one of your pits to select it.",
        "help_2": "Press A/D to change pit, left/right to change direction.",
        "help_3": "Press Space/Enter to move the selected pit.",
        "help_4": "If you meet an empty pit then a filled pit, you capture it.",
        "help_5": "Online: one player hosts, the other joins with IP:PORT.",
        "help_6": "Press Esc to return to menu.",
        "rps_title": "ROCK PAPER SCISSORS",
        "rps_rock": "Rock",
        "rps_paper": "Paper",
        "rps_scissors": "Scissors",
        "rps_draw": "DRAW! CHOOSE AGAIN",
        "rps_win": "YOU WIN! YOU GO FIRST",
        "rps_lose": "COMPUTER WINS! COMPUTER GOES FIRST",
        "player_1": "Player 1",
        "player_2": "Player 2",
        "player_ai": "Computer",
        "player_opponent": "Opponent",
        "turn": "Turn",
        "you": "You",
        "direction": "Direction",
        "direction_right": "RIGHT",
        "direction_left": "LEFT",
        "game_over": "GAME OVER",
        "draw": "DRAW",
        "you_win": "YOU WIN",
        "opponent_win": "OPPONENT WINS",
        "player_1_win": "PLAYER 1 WINS",
        "player_2_win": "PLAYER 2 WINS",
        "ai_win": "COMPUTER WINS",
        "replay_hint": "Press Enter or R to play again",
        "menu_hint": "Press Esc to return to menu",
        "online_title": "ONLINE MATCH",
        "host_ip": "Host IP: {address}",
        "join_prompt": "Enter IP:PORT to join",
        "host": "HOST",
        "join": "JOIN",
        "online_opening": "Opening online room...",
        "online_waiting": "Waiting for opponent at {address}",
        "online_invalid": "Invalid IP address",
        "online_connected_to": "Connected to {address}",
        "online_connected_first": "Connected. You move first.",
        "online_connected_wait": "Connected. Wait for your turn.",
        "online_lost": "Connection lost",
        "online_host_error": "Host error: {error}",
        "online_join_error": "Connection error: {error}",
        "settings_title": "SETTINGS",
        "settings_sound": "Sound",
        "settings_language": "Language",
        "settings_theme": "Board Theme",
        "settings_status_on": "On",
        "settings_status_off": "Off",
        "language_vi": "Vietnamese",
        "language_en": "English",
    },
}


def load_font(size, bold=False):
    if not pygame.font.get_init():
        pygame.font.init()

    font_path = os.path.join(ASSETS_DIR, "BeVietnamPro-Bold.ttf")
    try:
        return pygame.font.Font(font_path, size)
    except (pygame.error, FileNotFoundError):
        return pygame.font.SysFont("Arial", size, bold=bold)


def _load_settings():
    settings = DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            loaded = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return settings

    if isinstance(loaded, dict):
        settings.update({key: loaded[key] for key in DEFAULT_SETTINGS if key in loaded})
    return settings


def save_settings():
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(SETTINGS, file, ensure_ascii=False, indent=2)
    except OSError:
        pass


SETTINGS = _load_settings()


def get_setting(name):
    return SETTINGS.get(name, DEFAULT_SETTINGS[name])


def set_setting(name, value):
    SETTINGS[name] = value
    save_settings()


def is_sound_enabled():
    return bool(get_setting("sound"))


def toggle_sound():
    set_setting("sound", not is_sound_enabled())


def get_language():
    language = get_setting("language")
    return language if language in TRANSLATIONS else DEFAULT_SETTINGS["language"]


def cycle_language():
    order = ["vi", "en"]
    current = get_language()
    next_index = (order.index(current) + 1) % len(order)
    set_setting("language", order[next_index])


def get_theme_key():
    theme = get_setting("board_theme")
    return theme if theme in BOARD_THEMES else DEFAULT_SETTINGS["board_theme"]


def get_theme():
    return BOARD_THEMES[get_theme_key()]


def cycle_board_theme():
    keys = list(BOARD_THEMES.keys())
    current = get_theme_key()
    next_index = (keys.index(current) + 1) % len(keys)
    set_setting("board_theme", keys[next_index])


def tr(key, **kwargs):
    language = get_language()
    text = TRANSLATIONS.get(language, TRANSLATIONS["vi"]).get(key, key)
    return text.format(**kwargs) if kwargs else text


def get_theme_label():
    return BOARD_THEMES[get_theme_key()]["name"][get_language()]


font_title = load_font(60, True)
font_score = load_font(30, True)
font_small = load_font(20, True)
font_symbol = pygame.font.SysFont("Segoe UI Symbol", 60)
