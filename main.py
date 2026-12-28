# ==================================================
# NEON SNAKE - ULTIMATE EDITION
# PART 1 / 8 - SETUP + COLORS + AUDIO
# ==================================================

import pygame
import random
import sys
import math
import heapq
import threading
import queue
import json
import io
import wave
import struct
import socket
import time

pygame.init()
pygame.font.init()

try:
    info = pygame.display.Info()
    WIDTH = info.current_w
    HEIGHT = info.current_h
    if WIDTH <= 0 or HEIGHT <= 0:
        raise ValueError
except Exception:
    WIDTH, HEIGHT = 1080, 1920

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("NEON SNAKE - ULTIMATE EDITION")

clock = pygame.time.Clock()

CELL = max(16, WIDTH // 22)
COLS = max(5, WIDTH // CELL)
ROWS = HEIGHT // CELL

PLAY_LEFT = 0
PLAY_RIGHT = COLS * CELL
PLAY_TOP = max(CELL * 4, (int(HEIGHT * 0.16) // CELL) * CELL)
PLAY_BOTTOM = ((HEIGHT - int(HEIGHT * 0.12)) // CELL) * CELL
PLAY_ROWS = max(5, (PLAY_BOTTOM - PLAY_TOP) // CELL)

PLAYFIELD_RECT = pygame.Rect(
    PLAY_LEFT, PLAY_TOP,
    PLAY_RIGHT - PLAY_LEFT,
    PLAY_ROWS * CELL
)

WALL_COLOR = (170, 70, 255)

BG_COLOR     = (8, 10, 20)
GRID_COLOR   = (18, 22, 35)
SNAKE_HEAD   = (0, 255, 200)
SNAKE_BODY   = (0, 120, 90)
RED_HEAD     = (255, 60, 100)
RED_BODY     = (150, 10, 40)
TEXT_COLOR   = (220, 230, 255)
GAMEOVER     = (255, 60, 60)
WIN_COLOR    = (0, 255, 100)
SKULL_COLOR  = (200, 200, 210)
BTN_SHADOW   = (10, 12, 20)
WHITE        = (255, 255, 255)
BLACK        = (0, 0, 0)
CYAN         = (60, 240, 255)
PURPLE       = (180, 100, 255)

BTN_COLORS = [
    (0, 200, 100),
    (50, 150, 255),
    (200, 100, 255),
    (255, 180, 50),
    (255, 80, 120),
    (60, 240, 255),
    (220, 80, 220),
]

BTN_GREEN  = (0, 200, 100)
BTN_RED    = (220, 50, 50)
BTN_YELLOW = (220, 180, 0)

PLAYER_SKINS = {
    "NEON GREEN": {"head": (0, 255, 200),   "body": (0, 120, 90)},
    "BLUE":       {"head": (50, 150, 255),  "body": (20, 65, 160)},
    "PURPLE":     {"head": (180, 100, 255), "body": (90, 40, 160)},
    "GOLD":       {"head": (255, 215, 50),  "body": (160, 110, 10)},
    "PINK":       {"head": (255, 100, 200), "body": (150, 40, 110)},
    "CYAN":       {"head": (60, 240, 255),  "body": (20, 120, 160)},
    "WHITE":      {"head": (245, 245, 255), "body": (130, 140, 170)}
}

selected_skin = "NEON GREEN"
SNAKE_HEAD = PLAYER_SKINS[selected_skin]["head"]
SNAKE_BODY = PLAYER_SKINS[selected_skin]["body"]

def get_font(size):
    try:
        return pygame.font.Font(None, size)
    except Exception:
        return pygame.font.SysFont("arial", size)

font_big   = get_font(int(WIDTH * 0.10))
font_med   = get_font(int(WIDTH * 0.06))
font_small = get_font(int(WIDTH * 0.04))
font_btn   = get_font(int(WIDTH * 0.05))

BIG_FONT   = font_big
FONT       = font_med
SMALL_FONT = font_small

music_enabled = True
sfx_enabled   = True
music_volume  = 0.35
sfx_volume    = 0.65
audio_ready   = False

try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    audio_ready = True
except Exception as error:
    print("Audio initialization:", error)

TARGET_SCORE = 20
FPS = 60
game_time = 0.0
particles = []

INVERT_SWIPE_X = False
INVERT_SWIPE_Y = False# ==================================================
# PART 2 / 8 - AUDIO + NEON GRAPHICS
# ==================================================

def make_tone(frequency, duration, volume=0.3):
    if not audio_ready:
        return None
    sample_rate = 22050
    samples = int(sample_rate * duration)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        frames = bytearray()
        for i in range(samples):
            t = i / sample_rate
            envelope = min(1.0, i / max(1, sample_rate * 0.01))
            envelope *= max(0.0, 1.0 - i / samples)
            value = math.sin(2 * math.pi * frequency * t) * volume * envelope
            frames.extend(struct.pack("<h", int(value * 32767)))
        wav.writeframes(bytes(frames))
    buffer.seek(0)
    try:
        return pygame.mixer.Sound(buffer)
    except Exception:
        return None

def make_music():
    if not audio_ready:
        return None
    sample_rate = 22050
    notes = [261.63, 329.63, 392.00, 329.63, 293.66, 349.23, 440.00, 349.23,
             261.63, 329.63, 392.00, 523.25, 440.00, 392.00, 329.63, 293.66]
    note_duration = 0.22
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(sample_rate)
        frames = bytearray()
        for frequency in notes:
            count = int(sample_rate * note_duration)
            for i in range(count):
                t = i / sample_rate
                envelope = min(1.0, i / 300) * max(0.0, 1.0 - i / count)
                tone = math.sin(2 * math.pi * frequency * t)
                soft_harmony = math.sin(2 * math.pi * frequency * 2 * t) * 0.15
                value = (tone + soft_harmony) * 0.10 * envelope
                frames.extend(struct.pack("<h", int(value * 32767)))
        wav.writeframes(bytes(frames))
    buffer.seek(0)
    try:
        return pygame.mixer.Sound(buffer)
    except Exception:
        return None

SOUND_EAT   = make_tone(660, 0.12, 0.35)
SOUND_STAR  = make_tone(880, 0.25, 0.35)
SOUND_SKULL = make_tone(180, 0.35, 0.35)
SOUND_WIN   = make_tone(1046, 0.5, 0.35)
SOUND_LOSE  = make_tone(150, 0.5, 0.35)
SOUND_CLICK = make_tone(440, 0.07, 0.25)
BACKGROUND_MUSIC = make_music()

def play_sound(sound):
    if not audio_ready or not sfx_enabled: return
    if sound:
        try:
            sound.set_volume(sfx_volume); sound.play()
        except Exception: pass

def start_music():
    if not audio_ready or not music_enabled: return
    if BACKGROUND_MUSIC:
        try:
            BACKGROUND_MUSIC.set_volume(music_volume)
            if not pygame.mixer.get_busy(): BACKGROUND_MUSIC.play(loops=-1)
        except Exception: pass

def stop_music():
    if audio_ready: pygame.mixer.stop()

def toggle_music():
    global music_enabled
    music_enabled = not music_enabled
    if music_enabled: start_music()
    else: stop_music()

def toggle_sfx():
    global sfx_enabled
    sfx_enabled = not sfx_enabled

def draw_glow(surface, color, pos, radius, glow_radius=8):
    glow_surf = pygame.Surface((radius*2+glow_radius*2, radius*2+glow_radius*2), pygame.SRCALPHA)
    for i in range(glow_radius, 0, -1):
        alpha = int(60 * (i / glow_radius))
        pygame.draw.circle(glow_surf, (color[0], color[1], color[2], alpha),
                           (radius+glow_radius, radius+glow_radius), radius+i)
    surface.blit(glow_surf, (pos[0]-radius-glow_radius, pos[1]-radius-glow_radius))

def change_snake_color(skin_name):
    global selected_skin, SNAKE_HEAD, SNAKE_BODY
    if skin_name not in PLAYER_SKINS: return
    selected_skin = skin_name
    SNAKE_HEAD = PLAYER_SKINS[skin_name]["head"]
    SNAKE_BODY = PLAYER_SKINS[skin_name]["body"]

def draw_snake(snake, head_col, body_col):
    if not snake: return
    n = len(snake)
    for i in range(n - 1, 0, -1):
        x1, y1 = snake[i]; x2, y2 = snake[i - 1]
        c1 = (CELL // 2 + x1 * CELL, PLAY_TOP + CELL // 2 + y1 * CELL)
        c2 = (CELL // 2 + x2 * CELL, PLAY_TOP + CELL // 2 + y2 * CELL)
        if abs(x1-x2) > 1 or abs(y1-y2) > 1:
            pygame.draw.circle(screen, body_col, c1, (CELL - 4) // 2); continue
        t_val = i / max(1, n - 1)
        r = int(head_col[0]*(1-t_val) + body_col[0]*t_val)
        g = int(head_col[1]*(1-t_val) + body_col[1]*t_val)
        b = int(head_col[2]*(1-t_val) + body_col[2]*t_val)
        color = (r, g, b)
        pygame.draw.line(screen, color, c1, c2, CELL - 4)
        pygame.draw.circle(screen, color, c1, (CELL - 4) // 2)
        if i % 2 == 0:
            pygame.draw.circle(screen, (min(255,r+50),min(255,g+50),min(255,b+50)), (c1[0]-2,c1[1]-2), max(1, CELL//10))
            pygame.draw.circle(screen, (max(0,r-40),max(0,g-40),max(0,b-40)), (c1[0]+2,c1[1]+2), max(1, CELL//14))
    hx, hy = snake[0]
    hcx = CELL // 2 + hx * CELL; hcy = PLAY_TOP + CELL // 2 + hy * CELL
    draw_glow(screen, head_col, (hcx, hcy), CELL // 2, 12)
    pygame.draw.circle(screen, head_col, (hcx, hcy), CELL // 2 - 1)
    for ex in [-CELL // 4, CELL // 4]:
        pygame.draw.circle(screen, WHITE, (hcx + ex, hcy - 4), max(2, CELL // 6))
        pygame.draw.circle(screen, BLACK, (hcx + ex, hcy - 4), max(1, CELL // 12))

def draw_food(pos, food_type, t_val):
    if pos is None: return
    ft = (food_type or "").lower()
    x, y = pos
    cx = x * CELL + CELL // 2; cy = PLAY_TOP + y * CELL + CELL // 2
    if ft == "apple":
        pulse = math.sin(t_val * 6 + x + y) * 2
        r = CELL // 2 - 4 + pulse
        draw_glow(screen, (255, 50, 50), (cx, cy), int(r), 8)
        pygame.draw.circle(screen, (220, 30, 30), (cx, cy), max(1, int(r)))
        pygame.draw.ellipse(screen, (50, 200, 50), (cx - 3, cy - int(r) - 5, 7, 6))
    elif ft == "star":
        pulse = math.sin(t_val * 6 + x + y) * 2
        r = CELL // 2 - 4 + pulse
        draw_glow(screen, (255, 220, 50), (cx, cy), int(r), 14)
        points = []
        for i in range(10):
            angle = math.pi / 2 + i * math.pi / 5 + t_val * 3
            rad = r if i % 2 == 0 else r // 2
            points.append((cx + rad * math.cos(angle), cy - rad * math.sin(angle)))
        pygame.draw.polygon(screen, (255, 200, 30), points)
    elif ft == "skull":
        draw_glow(screen, (255, 255, 255), (cx, cy), CELL // 2, 10)
        r = CELL // 2 - 2
        pygame.draw.circle(screen, SKULL_COLOR, (cx, cy), int(r))
        pygame.draw.rect(screen, SKULL_COLOR, (cx - int(r)//2, cy + int(r)//2 - 2, int(r), int(r)//2))
        eye_r = max(2, int(r) // 3)
        pygame.draw.circle(screen, BLACK, (cx - int(r)//2, cy - 2), eye_r)
        pygame.draw.circle(screen, BLACK, (cx + int(r)//2, cy - 2), eye_r)
        pygame.draw.polygon(screen, BLACK, [(cx, cy+2), (cx-3, cy+6), (cx+3, cy+6)])
        for i in range(-2, 3):
            if i == 0: continue
            pygame.draw.line(screen, BLACK, (cx+i*4, cy+int(r)//2-2), (cx+i*4, cy+int(r)//2+3), 1)

def draw_button(rect, color, text, font):
    pygame.draw.rect(screen, BTN_SHADOW, rect.move(4, 4), border_radius=15)
    pygame.draw.rect(screen, color, rect, border_radius=15)
    txt = font.render(text, True, WHITE)
    screen.blit(txt, txt.get_rect(center=rect.center))

def draw_playfield_walls():
    pygame.draw.rect(screen, WALL_COLOR, PLAYFIELD_RECT, 3, border_radius=3)
    inner = PLAYFIELD_RECT.inflate(-6, -6)
    pygame.draw.rect(screen, (90, 35, 145), inner, 1)# ==================================================
# PART 3 / 8 - LOGIC + A* AI
# ==================================================

def random_food(snake, existing=()):
    occupied = set(snake) | set(existing)
    available = [(x, y) for x in range(COLS) for y in range(PLAY_ROWS) if (x, y) not in occupied]
    if not available: return None
    return random.choice(available)


def dir_from_swipe(start, end, min_dist=40):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    if INVERT_SWIPE_X: dx = -dx
    if INVERT_SWIPE_Y: dy = -dy
    if abs(dx) < min_dist and abs(dy) < min_dist: return None
    if abs(dx) > abs(dy): return "right" if dx > 0 else "left"
    return "down" if dy > 0 else "up"


def apply_dir(direction, name):
    new = {"up": (0,-1), "down": (0,1), "left": (-1,0), "right": (1,0)}[name]
    if new[0] == -direction[0] and new[1] == -direction[1]: return direction
    return new


def get_astar_direction(start, target, red_body, green_body):
    if start == target: return None
    def heuristic(a, b): return abs(a[0]-b[0]) + abs(a[1]-b[1])
    obstacles = set(red_body[1:]) | set(green_body)
    if target in obstacles: obstacles.remove(target)
    open_set = [(heuristic(start, target), 0, start)]
    came_from = {}; g_score = {start: 0}; visited = set()
    while open_set:
        _, current_cost, current = heapq.heappop(open_set)
        if current in visited: continue
        visited.add(current)
        if current == target:
            path = [current]
            while current in came_from:
                current = came_from[current]; path.append(current)
            path.reverse()
            if len(path) > 1:
                nxt = path[1]
                dx = nxt[0] - start[0]; dy = nxt[1] - start[1]
                if dx > 1: dx = -1
                elif dx < -1: dx = 1
                if dy > 1: dy = -1
                elif dy < -1: dy = 1
                return dx, dy
            return None
        for dx, dy in ((1,0), (-1,0), (0,1), (0,-1)):
            nb = ((current[0]+dx)%COLS, (current[1]+dy)%PLAY_ROWS)
            if nb in obstacles: continue
            new_cost = current_cost + 1
            if new_cost < g_score.get(nb, float("inf")):
                g_score[nb] = new_cost; came_from[nb] = current
                heapq.heappush(open_set, (new_cost + heuristic(nb, target), new_cost, nb))
    return (1, 0)# ==================================================
# PART 4 / 8 - MENUS (start, color, sound, difficulty)
# ==================================================

def menu_background():
    screen.fill(BG_COLOR)
    for x in range(0, WIDTH, CELL): pygame.draw.line(screen, GRID_COLOR, (x,0), (x,HEIGHT), 1)
    for y in range(0, HEIGHT, CELL): pygame.draw.line(screen, GRID_COLOR, (0,y), (WIDTH,y), 1)


def draw_menu_title():
    title = font_big.render("NEON SNAKE", True, SNAKE_HEAD)
    screen.blit(title, title.get_rect(center=(WIDTH//2, int(HEIGHT*0.13))))
    subtitle = font_small.render("ULTIMATE EDITION", True, (180,190,220))
    screen.blit(subtitle, subtitle.get_rect(center=(WIDTH//2, int(HEIGHT*0.20))))


def make_menu_buttons(labels, start_y=None, width_ratio=0.68):
    btn_w = int(WIDTH * width_ratio); btn_h = max(48, int(HEIGHT * 0.06)); gap = max(8, int(HEIGHT * 0.010))
    total = len(labels) * btn_h + (len(labels) - 1) * gap
    if start_y is None: start_y = int(HEIGHT * 0.30)
    else:
        max_allowed = HEIGHT - total - int(HEIGHT * 0.12)
        if start_y + total > HEIGHT - int(HEIGHT * 0.10): start_y = max(int(HEIGHT * 0.22), max_allowed)
    buttons = []
    for i, label in enumerate(labels):
        rect = pygame.Rect(WIDTH//2 - btn_w//2, start_y + i*(btn_h+gap), btn_w, btn_h)
        buttons.append((rect, label, BTN_COLORS[i % len(BTN_COLORS)]))
    return buttons


def menu_events():
    for event in pygame.event.get():
        if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: return None
        if event.type == pygame.MOUSEBUTTONDOWN: return event.pos
        if event.type == pygame.FINGERDOWN: return (int(event.x*WIDTH), int(event.y*HEIGHT))
    return False


def show_menu_buttons(buttons):
    for rect, label, color in buttons: draw_button(rect, color, label, font_btn)


def show_start_screen():
    start_music()
    buttons = make_menu_buttons(["SINGLE PLAYER","LOCAL MULTIPLAYER","SNAKE COLORS","SOUND SETTINGS","EXIT"], start_y=int(HEIGHT*0.28))
    while True:
        menu_background(); draw_menu_title(); show_menu_buttons(buttons); pygame.display.flip()
        pos = menu_events()
        if pos is None: return "quit"
        if pos is False: clock.tick(30); continue
        for rect, label, color in buttons:
            if rect.collidepoint(pos):
                play_sound(SOUND_CLICK)
                if label == "SINGLE PLAYER": return "solo"
                elif label == "LOCAL MULTIPLAYER": return "local"
                elif label == "SNAKE COLORS": show_color_menu(); start_music()
                elif label == "SOUND SETTINGS": show_sound_menu(); start_music()
                elif label == "EXIT": return "quit"


def show_color_menu():
    skin_names = list(PLAYER_SKINS.keys()); pending_skin = None
    buttons = make_menu_buttons(skin_names, start_y=int(HEIGHT*0.28), width_ratio=0.72)
    margin = int(WIDTH*0.03); corner_w = int(WIDTH*0.28); corner_h = max(50, int(HEIGHT*0.065)); corner_y = int(HEIGHT*0.025)
    back_rect = pygame.Rect(margin, corner_y, corner_w, corner_h)
    ok_rect = pygame.Rect(WIDTH-margin-corner_w, corner_y, corner_w, corner_h)
    while True:
        menu_background(); draw_menu_title()
        title = font_med.render("CHOOSE YOUR COLOR", True, WHITE)
        screen.blit(title, title.get_rect(center=(WIDTH//2, int(HEIGHT*0.22))))
        show_menu_buttons(buttons)
        for rect, label, color in buttons:
            if label == pending_skin: pygame.draw.rect(screen, WHITE, rect, 3, border_radius=15)
        draw_button(back_rect, BTN_RED, "BACK", font_btn)
        if pending_skin is not None: draw_button(ok_rect, BTN_GREEN, "OK", font_btn)
        pygame.display.flip()
        pos = menu_events()
        if pos is None: return
        if pos is False: clock.tick(30); continue
        if back_rect.collidepoint(pos): play_sound(SOUND_CLICK); return
        if pending_skin is not None and ok_rect.collidepoint(pos): play_sound(SOUND_CLICK); change_snake_color(pending_skin); return
        for rect, label, color in buttons:
            if rect.collidepoint(pos): pending_skin = label; play_sound(SOUND_CLICK)


def show_sound_menu():
    while True:
        labels = ["MUSIC: ON" if music_enabled else "MUSIC: OFF", "SFX: ON" if sfx_enabled else "SFX: OFF", "BACK"]
        buttons = make_menu_buttons(labels, start_y=int(HEIGHT*0.38))
        menu_background(); draw_menu_title(); show_menu_buttons(buttons); pygame.display.flip()
        pos = menu_events()
        if pos is None: return
        if pos is False: clock.tick(30); continue
        for rect, label, color in buttons:
            if rect.collidepoint(pos):
                play_sound(SOUND_CLICK)
                if label.startswith("MUSIC"): toggle_music()
                elif label.startswith("SFX"): toggle_sfx()
                elif label == "BACK": return


def show_difficulty_menu():
    labels = ["EASY - 1 ENEMY", "MEDIUM - 2 ENEMIES", "HARD - 3 ENEMIES", "BACK"]
    buttons = make_menu_buttons(labels, start_y=int(HEIGHT*0.35))
    while True:
        menu_background(); draw_menu_title(); show_menu_buttons(buttons); pygame.display.flip()
        pos = menu_events()
        if pos is None: return -1
        if pos is False: clock.tick(30); continue
        for rect, label, color in buttons:
            if rect.collidepoint(pos):
                play_sound(SOUND_CLICK)
                if label.startswith("EASY"): return 1
                elif label.startswith("MEDIUM"): return 2
                elif label.startswith("HARD"): return 3
                elif label == "BACK": return -1# ==================================================
# PART 5 / 8 - NETWORK CORE (dynamic port + room code)
# ==================================================

import random as _random

NETWORK_PORT = 50505
MAX_PLAYERS = 4
MIN_PLAYERS = 2
ROOM_CODE = ""

network_inbox = queue.Queue()
network_outbox = queue.Queue()
network_players = {}
network_clients = {}
network_lock = threading.Lock()

network_host = False
network_connected = False
network_running = False
network_thread = None
network_socket = None

local_host_ip = ""
local_player_name = ""
local_player_id = ""
online_status = "OFFLINE"
last_state = None


def generate_room_code():
    return str(random.randint(1000, 9999))


def pick_free_port():
    for _ in range(60):
        p = random.randint(50000, 55000)
        try:
            test = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            test.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            test.bind(("0.0.0.0", p))
            test.close()
            return p
        except Exception:
            continue
    return 50505


def send_packet(sock, data):
    try:
        sock.sendall((json.dumps(data, ensure_ascii=False) + "\n").encode("utf-8"))
        return True
    except Exception: return False


def receive_packets(sock):
    buf = ""
    while network_running:
        try:
            data = sock.recv(4096)
            if not data: break
            buf += data.decode("utf-8", errors="ignore")
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                if not line.strip(): continue
                try: network_inbox.put(json.loads(line))
                except Exception: continue
        except Exception: break
    network_inbox.put({"type": "DISCONNECTED"})


def host_send_to_player(pid, data):
    with network_lock: sock = network_clients.get(pid)
    if sock: return send_packet(sock, data)
    return False


def host_broadcast(data):
    with network_lock: socks = list(network_clients.values())
    for s in socks: send_packet(s, data)


def handle_client(client, address):
    pid = str(time.time_ns()); pname = "Player"
    try:
        client.settimeout(10); f = client.makefile("r", encoding="utf-8")
        line = f.readline()
        if not line: client.close(); return
        join = json.loads(line)
        if join.get("type") != "JOIN": client.close(); return
        pname = str(join.get("name", "Player"))[:14]
        with network_lock:
            if len(network_players) >= MAX_PLAYERS:
                send_packet(client, {"type": "FULL"}); client.close(); return
            network_players[pid] = {"id": pid, "name": pname, "address": str(address)}
            network_clients[pid] = client
        send_packet(client, {"type": "WELCOME", "id": pid, "name": pname})
        host_broadcast({"type": "PLAYER_LIST", "players": [{"id": p, "name": info["name"]} for p, info in list(network_players.items())]})
        client.settimeout(None)
        for line in f:
            if not network_running: break
            try:
                pkt = json.loads(line); pkt["_from"] = pid; network_inbox.put(pkt)
            except Exception: continue
    except Exception: pass
    finally:
        with network_lock:
            network_players.pop(pid, None); network_clients.pop(pid, None)
        host_broadcast({"type": "PLAYER_LEFT", "id": pid, "name": pname})
        try: client.close()
        except Exception: pass


def local_server_worker():
    global network_running, network_socket
    srv = None
    try:
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("0.0.0.0", NETWORK_PORT)); srv.listen(MAX_PLAYERS - 1); srv.settimeout(1)
        network_socket = srv; network_running = True
        while network_running:
            try:
                client, addr = srv.accept()
                with network_lock: n = len(network_players)
                if n >= MAX_PLAYERS: send_packet(client, {"type": "FULL"}); client.close(); continue
                threading.Thread(target=handle_client, args=(client, addr), daemon=True).start()
            except socket.timeout: continue
            except OSError: break
    except Exception as e: network_inbox.put({"type": "SERVER_ERROR", "message": str(e)})
    finally:
        network_running = False
        if srv:
            try: srv.close()
            except Exception: pass


def start_local_server():
    global network_thread, network_running, network_host, NETWORK_PORT, ROOM_CODE
    if network_running: return True
    NETWORK_PORT = pick_free_port()
    ROOM_CODE = generate_room_code()
    network_host = True
    network_running = True
    network_thread = threading.Thread(target=local_server_worker, daemon=True)
    network_thread.start(); return True


def connect_local_client(host_ip, player_name="Player", port=None):
    global network_socket, network_connected, local_player_name, network_running
    if port is None: port = 50505
    try:
        cli = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        cli.settimeout(8); cli.connect((host_ip, port))
        local_player_name = player_name
        send_packet(cli, {"type": "JOIN", "name": player_name})
        cli.settimeout(None); network_socket = cli; network_connected = True; network_running = True
        threading.Thread(target=receive_packets, args=(cli,), daemon=True).start()
        return True
    except Exception as e:
        network_connected = False
        network_inbox.put({"type": "CLIENT_ERROR", "message": str(e)})
        return False


def stop_local_network():
    global network_running, network_connected, network_host, network_socket
    # ✅ اگر میزبانیم، به همه‌ی مهمان‌ها اطلاع بده که اتاق نابود شد
    if network_host:
        try:
            host_broadcast({"type": "HOST_LEFT"})
        except Exception:
            pass
    network_running = False; network_connected = False; network_host = False
    with network_lock:
        clients = list(network_clients.values()); network_clients.clear(); network_players.clear()
    for c in clients:
        try: c.shutdown(socket.SHUT_RDWR)
        except Exception: pass
        try: c.close()
        except Exception: pass
    if network_socket:
        try: network_socket.close()
        except Exception: pass
        network_socket = None
    while not network_inbox.empty():
        try: network_inbox.get_nowait()
        except Exception: break
    return True


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]; s.close(); return ip
    except Exception:
        try: return socket.gethostbyname(socket.gethostname())
        except Exception: return "127.0.0.1"# ==================================================
# PART 6 / 8 - LOBBY + INPUT SCREENS
# ==================================================

def draw_lobby(players, is_host, status_text=""):
    menu_background(); draw_menu_title()
    title = font_med.render("LOBBY", True, CYAN)
    screen.blit(title, title.get_rect(center=(WIDTH//2, int(HEIGHT*0.26))))
    count = font_small.render(f"PLAYERS: {len(players)}/{MAX_PLAYERS}", True, WHITE)
    screen.blit(count, count.get_rect(center=(WIDTH//2, int(HEIGHT*0.32))))
    start_y = int(HEIGHT*0.38); card_h = int(HEIGHT*0.055); gap = int(HEIGHT*0.012)
    for i, p in enumerate(players[:MAX_PLAYERS]):
        y = start_y + i*(card_h+gap); color = BTN_COLORS[i % len(BTN_COLORS)]
        rect = pygame.Rect(int(WIDTH*0.10), y, int(WIDTH*0.80), card_h)
        pygame.draw.rect(screen, color, rect, border_radius=12)
        pygame.draw.rect(screen, WHITE, rect, 2, border_radius=12)
        nm = font_small.render(p["name"], True, WHITE)
        screen.blit(nm, (rect.x + 20, rect.centery - nm.get_height()//2))
        tag = "HOST" if p["id"] == "HOST" else "P2"
        if p["id"] == local_player_id: tag += " (YOU)"
        tg = font_small.render(tag, True, WHITE)
        screen.blit(tg, (rect.right - tg.get_width() - 20, rect.centery - tg.get_height()//2))
    if is_host:
        hint_text = "TAP TO START" if len(players) >= MIN_PLAYERS else f"NEED {MIN_PLAYERS - len(players)} MORE PLAYER(S)"
        hint_color = BTN_GREEN if len(players) >= MIN_PLAYERS else (200,180,80)
    else:
        hint_text = "WAITING FOR HOST TO START"; hint_color = CYAN
    hint = font_small.render(hint_text, True, hint_color)
    screen.blit(hint, hint.get_rect(center=(WIDTH//2, int(HEIGHT*0.85))))
    if status_text:
        st = font_small.render(status_text, True, GAMEOVER)
        screen.blit(st, st.get_rect(center=(WIDTH//2, int(HEIGHT*0.90))))
    pygame.display.flip()


def show_name_input():
    name = ""; field_active = False
    input_rect = pygame.Rect(WIDTH//2 - int(WIDTH*0.38), int(HEIGHT*0.45), int(WIDTH*0.76), max(60, int(HEIGHT*0.08)))
    ok_rect = pygame.Rect(WIDTH//2 - int(WIDTH*0.22), int(HEIGHT*0.62), int(WIDTH*0.44), max(55, int(HEIGHT*0.075)))
    back_rect = pygame.Rect(WIDTH//2 - int(WIDTH*0.22), int(HEIGHT*0.72), int(WIDTH*0.44), max(55, int(HEIGHT*0.075)))
    pygame.key.start_text_input(); pygame.key.set_text_input_rect(input_rect)
    try:
        while True:
            menu_background(); draw_menu_title()
            label = font_med.render("ENTER YOUR NAME", True, WHITE)
            screen.blit(label, label.get_rect(center=(WIDTH//2, int(HEIGHT*0.36))))
            box_color = (40,60,100) if field_active else (25,40,70)
            border_color = WHITE if field_active else CYAN
            pygame.draw.rect(screen, box_color, input_rect, border_radius=12)
            pygame.draw.rect(screen, border_color, input_rect, 3 if field_active else 2, border_radius=12)
            value = font_med.render(name if name else "TAP HERE TO TYPE", True, WHITE if name else (100,110,130))
            screen.blit(value, value.get_rect(center=input_rect.center))
            if field_active and name:
                cursor_x = input_rect.centerx + value.get_width()//2 + 4
                if int(time.time()*2) % 2 == 0:
                    pygame.draw.line(screen, WHITE, (cursor_x, input_rect.centery-15), (cursor_x, input_rect.centery+15), 2)
            draw_button(ok_rect, BTN_GREEN, "OK", font_btn)
            draw_button(back_rect, BTN_RED, "BACK", font_btn)
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT: return None
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if input_rect.collidepoint(event.pos):
                        field_active = True; pygame.key.start_text_input(); pygame.key.set_text_input_rect(input_rect)
                    elif ok_rect.collidepoint(event.pos) and name.strip(): return name.strip()
                    elif back_rect.collidepoint(event.pos): return None
                    else: field_active = False
                if event.type == pygame.FINGERDOWN:
                    pos = (int(event.x*WIDTH), int(event.y*HEIGHT))
                    if input_rect.collidepoint(pos):
                        field_active = True; pygame.key.start_text_input(); pygame.key.set_text_input_rect(input_rect)
                    elif ok_rect.collidepoint(pos) and name.strip(): return name.strip()
                    elif back_rect.collidepoint(pos): return None
                    else: field_active = False
                if event.type == pygame.TEXTINPUT and field_active:
                    if len(name) < 14: name += event.text
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE and field_active: name = name[:-1]
                    elif event.key == pygame.K_RETURN and field_active and name.strip(): return name.strip()
                    elif event.key == pygame.K_ESCAPE: return None
            clock.tick(30)
    finally: pygame.key.stop_text_input()


def show_ip_entry():
    ip = ""; port = ""
    ip_rect = pygame.Rect(WIDTH//2 - int(WIDTH*0.40), int(HEIGHT*0.32), int(WIDTH*0.80), max(60, int(HEIGHT*0.075)))
    port_rect = pygame.Rect(WIDTH//2 - int(WIDTH*0.40), int(HEIGHT*0.47), int(WIDTH*0.80), max(60, int(HEIGHT*0.075)))
    ok_rect = pygame.Rect(WIDTH//2 - int(WIDTH*0.22), int(HEIGHT*0.62), int(WIDTH*0.44), max(55, int(HEIGHT*0.075)))
    back_rect = pygame.Rect(WIDTH//2 - int(WIDTH*0.22), int(HEIGHT*0.72), int(WIDTH*0.44), max(55, int(HEIGHT*0.075)))
    active_field = "ip"
    pygame.key.start_text_input(); pygame.key.set_text_input_rect(ip_rect)
    try:
        while True:
            menu_background(); draw_menu_title()
            lbl1 = font_small.render("HOST IP ADDRESS", True, WHITE)
            screen.blit(lbl1, lbl1.get_rect(center=(WIDTH//2, int(HEIGHT*0.26))))
            bc1 = WHITE if active_field == "ip" else CYAN
            pygame.draw.rect(screen, (40,60,100) if active_field == "ip" else (25,40,70), ip_rect, border_radius=12)
            pygame.draw.rect(screen, bc1, ip_rect, 3, border_radius=12)
            val1 = font_med.render(ip if ip else "e.g. 192.168.1.5", True, WHITE if ip else (100,110,130))
            screen.blit(val1, val1.get_rect(center=ip_rect.center))

            lbl2 = font_small.render("PORT", True, WHITE)
            screen.blit(lbl2, lbl2.get_rect(center=(WIDTH//2, int(HEIGHT*0.42))))
            bc2 = WHITE if active_field == "port" else CYAN
            pygame.draw.rect(screen, (40,60,100) if active_field == "port" else (25,40,70), port_rect, border_radius=12)
            pygame.draw.rect(screen, bc2, port_rect, 3, border_radius=12)
            val2 = font_med.render(port if port else "e.g. 52341", True, WHITE if port else (100,110,130))
            screen.blit(val2, val2.get_rect(center=port_rect.center))

            draw_button(ok_rect, BTN_GREEN, "CONNECT", font_btn)
            draw_button(back_rect, BTN_RED, "BACK", font_btn)
            pygame.display.flip()

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    if ip_rect.collidepoint(ev.pos):
                        active_field = "ip"; pygame.key.set_text_input_rect(ip_rect)
                    elif port_rect.collidepoint(ev.pos):
                        active_field = "port"; pygame.key.set_text_input_rect(port_rect)
                    elif ok_rect.collidepoint(ev.pos) and ip.strip() and port.strip():
                        try: return (ip.strip(), int(port.strip()))
                        except ValueError: return None
                    elif back_rect.collidepoint(ev.pos): return None
                if ev.type == pygame.FINGERDOWN:
                    p = (int(ev.x*WIDTH), int(ev.y*HEIGHT))
                    if ip_rect.collidepoint(p):
                        active_field = "ip"; pygame.key.set_text_input_rect(ip_rect)
                    elif port_rect.collidepoint(p):
                        active_field = "port"; pygame.key.set_text_input_rect(port_rect)
                    elif ok_rect.collidepoint(p) and ip.strip() and port.strip():
                        try: return (ip.strip(), int(port.strip()))
                        except ValueError: return None
                    elif back_rect.collidepoint(p): return None
                if ev.type == pygame.TEXTINPUT:
                    if active_field == "ip" and len(ip) < 20: ip += ev.text
                    elif active_field == "port" and len(port) < 5 and ev.text.isdigit(): port += ev.text
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_BACKSPACE:
                        if active_field == "ip": ip = ip[:-1]
                        elif active_field == "port": port = port[:-1]
                    elif ev.key == pygame.K_RETURN and ip.strip() and port.strip():
                        try: return (ip.strip(), int(port.strip()))
                        except ValueError: return None
                    elif ev.key == pygame.K_ESCAPE: return None
            clock.tick(30)
    finally: pygame.key.stop_text_input()


def show_host_address():
    global local_host_ip
    local_host_ip = get_local_ip()
    back_rect = pygame.Rect(int(WIDTH*0.18), int(HEIGHT*0.78), int(WIDTH*0.64), int(HEIGHT*0.075))
    while True:
        clock.tick(30); menu_background()
        title = font_med.render("LOCAL ROOM", True, CYAN)
        screen.blit(title, title.get_rect(center=(WIDTH//2, int(HEIGHT*0.18))))

        ip_lbl = font_small.render("IP ADDRESS", True, (180,190,210))
        screen.blit(ip_lbl, ip_lbl.get_rect(center=(WIDTH//2, int(HEIGHT*0.28))))
        ip_txt = font_med.render(local_host_ip, True, WHITE)
        screen.blit(ip_txt, ip_txt.get_rect(center=(WIDTH//2, int(HEIGHT*0.34))))

        port_lbl = font_small.render("PORT", True, (180,190,210))
        screen.blit(port_lbl, port_lbl.get_rect(center=(WIDTH//2, int(HEIGHT*0.44))))
        port_txt = font_med.render(str(NETWORK_PORT), True, CYAN)
        screen.blit(port_txt, port_txt.get_rect(center=(WIDTH//2, int(HEIGHT*0.50))))

        code_lbl = font_small.render("ROOM CODE", True, (180,190,210))
        screen.blit(code_lbl, code_lbl.get_rect(center=(WIDTH//2, int(HEIGHT*0.60))))
        code_txt = font_big.render(ROOM_CODE, True, WIN_COLOR)
        screen.blit(code_txt, code_txt.get_rect(center=(WIDTH//2, int(HEIGHT*0.69))))

        draw_button(back_rect, BTN_RED, "BACK", font_btn)
        pygame.display.flip()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE: return local_host_ip
                if ev.key == pygame.K_RETURN: return local_host_ip
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if back_rect.collidepoint(ev.pos): return None
            if ev.type == pygame.FINGERDOWN:
                p = (int(ev.x*WIDTH), int(ev.y*HEIGHT))
                if back_rect.collidepoint(p): return None


def show_online_menu():
    labels = ["CREATE LOCAL ROOM", "JOIN LOCAL ROOM", "BACK"]
    buttons = make_menu_buttons(labels, start_y=int(HEIGHT*0.38), width_ratio=0.78)
    while True:
        menu_background(); draw_menu_title()
        sub = font_small.render("SAME WIFI MULTIPLAYER", True, CYAN)
        screen.blit(sub, sub.get_rect(center=(WIDTH//2, int(HEIGHT*0.27))))
        show_menu_buttons(buttons); pygame.display.flip()
        pos = menu_events()
        if pos is None: return "back"
        if pos is False: clock.tick(30); continue
        for rect, label, color in buttons:
            if rect.collidepoint(pos):
                play_sound(SOUND_CLICK)
                if label == "CREATE LOCAL ROOM": return "create"
                elif label == "JOIN LOCAL ROOM": return "join"
                elif label == "BACK": return "back"# ==================================================
# PART 7 / 8 - SOLO GAMEPLAY
# ==================================================

CHASE_ROUND_TIME = 90
CHASE_TARGET_SCORE = 20
CHASE_STATE = "LOBBY"
CHASE_ROUNDS = 3
CHASE_ROUND_NUMBER = 1
CHASE_TIME_LEFT = CHASE_ROUND_TIME
CHASE_PLAYERS = []
CHASE_SCORES = {}
CHASE_RUNNER_ID = None
CHASE_ROUND_START = 0
CHASE_WINNER = None
CHASE_COLORS = [(0,255,190), (40,150,255), (190,80,255), (255,210,50)]


def run_single_player(difficulty):
    enemy_count = difficulty
    snake = [(COLS//2, PLAY_ROWS//2), (COLS//2 - 1, PLAY_ROWS//2)]
    direction = (1, 0); pending_dir = direction
    score = 0; base_speed = 6 + difficulty
    move_interval = 1.0 / base_speed; accumulator = 0.0
    next_star_score = 5; next_skull_score = 10
    star_active = False; skull_active = False; star_pos = None; skull_pos = None
    enemies = []
    for i in range(enemy_count):
        ex = 3 + i*3; ey = 3 + i*2
        eb = [(ex%COLS, ey%PLAY_ROWS), (ex%COLS, (ey+1)%PLAY_ROWS)]
        enemies.append({"body": eb, "dir": (0,-1)})
    def occupied_set():
        s = set(snake)
        for e in enemies: s |= set(e["body"])
        return s
    apple_pos = random_food(snake, occupied_set())
    last_tick = time.time(); game_over = False; win = False; lost_msg = ""
    swipe_start = None; swipe_start_mouse = None
    def _try_place_special():
        nonlocal apple_pos, star_pos, skull_pos, star_active, skull_active
        if not star_active and score >= next_star_score:
            ex = random_food(snake, occupied_set() | ({apple_pos} if apple_pos else set()))
            if ex: star_pos = ex; star_active = True
        if not skull_active and score >= next_skull_score:
            ex = random_food(snake, occupied_set() | ({apple_pos} if apple_pos else set()) | ({star_pos} if star_pos else set()))
            if ex: skull_pos = ex; skull_active = True
    while True:
        dt = time.time() - last_tick; last_tick = time.time(); game_time = time.time()
        if dt > 0.15: dt = 0.15
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: return
                if not game_over:
                    if event.key in (pygame.K_UP, pygame.K_w) and direction != (0,1): pending_dir = (0,-1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0,-1): pending_dir = (0,1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1,0): pending_dir = (-1,0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1,0): pending_dir = (1,0)
            if event.type == pygame.FINGERDOWN and not game_over: swipe_start = (event.x*WIDTH, event.y*HEIGHT)
            if event.type == pygame.FINGERUP and not game_over:
                if swipe_start is not None:
                    end = (event.x*WIDTH, event.y*HEIGHT)
                    d = dir_from_swipe(swipe_start, end, min_dist=40)
                    if d: pending_dir = apply_dir(direction, d)
                swipe_start = None
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over: swipe_start_mouse = event.pos
            if event.type == pygame.MOUSEBUTTONUP and not game_over:
                if swipe_start_mouse is not None:
                    d = dir_from_swipe(swipe_start_mouse, event.pos, min_dist=40)
                    if d: pending_dir = apply_dir(direction, d)
                    swipe_start_mouse = None
            if game_over and event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN): return
        if not game_over:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                if direction != (0,1): pending_dir = (0,-1)
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                if direction != (0,-1): pending_dir = (0,1)
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                if direction != (1,0): pending_dir = (-1,0)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                if direction != (-1,0): pending_dir = (1,0)
        if not game_over:
            accumulator += dt; moves_this_frame = 0
            while accumulator >= move_interval and moves_this_frame < 3:
                accumulator -= move_interval; moves_this_frame += 1
                direction = pending_dir
                hx, hy = snake[0]
                nh = ((hx+direction[0])%COLS, (hy+direction[1])%PLAY_ROWS)
                if nh in snake:
                    game_over = True; lost_msg = "YOU HIT YOURSELF"; play_sound(SOUND_LOSE); break
                hit = False
                for e in enemies:
                    if nh in e["body"]: hit = True; break
                if hit:
                    game_over = True; lost_msg = "YOU HIT AN ENEMY"; play_sound(SOUND_LOSE); break
                snake.insert(0, nh); ate = False
                if apple_pos is not None and nh == apple_pos:
                    score += 1; play_sound(SOUND_EAT); apple_pos = random_food(snake, occupied_set()); ate = True
                if star_active and star_pos is not None and nh == star_pos:
                    score += 3; play_sound(SOUND_STAR); star_active = False; star_pos = None; next_star_score += 5; ate = True
                if skull_active and skull_pos is not None and nh == skull_pos:
                    play_sound(SOUND_SKULL); skull_active = False; skull_pos = None; next_skull_score += 10
                    if len(enemies) == 1:
                        game_over = True; win = True; play_sound(SOUND_WIN); break
                    else:
                        enemies.pop(); lost_msg = "ENEMY ELIMINATED!"; ate = True
                if not ate: snake.pop()
                if not game_over and score >= TARGET_SCORE:
                    game_over = True; win = True; play_sound(SOUND_WIN); break
                _try_place_special()
                for e in enemies:
                    target = snake[0]
                    nd = get_astar_direction(e["body"][0], target, e["body"], snake)
                    if nd: e["dir"] = nd
                    ehx, ehy = e["body"][0]
                    neh = ((ehx+e["dir"][0])%COLS, (ehy+e["dir"][1])%PLAY_ROWS)
                    if neh in e["body"]: continue
                    if neh in snake:
                        game_over = True; lost_msg = "ENEMY CAUGHT YOU"; play_sound(SOUND_LOSE); break
                    e["body"].insert(0, neh); e["body"].pop()
                    if len(e["body"]) > 12: e["body"] = e["body"][:12]
                if game_over: break
        screen.fill(BG_COLOR)
        for x in range(0, PLAY_RIGHT, CELL): pygame.draw.line(screen, GRID_COLOR, (x, PLAY_TOP), (x, PLAY_TOP+PLAY_ROWS*CELL), 1)
        for y in range(PLAY_TOP, PLAY_TOP+PLAY_ROWS*CELL, CELL): pygame.draw.line(screen, GRID_COLOR, (PLAY_LEFT, y), (PLAY_RIGHT, y), 1)
        draw_playfield_walls()
        if apple_pos is not None: draw_food(apple_pos, "apple", game_time)
        if star_active and star_pos is not None: draw_food(star_pos, "star", game_time)
        if skull_active and skull_pos is not None: draw_food(skull_pos, "skull", game_time)
        for e in enemies: draw_snake(e["body"], RED_HEAD, RED_BODY)
        draw_snake(snake, SNAKE_HEAD, SNAKE_BODY)
        hud = font_med.render(f"SCORE: {score}/{TARGET_SCORE}", True, TEXT_COLOR)
        screen.blit(hud, (PLAY_LEFT+15, 20))
        if len(enemies) > 0:
            ehud = font_small.render(f"ENEMIES: {len(enemies)}", True, RED_HEAD)
            screen.blit(ehud, (PLAY_LEFT+15, 20+int(HEIGHT*0.05)))
        if not game_over:
            tip = font_small.render("SWIPE ANYWHERE TO MOVE", True, (100,130,160))
            screen.blit(tip, tip.get_rect(center=(WIDTH//2, HEIGHT-40)))
        if game_over:
            msg = "YOU WIN!" if win else "GAME OVER"
            mc = WIN_COLOR if win else GAMEOVER
            big = font_big.render(msg, True, mc)
            screen.blit(big, big.get_rect(center=(WIDTH//2, HEIGHT//2-60)))
            if not win and lost_msg:
                sub = font_med.render(lost_msg, True, TEXT_COLOR)
                screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2+20)))
            hint = font_small.render("TAP TO CONTINUE", True, (150,160,180))
            screen.blit(hint, hint.get_rect(center=(WIDTH//2, HEIGHT//2+110)))
        pygame.display.flip(); clock.tick(FPS)# ==================================================
# PART 8 / 8 - MULTIPLAYER + ROOM + MAIN
# ==================================================

def _all_snakes_occupied(snakes, extra=()):
    s = set()
    for body in snakes: s |= set(body)
    s |= set(extra)
    return s


def run_multiplayer_game(is_host):
    global last_state
    move_interval = 1.0 / 8; accumulator = 0.0; last_tick = time.time()
    game_over = False; win = False; lose_msg = ""
    direction = (1,0); pending_dir = (1,0)
    swipe_start = None; swipe_start_mouse = None
    host_snakes = {}; host_dirs = {}; host_alive = {}; host_scores = {}
    host_apple = None; host_star = None; host_skull = None
    host_star_active = False; host_skull_active = False
    host_next_star = 5; host_next_skull = 10; host_winner = None

    if is_host:
        ids = ["HOST"] + list(network_players.keys())
        starts = [(2,2,(1,0)), (COLS-3,2,(-1,0)), (2,PLAY_ROWS-3,(1,0)), (COLS-3,PLAY_ROWS-3,(-1,0))]
        for i, pid in enumerate(ids[:MAX_PLAYERS]):
            sx, sy, sd = starts[i]
            host_snakes[pid] = [(sx,sy), (sx,sy+1)]
            host_dirs[pid] = sd; host_alive[pid] = True; host_scores[pid] = 0
        occupied = _all_snakes_occupied(host_snakes.values())
        avail = [(x,y) for x in range(COLS) for y in range(PLAY_ROWS) if (x,y) not in occupied]
        if avail: host_apple = random.choice(avail)
        host_broadcast({
            "type":"STATE",
            "snakes":{p:[list(x) for x in b] for p,b in host_snakes.items()},
            "scores":host_scores,
            "alive":host_alive,
            "apple":list(host_apple) if host_apple else None,
            "star":None,"skull":None,"winner":None
        })

    while True:
        dt = time.time() - last_tick; last_tick = time.time(); game_time = time.time()
        if dt > 0.15: dt = 0.15

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE: return
                if not game_over:
                    if ev.key in (pygame.K_UP, pygame.K_w) and direction != (0,1): pending_dir = (0,-1)
                    elif ev.key in (pygame.K_DOWN, pygame.K_s) and direction != (0,-1): pending_dir = (0,1)
                    elif ev.key in (pygame.K_LEFT, pygame.K_a) and direction != (1,0): pending_dir = (-1,0)
                    elif ev.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1,0): pending_dir = (1,0)

            if ev.type == pygame.FINGERDOWN and not game_over: swipe_start = (ev.x*WIDTH, ev.y*HEIGHT)
            if ev.type == pygame.FINGERUP and not game_over:
                if swipe_start is not None:
                    end = (ev.x*WIDTH, ev.y*HEIGHT)
                    d = dir_from_swipe(swipe_start, end, min_dist=40)
                    if d: pending_dir = apply_dir(direction, d)
                swipe_start = None

            if ev.type == pygame.MOUSEBUTTONDOWN and not game_over: swipe_start_mouse = ev.pos
            if ev.type == pygame.MOUSEBUTTONUP and not game_over:
                if swipe_start_mouse is not None:
                    d = dir_from_swipe(swipe_start_mouse, ev.pos, min_dist=40)
                    if d: pending_dir = apply_dir(direction, d)
                    swipe_start_mouse = None

            if game_over and ev.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN): return

        if not game_over:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                if direction != (0,1): pending_dir = (0,-1)
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                if direction != (0,-1): pending_dir = (0,1)
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                if direction != (1,0): pending_dir = (-1,0)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                if direction != (-1,0): pending_dir = (1,0)

        # پردازش پیام‌های ورودی
        while not network_inbox.empty():
            try: pkt = network_inbox.get_nowait()
            except Exception: break
            if pkt is None: continue
            t = pkt.get("type")
            if t == "DISCONNECTED":
                game_over = True; lose_msg = "DISCONNECTED"; break
            if t == "HOST_LEFT" and not is_host:
                game_over = True; lose_msg = "HOST CLOSED THE ROOM"; break
            if t == "DIRECTION" and is_host:
                pid = pkt.get("_from"); d = pkt.get("direction")
                if pid in host_dirs and isinstance(d,(list,tuple)) and len(d)==2:
                    nd = (int(d[0]), int(d[1])); old = host_dirs[pid]
                    if not (nd[0]==-old[0] and nd[1]==-old[1]): host_dirs[pid] = nd
            if t == "PLAYER_LEFT" and is_host:
                pid = pkt.get("id")
                if pid in host_alive: host_alive[pid] = False
            if t == "STATE" and not is_host:
                last_state = pkt; winner = pkt.get("winner")
                if winner is not None:
                    game_over = True; win = (winner == local_player_id)
                    lose_msg = "YOU WIN!" if win else "OTHER PLAYER WON"

        if not is_host and direction != pending_dir:
            send_packet(network_socket, {"type":"DIRECTION","direction":list(pending_dir)})
            direction = pending_dir

        if not game_over and is_host and not host_winner:
            accumulator += dt
            while accumulator >= move_interval:
                accumulator -= move_interval
                for pid in list(host_snakes.keys()):
                    if not host_alive[pid]: continue
                    body = host_snakes[pid]; d = host_dirs[pid]; hx, hy = body[0]
                    nh = ((hx+d[0])%COLS, (hy+d[1])%PLAY_ROWS)
                    if (hx+d[0]<0 or hx+d[0]>=COLS or hy+d[1]<0 or hy+d[1]>=PLAY_ROWS):
                        host_alive[pid] = False; continue
                    if nh in body:
                        host_alive[pid] = False; continue
                    hit_other = False
                    for opid, obody in host_snakes.items():
                        if opid == pid or not host_alive[opid]: continue
                        if nh in obody: hit_other = True; break
                    if hit_other:
                        host_alive[pid] = False; continue
                    body.insert(0, nh); ate = False
                    if host_apple is not None and nh == host_apple:
                        host_scores[pid] += 1
                        occ = _all_snakes_occupied(host_snakes.values())
                        avail = [(x,y) for x in range(COLS) for y in range(PLAY_ROWS) if (x,y) not in occ]
                        host_apple = random.choice(avail) if avail else None; ate = True
                    if host_star_active and host_star is not None and nh == host_star:
                        host_scores[pid] += 3; host_star = None; host_star_active = False; host_next_star += 5; ate = True
                    if host_skull_active and host_skull is not None and nh == host_skull:
                        host_skull = None; host_skull_active = False; host_next_skull += 10
                        others = [p for p in host_snakes if p != pid and host_alive[p]]
                        if others: host_alive[_random.choice(others)] = False
                        ate = True
                    if not ate: body.pop()
                    occ = _all_snakes_occupied(host_snakes.values())
                    if not host_star_active and host_scores[pid] >= host_next_star:
                        avail = [(x,y) for x in range(COLS) for y in range(PLAY_ROWS) if (x,y) not in occ]
                        if avail: host_star = random.choice(avail); host_star_active = True
                    if not host_skull_active and host_scores[pid] >= host_next_skull:
                        avail = [(x,y) for x in range(COLS) for y in range(PLAY_ROWS) if (x,y) not in occ]
                        if avail: host_skull = random.choice(avail); host_skull_active = True

                alive = [p for p, a in host_alive.items() if a]
                if len(alive) == 1: host_winner = alive[0]
                host_broadcast({
                    "type":"STATE",
                    "snakes":{p:[list(x) for x in b] for p,b in host_snakes.items()},
                    "scores":host_scores,
                    "alive":host_alive,
                    "apple":list(host_apple) if host_apple else None,
                    "star":list(host_star) if host_star else None,
                    "skull":list(host_skull) if host_skull else None,
                    "winner":host_winner
                })
                if host_winner is not None:
                    if not is_host: pass
                    else:
                        game_over = True; win = (host_winner == "HOST")
                        lose_msg = "YOU WIN!" if win else "OTHER PLAYER WON"
                    break

        screen.fill(BG_COLOR)
        for x in range(0, PLAY_RIGHT, CELL):
            pygame.draw.line(screen, GRID_COLOR, (x, PLAY_TOP), (x, PLAY_TOP+PLAY_ROWS*CELL), 1)
        for y in range(PLAY_TOP, PLAY_TOP+PLAY_ROWS*CELL, CELL):
            pygame.draw.line(screen, GRID_COLOR, (PLAY_LEFT, y), (PLAY_RIGHT, y), 1)
        draw_playfield_walls()

        if is_host:
            if host_apple is not None: draw_food(tuple(host_apple), "apple", game_time)
            if host_star_active and host_star is not None: draw_food(tuple(host_star), "star", game_time)
            if host_skull_active and host_skull is not None: draw_food(tuple(host_skull), "skull", game_time)
            for i, (pid, body) in enumerate(host_snakes.items()):
                if not host_alive[pid]: continue
                col = CHASE_COLORS[i % len(CHASE_COLORS)]
                draw_snake(body, col, tuple(int(c*0.6) for c in col))
            y = 20
            for i, (pid, sc) in enumerate(host_scores.items()):
                name = "HOST" if pid == "HOST" else network_players.get(pid, {}).get("name", "P?")
                col = CHASE_COLORS[i % len(CHASE_COLORS)]
                screen.blit(font_small.render(f"{name}: {sc}", True, col), (15, y))
                y += int(HEIGHT*0.035)
        else:
            st = last_state
            if st:
                if st.get("apple") is not None: draw_food(tuple(st["apple"]), "apple", game_time)
                if st.get("star") is not None: draw_food(tuple(st["star"]), "star", game_time)
                if st.get("skull") is not None: draw_food(tuple(st["skull"]), "skull", game_time)
                snakes = st.get("snakes", {}); alive = st.get("alive", {}); scores = st.get("scores", {})
                for i, (pid, body) in enumerate(snakes.items()):
                    if not alive.get(pid): continue
                    col = CHASE_COLORS[i % len(CHASE_COLORS)]
                    draw_snake([tuple(p) for p in body], col, tuple(int(c*0.6) for c in col))
                y = 20
                for i, (pid, sc) in enumerate(scores.items()):
                    name = "HOST" if pid == "HOST" else network_players.get(pid, {}).get("name", "P?")
                    if pid == local_player_id: name += " (YOU)"
                    col = CHASE_COLORS[i % len(CHASE_COLORS)]
                    screen.blit(font_small.render(f"{name}: {sc}", True, col), (15, y))
                    y += int(HEIGHT*0.035)

        if not game_over:
            tip = font_small.render("SWIPE ANYWHERE TO MOVE", True, (100,130,160))
            screen.blit(tip, tip.get_rect(center=(WIDTH//2, HEIGHT-40)))

        if game_over:
            msg = "YOU WIN!" if win else "GAME OVER"
            mc = WIN_COLOR if win else GAMEOVER
            big = font_big.render(msg, True, mc)
            screen.blit(big, big.get_rect(center=(WIDTH//2, HEIGHT//2-60)))
            if lose_msg and not win:
                sub = font_med.render(lose_msg, True, TEXT_COLOR)
                screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2+20)))
            hint = font_small.render("TAP TO CONTINUE", True, (150,160,180))
            screen.blit(hint, hint.get_rect(center=(WIDTH//2, HEIGHT//2+110)))

        pygame.display.flip()
        clock.tick(FPS)


def run_local_room():
    global local_player_id, local_player_name
    mode = show_online_menu()
    if mode == "back": return
    name = show_name_input()
    if not name: return

    if mode == "create":
        local_player_id = "HOST"; local_player_name = name
        with network_lock:
            network_players.clear(); network_clients.clear()
            network_players["HOST"] = {"id": "HOST", "name": name, "address": "0.0.0.0"}
        start_local_server()
        show_host_address()

        while True:
            players = [{"id": p, "name": info["name"]} for p, info in list(network_players.items())]
            draw_lobby(players, is_host=True)

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE: stop_local_network(); return
                    if ev.key == pygame.K_SPACE and len(players) >= MIN_PLAYERS:
                        host_broadcast({"type": "START_GAME"})
                        run_multiplayer_game(is_host=True)
                        stop_local_network(); return
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    if len(players) >= MIN_PLAYERS and ev.pos[1] > HEIGHT*0.78:
                        host_broadcast({"type": "START_GAME"})
                        run_multiplayer_game(is_host=True)
                        stop_local_network(); return
                if ev.type == pygame.FINGERDOWN:
                    p = (int(ev.x*WIDTH), int(ev.y*HEIGHT))
                    if len(players) >= MIN_PLAYERS and p[1] > HEIGHT*0.78:
                        host_broadcast({"type": "START_GAME"})
                        run_multiplayer_game(is_host=True)
                        stop_local_network(); return

            while not network_inbox.empty():
                try: pkt = network_inbox.get_nowait()
                except Exception: break
                if pkt is None: continue
                if pkt.get("type") == "DISCONNECTED":
                    stop_local_network(); return
            clock.tick(30)

    elif mode == "join":
        result = show_ip_entry()
        if not result: return
        host_ip, host_port = result
        local_player_name = name

        if not connect_local_client(host_ip, name, port=host_port):
            for _ in range(90):
                menu_background(); draw_menu_title()
                err = font_med.render("CONNECTION FAILED", True, GAMEOVER)
                screen.blit(err, err.get_rect(center=(WIDTH//2, HEIGHT//2)))
                pygame.display.flip(); clock.tick(30)
            stop_local_network(); return

        welcome_id = None
        for _ in range(200):
            try: pkt = network_inbox.get(timeout=0.1)
            except Exception: pkt = None
            if pkt and pkt.get("type") == "WELCOME":
                welcome_id = pkt.get("id")
                break
            pygame.event.pump()

        if welcome_id is None:
            stop_local_network(); return
        local_player_id = welcome_id

        players_list = [{"id": local_player_id, "name": local_player_name}]
        game_started = False

        while not game_started:
            draw_lobby(players_list, is_host=False)

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                    stop_local_network(); return

            while not network_inbox.empty():
                try: pkt = network_inbox.get_nowait()
                except Exception: break
                if pkt is None: continue
                t = pkt.get("type")
                if t == "PLAYER_LIST":
                    players_list = pkt.get("players", [])
                elif t == "START_GAME":
                    game_started = True
                elif t == "HOST_LEFT":
                    stop_local_network(); return
                elif t == "DISCONNECTED":
                    stop_local_network(); return

            clock.tick(30)

        run_multiplayer_game(is_host=False)
        stop_local_network(); return


def main():
    start_music()
    while True:
        choice = show_start_screen()
        if choice == "quit": break
        elif choice == "solo":
            difficulty = show_difficulty_menu()
            if difficulty == -1: continue
            run_single_player(difficulty); start_music()
        elif choice == "local":
            run_local_room(); start_music()
        start_music()
    stop_local_network(); stop_music(); pygame.quit(); sys.exit()


if __name__ == "__main__":
    main()
