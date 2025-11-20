import pygame
import random
import sys
import json
import math

pygame.init()

# =======================
# WINDOW
# =======================
WIDTH, HEIGHT = 800, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("HD Racing Game")

CLOCK = pygame.time.Clock()
FONT = pygame.font.SysFont("arial", 18)
BIG_FONT = pygame.font.SysFont("arial", 32, bold=True)
TITLE_FONT = pygame.font.SysFont("arial", 48, bold=True)

# =======================
# SAVE DATA
# =======================
DATA_FILE = "save.json"

def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            saved_data = json.load(f)
            default_data = {
                "coin": 5000, 
                "selected_car": 0, 
                "owned": [0], 
                "high_score": 0, 
                "unlocked_maps": ["city"]
            }
            
            for key, value in default_data.items():
                if key not in saved_data:
                    saved_data[key] = value
            
            return saved_data
    except:
        return {
            "coin": 5000, 
            "selected_car": 0, 
            "owned": [0], 
            "high_score": 0, 
            "unlocked_maps": ["city"]
        }

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

data = load_data()

# =======================
# COLORS
# =======================
COLORS = {
    "bg_dark": (10, 10, 20),
    "bg_panel": (30, 30, 50, 180),
    "accent": (0, 200, 255),
    "accent_red": (255, 50, 100),
    "accent_green": (50, 255, 100),
    "accent_yellow": (255, 215, 0),
    "accent_orange": (255, 150, 0),
    "accent_purple": (180, 70, 255),
    "text_primary": (255, 255, 255),
    "text_secondary": (200, 200, 220),
    "progress_bg": (50, 50, 70),
    "progress_fill": (0, 200, 100),
    "locked": (80, 80, 80)
}

# =======================
# MAP THEME
# =======================
def get_maps():
    maps_data = {
        "city": {
            "bg_color": (60, 60, 80),
            "lane": (255, 255, 0),
            "road": (50, 50, 60),
            "name": "Night City",
            "difficulty": 1.0,
            "price": 0,
            "description": "Kota malam yang indah"
        },
        "highway": {
            "bg_color": (80, 100, 120),
            "lane": (255, 255, 255),
            "road": (70, 70, 80),
            "name": "Sunset Highway", 
            "difficulty": 1.3,
            "price": 1000,
            "description": "Jalan tol sunset"
        },
        "mountain": {
            "bg_color": (40, 60, 100),
            "lane": (200, 200, 255),
            "road": (60, 60, 70),
            "name": "Mountain Race",
            "difficulty": 1.6,
            "price": 2500,
            "description": "Pegunungan berliku"
        }
    }
    
    for map_key in maps_data:
        maps_data[map_key]["unlocked"] = map_key in data["unlocked_maps"]
    
    return maps_data

selected_map = "city"

# =======================
# CAR LIST - MOBIL HD DAN KEREN
# =======================
CARS = [
    {   # Sport Sedan
        "color": (220, 20, 60),  # Crimson Red
        "speed": 5, 
        "price": 0, 
        "name": "Red Lightning", 
        "body_style": "sports_sedan",
        "wheel_color": (40, 40, 40),
        "window_color": (120, 180, 255, 180),
        "details_color": (20, 20, 20),
        "fuel_capacity": 100,
        "acceleration": 8
    },
    {   # Super Car
        "color": (0, 150, 255),  # Electric Blue
        "speed": 7, 
        "price": 1500, 
        "name": "Blue Thunder", 
        "body_style": "super_car",
        "wheel_color": (30, 30, 30),
        "window_color": (80, 140, 220, 180),
        "details_color": (255, 255, 255),
        "fuel_capacity": 80,
        "acceleration": 12
    },
    {   # Hyper Car
        "color": (255, 215, 0),  # Gold
        "speed": 9, 
        "price": 3000, 
        "name": "Golden Fury", 
        "body_style": "hyper_car",
        "wheel_color": (60, 60, 60),
        "window_color": (100, 160, 240, 180),
        "details_color": (255, 200, 0),
        "fuel_capacity": 70,
        "acceleration": 15
    },
    {   # Luxury SUV
        "color": (160, 160, 160),  # Silver
        "speed": 6, 
        "price": 2000, 
        "name": "Silver Bullet", 
        "body_style": "luxury_suv",
        "wheel_color": (50, 50, 50),
        "window_color": (140, 200, 255, 180),
        "details_color": (200, 200, 200),
        "fuel_capacity": 120,
        "acceleration": 6
    },
    {   # Racing Car
        "color": (180, 0, 255),  # Purple
        "speed": 8, 
        "price": 4000, 
        "name": "Purple Storm", 
        "body_style": "racing_car",
        "wheel_color": (20, 20, 20),
        "window_color": (60, 120, 200, 180),
        "details_color": (150, 0, 200),
        "fuel_capacity": 60,
        "acceleration": 14
    }
]

# =======================
# UI COMPONENTS
# =======================
def draw_panel(x, y, width, height, alpha=180, border_color=None):
    panel = pygame.Surface((width, height), pygame.SRCALPHA)
    panel.fill((30, 30, 50, alpha))
    border_color = border_color or COLORS["accent"]
    pygame.draw.rect(panel, border_color, (0, 0, width, height), 2, border_radius=12)
    WIN.blit(panel, (x, y))
    return pygame.Rect(x, y, width, height)

def draw_stat_bar(x, y, width, height, value, max_value, color, label=""):
    if label:
        WIN.blit(FONT.render(label, True, COLORS["text_secondary"]), (x, y - 15))
    
    pygame.draw.rect(WIN, COLORS["progress_bg"], (x, y, width, height), border_radius=5)
    fill_width = max(0, (value / max_value) * (width - 4))
    if fill_width > 0:
        pygame.draw.rect(WIN, color, (x + 2, y + 2, fill_width, height - 4), border_radius=3)
    pygame.draw.rect(WIN, COLORS["accent"], (x, y, width, height), 2, border_radius=5)

def draw_icon_text(icon, text, x, y, color=COLORS["text_primary"], font=FONT):
    WIN.blit(font.render(f"{icon} {text}", True, color), (x, y))

def draw_glowing_text(text, x, y, color, glow_color, font=FONT):
    for i in range(3, 0, -1):
        glow_surf = font.render(text, True, glow_color)
        glow_surf.set_alpha(80 // i)
        WIN.blit(glow_surf, (x - i, y - i))
    WIN.blit(font.render(text, True, color), (x, y))

def draw_button(x, y, width, height, text, enabled=True):
    if enabled:
        color = COLORS["accent"]
        text_color = COLORS["text_primary"]
    else:
        color = COLORS["locked"]
        text_color = COLORS["text_secondary"]
    
    rect = draw_panel(x, y, width, height, 200, color)
    text_surf = FONT.render(text, True, text_color)
    text_rect = text_surf.get_rect(center=rect.center)
    WIN.blit(text_surf, text_rect)
    return rect

# =======================
# ENEMY CAR
# =======================
class Enemy:
    def __init__(self, difficulty=1):
        self.x = random.randint(60, WIDTH-100)
        self.y = -100
        self.width = 50
        self.height = 100
        colors = [(100, 100, 100), (150, 150, 150), (80, 80, 80), (120, 120, 120)]
        self.color = random.choice(colors)
        self.speed = random.randint(3,6) * difficulty
        self.wheel_rotation = 0

    def draw(self):
        # Body utama
        body_rect = pygame.Rect(self.x, self.y + 20, self.width, self.height - 30)
        pygame.draw.rect(WIN, self.color, body_rect, border_radius=8)
        
        # Atap
        roof_rect = pygame.Rect(self.x + 8, self.y, self.width - 16, 25)
        pygame.draw.rect(WIN, self.color, roof_rect, border_radius=6)
        
        # Kaca
        window_rect = pygame.Rect(self.x + 12, self.y + 5, self.width - 24, 15)
        pygame.draw.rect(WIN, (100, 150, 200, 180), window_rect, border_radius=4)
        
        # Lampu dan detail
        pygame.draw.ellipse(WIN, (255, 255, 200), (self.x - 5, self.y + 25, 10, 12))  # Lampu depan
        pygame.draw.ellipse(WIN, (255, 50, 50), (self.x - 5, self.y + self.height - 35, 10, 12))  # Lampu belakang
        
        # Roda yang berputar
        self.wheel_rotation += self.speed * 0.5
        wheel_positions = [
            (self.x + 8, self.y + 25),
            (self.x + self.width - 8, self.y + 25),
            (self.x + 8, self.y + self.height - 20),
            (self.x + self.width - 8, self.y + self.height - 20)
        ]
        
        for wx, wy in wheel_positions:
            # Ban
            pygame.draw.circle(WIN, (20, 20, 20), (wx, wy), 8)
            # Velg
            pygame.draw.circle(WIN, (80, 80, 80), (wx, wy), 5)
            # Jari-jari yang berputar
            for i in range(4):
                angle = self.wheel_rotation + i * 90
                rad_angle = math.radians(angle)
                end_x = wx + 4 * math.cos(rad_angle)
                end_y = wy + 4 * math.sin(rad_angle)
                pygame.draw.line(WIN, (50, 50, 50), (wx, wy), (end_x, end_y), 2)

    def move(self):
        self.y += self.speed

# =======================
# ITEM SYSTEM - GRAFIK HD
# =======================
class Item:
    def __init__(self, type):
        self.type = type
        self.x = random.randint(60, WIDTH-80)
        self.y = -50
        self.size = 25  # Sedikit lebih besar
        self.speed = 3
        self.rotation = 0
        self.glow_timer = 0

    def draw_coin_hd(self):
        # Efek glow
        self.glow_timer += 0.1
        glow_size = self.size + math.sin(self.glow_timer) * 3
        
        # Outer glow
        for i in range(3, 0, -1):
            glow_alpha = 60 - i * 20
            glow_surf = pygame.Surface((glow_size * 2 + i * 4, glow_size * 2 + i * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (255, 215, 0, glow_alpha), 
                             (glow_size + i * 2, glow_size + i * 2), glow_size + i * 2)
            WIN.blit(glow_surf, (self.x - glow_size - i * 2, self.y - glow_size - i * 2))
        
        # Coin body (gradient emas)
        pygame.draw.circle(WIN, (255, 215, 0), (self.x, self.y), self.size)
        pygame.draw.circle(WIN, (255, 200, 50), (self.x, self.y), self.size - 3)
        
        # Highlight
        highlight_pos = (self.x - self.size * 0.3, self.y - self.size * 0.3)
        pygame.draw.circle(WIN, (255, 255, 200, 150), highlight_pos, self.size * 0.4)
        
        # Coin detail (garis dan simbol $)
        self.rotation += 5
        for i in range(8):
            angle = math.radians(self.rotation + i * 45)
            start_x = self.x + (self.size - 8) * math.cos(angle)
            start_y = self.y + (self.size - 8) * math.sin(angle)
            end_x = self.x + (self.size - 3) * math.cos(angle)
            end_y = self.y + (self.size - 3) * math.sin(angle)
            pygame.draw.line(WIN, (200, 150, 0), (start_x, start_y), (end_x, end_y), 2)
        
        # Simbol $
        dollar_font = pygame.font.SysFont("arial", 20, bold=True)
        dollar_text = dollar_font.render("$", True, (100, 70, 0))
        dollar_rect = dollar_text.get_rect(center=(self.x, self.y))
        WIN.blit(dollar_text, dollar_rect)

    def draw_energy_hd(self):
        # Glow effect
        self.glow_timer += 0.1
        glow_size = self.size + math.sin(self.glow_timer) * 3
        
        for i in range(3, 0, -1):
            glow_alpha = 60 - i * 20
            glow_surf = pygame.Surface((glow_size * 2 + i * 4, glow_size * 2 + i * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (0, 255, 255, glow_alpha), 
                             (glow_size + i * 2, glow_size + i * 2), glow_size + i * 2)
            WIN.blit(glow_surf, (self.x - glow_size - i * 2, self.y - glow_size - i * 2))
        
        # Energy orb
        pygame.draw.circle(WIN, (0, 200, 255), (self.x, self.y), self.size)
        pygame.draw.circle(WIN, (100, 255, 255), (self.x, self.y), self.size - 4)
        
        # Lightning effect inside
        lightning_color = (200, 255, 255)
        center_x, center_y = self.x, self.y
        
        # Draw lightning pattern
        points = [
            (center_x - 5, center_y - 8),
            (center_x + 2, center_y - 3),
            (center_x - 3, center_y + 2),
            (center_x + 4, center_y + 7),
            (center_x - 2, center_y + 10),
            (center_x + 3, center_y + 5)
        ]
        pygame.draw.lines(WIN, lightning_color, False, points, 3)
        
        # Sparkles
        for i in range(4):
            angle = math.radians(self.rotation + i * 90)
            spark_x = center_x + (self.size - 8) * math.cos(angle)
            spark_y = center_y + (self.size - 8) * math.sin(angle)
            pygame.draw.circle(WIN, (255, 255, 255), (spark_x, spark_y), 2)

    def draw_fuel_hd(self):
        # Glow effect
        self.glow_timer += 0.1
        glow_size = self.size + math.sin(self.glow_timer) * 3
        
        for i in range(3, 0, -1):
            glow_alpha = 60 - i * 20
            glow_surf = pygame.Surface((glow_size * 2 + i * 4, glow_size * 2 + i * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (50, 200, 50, glow_alpha), 
                             (glow_size + i * 2, glow_size + i * 2), glow_size + i * 2)
            WIN.blit(glow_surf, (self.x - glow_size - i * 2, self.y - glow_size - i * 2))
        
        # Fuel can body
        pygame.draw.circle(WIN, (50, 180, 50), (self.x, self.y), self.size)
        pygame.draw.circle(WIN, (80, 220, 80), (self.x, self.y), self.size - 4)
        
        # Fuel level indicator
        fuel_level = (math.sin(self.glow_timer * 2) + 1) * 0.3 + 0.4  # Animasi level
        fuel_height = self.size * 1.6 * fuel_level
        fuel_y = self.y + self.size * 0.8 - fuel_height / 2
        
        pygame.draw.rect(WIN, (30, 120, 30), 
                        (self.x - 4, fuel_y, 8, fuel_height),
                        border_radius=2)
        
        # Can details
        pygame.draw.rect(WIN, (150, 150, 150), (self.x - 6, self.y - self.size - 3, 12, 4))
        pygame.draw.rect(WIN, (100, 100, 100), (self.x - 2, self.y - self.size - 6, 4, 3))

    def draw_nitro_hd(self):
        # Glow effect
        self.glow_timer += 0.1
        glow_size = self.size + math.sin(self.glow_timer) * 3
        
        for i in range(3, 0, -1):
            glow_alpha = 60 - i * 20
            glow_surf = pygame.Surface((glow_size * 2 + i * 4, glow_size * 2 + i * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (0, 150, 255, glow_alpha), 
                             (glow_size + i * 2, glow_size + i * 2), glow_size + i * 2)
            WIN.blit(glow_surf, (self.x - glow_size - i * 2, self.y - glow_size - i * 2))
        
        # Nitro container
        pygame.draw.circle(WIN, (0, 100, 200), (self.x, self.y), self.size)
        pygame.draw.circle(WIN, (50, 180, 255), (self.x, self.y), self.size - 4)
        
        # Flames animation
        flame_size = self.size * 0.6
        for i in range(3):
            flame_offset = math.sin(self.glow_timer * 3 + i) * 2
            flame_y = self.y + self.size - 5 + flame_offset
            
            # Flame gradient
            flame_points = [
                (self.x - flame_size, flame_y),
                (self.x, flame_y - flame_size * 1.5),
                (self.x + flame_size, flame_y)
            ]
            pygame.draw.polygon(WIN, (255, 200, 0), flame_points)
            pygame.draw.polygon(WIN, (255, 100, 0), [
                (self.x - flame_size * 0.7, flame_y),
                (self.x, flame_y - flame_size),
                (self.x + flame_size * 0.7, flame_y)
            ])
        
        # N symbol
        nitro_font = pygame.font.SysFont("arial", 18, bold=True)
        nitro_text = nitro_font.render("N", True, (255, 255, 255))
        nitro_rect = nitro_text.get_rect(center=(self.x, self.y))
        WIN.blit(nitro_text, nitro_rect)

    def draw(self):
        if self.type == "coin":
            self.draw_coin_hd()
        elif self.type == "energy":
            self.draw_energy_hd()
        elif self.type == "fuel":
            self.draw_fuel_hd()
        elif self.type == "nitro":
            self.draw_nitro_hd()

    def move(self):
        self.y += self.speed
        self.rotation += 3

# =======================
# PLAYER CAR CLASS - MOBIL HD YANG BAGUS
# =======================
class Player:
    def __init__(self):
        car_id = data["selected_car"]
        car_data = CARS[car_id]
        
        self.color = car_data["color"]
        self.speed = car_data["speed"]
        self.name = car_data["name"]
        self.body_style = car_data["body_style"]
        self.wheel_color = car_data["wheel_color"]
        self.window_color = car_data["window_color"]
        self.details_color = car_data["details_color"]
        self.acceleration = car_data["acceleration"]
        
        self.max_fuel = car_data["fuel_capacity"]
        self.fuel = self.max_fuel
        self.nitro = 100
        self.nitro_active = False

        self.x = WIDTH//2 - 30
        self.y = HEIGHT - 140
        self.width = 60
        self.height = 120

        self.energy = 100
        self.wheel_rotation = 0
        self.move_counter = 0

    def draw_sports_car(self):
        # Body utama (lebih sporty)
        body_points = [
            (self.x + 5, self.y + 20),
            (self.x + self.width - 5, self.y + 20),
            (self.x + self.width, self.y + 35),
            (self.x + self.width, self.y + self.height - 25),
            (self.x + self.width - 10, self.y + self.height - 5),
            (self.x + 10, self.y + self.height - 5),
            (self.x, self.y + self.height - 25),
            (self.x, self.y + 35)
        ]
        pygame.draw.polygon(WIN, self.color, body_points)
        
        # Atap
        roof_points = [
            (self.x + 8, self.y + 20),
            (self.x + self.width - 8, self.y + 20),
            (self.x + self.width - 5, self.y + 32),
            (self.x + 5, self.y + 32)
        ]
        pygame.draw.polygon(WIN, self.color, roof_points)
        
        # Kaca depan
        windshield_points = [
            (self.x + 10, self.y + 22),
            (self.x + self.width - 10, self.y + 22),
            (self.x + self.width - 7, self.y + 30),
            (self.x + 7, self.y + 30)
        ]
        pygame.draw.polygon(WIN, self.window_color, windshield_points)
        
        # Kaca samping
        side_window = pygame.Rect(self.x + 5, self.y + 22, self.width - 10, 8)
        pygame.draw.rect(WIN, self.window_color, side_window)
        
        # Grill depan
        pygame.draw.rect(WIN, self.details_color, (self.x + 15, self.y + 5, self.width - 30, 8))
        
        # Lampu depan
        pygame.draw.ellipse(WIN, (255, 255, 200), (self.x - 3, self.y + 15, 8, 10))
        pygame.draw.ellipse(WIN, (255, 255, 200), (self.x + self.width - 5, self.y + 15, 8, 10))
        
        # Lampu belakang
        pygame.draw.ellipse(WIN, (255, 50, 50), (self.x - 3, self.y + self.height - 20, 8, 10))
        pygame.draw.ellipse(WIN, (255, 50, 50), (self.x + self.width - 5, self.y + self.height - 20, 8, 10))

    def draw_super_car(self):
        # Body rendah dan lebar
        body_points = [
            (self.x + 3, self.y + 25),
            (self.x + self.width - 3, self.y + 25),
            (self.x + self.width, self.y + 40),
            (self.x + self.width - 5, self.y + self.height - 20),
            (self.x + self.width - 20, self.y + self.height),
            (self.x + 20, self.y + self.height),
            (self.x + 5, self.y + self.height - 20),
            (self.x, self.y + 40)
        ]
        pygame.draw.polygon(WIN, self.color, body_points)
        
        # Kokpit
        cockpit_points = [
            (self.x + 12, self.y + 28),
            (self.x + self.width - 12, self.y + 28),
            (self.x + self.width - 8, self.y + 38),
            (self.x + 8, self.y + 38)
        ]
        pygame.draw.polygon(WIN, self.window_color, cockpit_points)
        
        # Spoiler
        pygame.draw.rect(WIN, self.details_color, (self.x + 15, self.y - 5, self.width - 30, 4))
        
        # Knalpot
        pygame.draw.rect(WIN, (40, 40, 40), (self.x + 20, self.y + self.height, 6, 8))
        pygame.draw.rect(WIN, (40, 40, 40), (self.x + self.width - 26, self.y + self.height, 6, 8))

    def draw_hyper_car(self):
        # Body sangat aerodinamis
        body_points = [
            (self.x, self.y + 30),
            (self.x + 12, self.y + 15),
            (self.x + self.width - 12, self.y + 15),
            (self.x + self.width, self.y + 30),
            (self.x + self.width, self.y + self.height - 15),
            (self.x + self.width - 15, self.y + self.height),
            (self.x + 15, self.y + self.height),
            (self.x, self.y + self.height - 15)
        ]
        pygame.draw.polygon(WIN, self.color, body_points)
        
        # Kaca panjang
        glass_points = [
            (self.x + 15, self.y + 18),
            (self.x + self.width - 15, self.y + 18),
            (self.x + self.width - 12, self.y + 25),
            (self.x + 12, self.y + 25)
        ]
        pygame.draw.polygon(WIN, self.window_color, glass_points)
        
        # Diffuser belakang
        pygame.draw.rect(WIN, self.details_color, (self.x + 10, self.y + self.height - 3, self.width - 20, 6))
        
        # Ventilasi samping
        for i in range(2):
            vent_x = self.x + 20 + i * 15
            pygame.draw.rect(WIN, self.details_color, (vent_x, self.y + 50, 10, 5))

    def draw_luxury_suv(self):
        # Body tinggi dan kokoh
        pygame.draw.rect(WIN, self.color, (self.x, self.y + 15, self.width, self.height - 25), border_radius=10)
        
        # Atap
        pygame.draw.rect(WIN, self.color, (self.x + 5, self.y, self.width - 10, 20), border_radius=8)
        
        # Kaca
        pygame.draw.rect(WIN, self.window_color, (self.x + 8, self.y + 3, self.width - 16, 14), border_radius=6)
        
        # Grill besar
        pygame.draw.rect(WIN, self.details_color, (self.x + 10, self.y - 5, self.width - 20, 8))
        
        # Lampu
        pygame.draw.ellipse(WIN, (255, 255, 200), (self.x - 5, self.y + 20, 10, 12))
        pygame.draw.ellipse(WIN, (255, 50, 50), (self.x - 5, self.y + self.height - 30, 10, 12))

    def draw_racing_car(self):
        # Body F1 style
        body_points = [
            (self.x + 5, self.y + 25),
            (self.x + self.width - 5, self.y + 25),
            (self.x + self.width - 2, self.y + 35),
            (self.x + self.width, self.y + 50),
            (self.x + self.width - 8, self.y + self.height - 10),
            (self.x + self.width - 25, self.y + self.height),
            (self.x + 25, self.y + self.height),
            (self.x + 8, self.y + self.height - 10),
            (self.x, self.y + 50),
            (self.x + 2, self.y + 35)
        ]
        pygame.draw.polygon(WIN, self.color, body_points)
        
        # Sayap depan
        pygame.draw.rect(WIN, self.details_color, (self.x + 8, self.y - 10, self.width - 16, 3))
        
        # Sayap belakang
        wing_points = [
            (self.x + 5, self.y + self.height - 5),
            (self.x + self.width - 5, self.y + self.height - 5),
            (self.x + self.width - 10, self.y + self.height - 15),
            (self.x + 10, self.y + self.height - 15)
        ]
        pygame.draw.polygon(WIN, self.details_color, wing_points)

    def draw_wheels(self):
        # Roda berputar berdasarkan pergerakan
        self.wheel_rotation += self.speed * 0.8
        
        wheel_positions = [
            (self.x + 10, self.y + 35),      # Depan kiri
            (self.x + self.width - 10, self.y + 35),  # Depan kanan
            (self.x + 10, self.y + self.height - 15),  # Belakang kiri
            (self.x + self.width - 10, self.y + self.height - 15)  # Belakang kanan
        ]
        
        for wx, wy in wheel_positions:
            # Ban
            pygame.draw.circle(WIN, (25, 25, 25), (wx, wy), 10)
            
            # Velg
            pygame.draw.circle(WIN, self.wheel_color, (wx, wy), 7)
            
            # Jari-jari yang berputar
            for i in range(6):
                angle = self.wheel_rotation + i * 60
                rad_angle = math.radians(angle)
                start_x = wx + 2 * math.cos(rad_angle)
                start_y = wy + 2 * math.sin(rad_angle)
                end_x = wx + 6 * math.cos(rad_angle)
                end_y = wy + 6 * math.sin(rad_angle)
                pygame.draw.line(WIN, (60, 60, 60), (start_x, start_y), (end_x, end_y), 2)
            
            # Ring velg
            pygame.draw.circle(WIN, (200, 200, 200), (wx, wy), 7, 1)
            
            # Pusat roda
            pygame.draw.circle(WIN, (100, 100, 100), (wx, wy), 2)

    def draw_nitro_effect(self):
        if self.nitro_active and self.nitro > 0:
            # Efek api nitro
            for i in range(5):
                flame_x = self.x + self.width//2 + random.randint(-10, 10)
                flame_y = self.y + self.height + random.randint(0, 8)
                flame_size = random.randint(10, 20)
                
                # Gradien warna api: kuning -> orange -> merah
                flame_color = (
                    random.randint(200, 255),
                    random.randint(50, 150),
                    random.randint(0, 50)
                )
                pygame.draw.circle(WIN, flame_color, (flame_x, flame_y), flame_size)
            
            # Glow biru di sekitar mobil
            glow_surface = pygame.Surface((self.width + 30, self.height + 30), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (0, 150, 255, 50), (0, 0, self.width + 30, self.height + 30), border_radius=20)
            WIN.blit(glow_surface, (self.x - 15, self.y - 15))

    def draw(self):
        # Gambar efek nitro dulu (di belakang mobil)
        self.draw_nitro_effect()
        
        # Gambar body mobil berdasarkan style
        if self.body_style == "sports_sedan":
            self.draw_sports_car()
        elif self.body_style == "super_car":
            self.draw_super_car()
        elif self.body_style == "hyper_car":
            self.draw_hyper_car()
        elif self.body_style == "luxury_suv":
            self.draw_luxury_suv()
        elif self.body_style == "racing_car":
            self.draw_racing_car()
        
        # Gambar roda di atas body mobil
        self.draw_wheels()

    def move(self, keys):
        current_speed = self.speed
        if self.nitro_active and self.nitro > 0:
            current_speed += 4
            self.nitro -= 2
        
        if keys[pygame.K_LEFT] and self.x > 50:
            self.x -= current_speed
            self.move_counter += 1
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width - 50:
            self.x += current_speed
            self.move_counter += 1
            
        if keys[pygame.K_SPACE] and self.nitro > 0 and not self.nitro_active:
            self.nitro_active = True
            
        if not keys[pygame.K_SPACE] or self.nitro <= 0:
            self.nitro_active = False
            
        self.fuel -= 0.015
        if self.fuel <= 0:
            self.fuel = 0
            
        if not self.nitro_active and self.nitro < 100:
            self.nitro += 0.5

# =======================
# GAMEPLAY LOOP
# =======================
def game_loop():
    global data

    player = Player()
    enemies = []
    items = []
    score = 0
    current_map_data = get_maps()[selected_map]
    difficulty = current_map_data["difficulty"]

    run = True
    while run:
        CLOCK.tick(60)
        WIN.fill(current_map_data["bg_color"])

        # Gambar jalan
        pygame.draw.rect(WIN, current_map_data["road"], (40, 0, WIDTH-80, HEIGHT))
        
        # Gambar garis jalan yang bergerak
        for i in range(15):
            lane_y = i*60 + (score % 60)
            if lane_y < HEIGHT:
                pygame.draw.rect(WIN, current_map_data["lane"],
                    (WIDTH//2 - 4, lane_y, 8, 35))
                
        # Pembatas jalan
        pygame.draw.rect(WIN, (180,180,180), (40, 0, 4, HEIGHT))
        pygame.draw.rect(WIN, (180,180,180), (WIDTH-44, 0, 4, HEIGHT))

        # Spawn musuh dan item
        if random.randint(1, max(10, 30 - score//100)) == 1:
            enemies.append(Enemy(difficulty))
        if random.randint(1, 90) == 1:
            items.append(Item("coin"))
        if random.randint(1, 150) == 1:
            items.append(Item("energy"))
        if random.randint(1, 200) == 1:
            items.append(Item("fuel"))
        if random.randint(1, 250) == 1:
            items.append(Item("nitro"))

        keys = pygame.key.get_pressed()
        player.move(keys)
        player.draw()

        # Update dan gambar musuh
        for enemy in enemies[:]:
            enemy.move()
            enemy.draw()
            if enemy.y > HEIGHT:
                enemies.remove(enemy)
                score += 5
            if pygame.Rect(player.x, player.y, player.width, player.height).colliderect(
                pygame.Rect(enemy.x, enemy.y, enemy.width, enemy.height)):
                run = False

        # Update dan gambar item
        for item in items[:]:
            item.move()
            item.draw()
            if item.y > HEIGHT:
                items.remove(item)
            if pygame.Rect(player.x, player.y, player.width, player.height).colliderect(
                pygame.Rect(item.x-item.size, item.y-item.size, item.size*2, item.size*2)):
                if item.type == "coin":
                    data["coin"] += 3
                elif item.type == "energy":
                    player.energy = min(100, player.energy + 25)
                elif item.type == "fuel":
                    player.fuel = min(player.max_fuel, player.fuel + 30)
                elif item.type == "nitro":
                    player.nitro = min(100, player.nitro + 40)
                items.remove(item)

        score += 1
        player.energy -= 0.025 * difficulty
        
        if player.energy <= 0 or player.fuel <= 0:
            run = False

        # UI Display
        draw_panel(20, 20, 280, 180)
        draw_glowing_text(f"SCORE: {score}", 40, 35, COLORS["text_primary"], COLORS["accent"], BIG_FONT)
        draw_icon_text("💰", f"Coins: {data['coin']}", 40, 80, COLORS["accent_yellow"])
        draw_icon_text("🚗", f"{player.name}", 40, 105, COLORS["accent"])
        draw_icon_text("⚡", f"Accel: {player.acceleration}", 40, 130, COLORS["accent_orange"])
        
        draw_stat_bar(40, 155, 200, 12, player.fuel, player.max_fuel, COLORS["accent_green"], "FUEL")
        draw_stat_bar(40, 175, 200, 12, player.energy, 100, COLORS["accent_orange"], "ENERGY")
        
        nitro_color = COLORS["accent"] if player.nitro_active else (0, 150, 255)
        draw_stat_bar(40, 195, 200, 12, player.nitro, 100, nitro_color, "NITRO")
        
        if player.nitro_active:
            draw_icon_text("💨", "NITRO ACTIVE!", 40, 215, COLORS["accent"], FONT)

        draw_panel(WIDTH - 220, 20, 200, 80)
        draw_glowing_text("HIGH SCORE", WIDTH - 200, 35, COLORS["text_primary"], COLORS["accent_yellow"])
        draw_glowing_text(f"{data['high_score']}", WIDTH - 200, 60, COLORS["accent_yellow"], COLORS["accent"])

        draw_panel(WIDTH//2 - 120, HEIGHT - 50, 240, 30)
        draw_icon_text("← → Move", "SPACE = Nitro", WIDTH//2 - 110, HEIGHT - 45, COLORS["text_secondary"])

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_data(data)
                pygame.quit()
                sys.exit()

        pygame.display.update()

    if score > data["high_score"]:
        data["high_score"] = score
        data["coin"] += 200
    
    data["coin"] += score // 15
    save_data(data)
    game_over(score)

# =======================
# GAME OVER SCREEN
# =======================
def game_over(score):
    while True:
        WIN.fill(COLORS["bg_dark"])
        
        draw_panel(WIDTH//2 - 200, 100, 400, 350, 220)
        draw_glowing_text("GAME OVER", WIDTH//2 - 120, 130, COLORS["accent_red"], (255, 100, 100), TITLE_FONT)
        draw_glowing_text(f"FINAL SCORE", WIDTH//2 - 80, 200, COLORS["text_primary"], COLORS["accent"])
        draw_glowing_text(f"{score}", WIDTH//2 - 40, 230, COLORS["accent_yellow"], COLORS["accent"], BIG_FONT)
        draw_glowing_text(f"HIGH SCORE: {data['high_score']}", WIDTH//2 - 100, 280, COLORS["text_secondary"], COLORS["accent"])
        
        coins_earned = score // 15
        draw_glowing_text(f"COINS EARNED: +{coins_earned}", WIDTH//2 - 100, 310, COLORS["accent_yellow"], COLORS["accent"])
        
        restart_btn = draw_button(WIDTH//2 - 140, 350, 280, 40, "🔄 PLAY AGAIN")
        menu_btn = draw_button(WIDTH//2 - 140, 400, 280, 40, "🏠 MAIN MENU")

        pygame.display.update()
        
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if restart_btn.collidepoint(mouse_pos):
                    game_loop()
                if menu_btn.collidepoint(mouse_pos):
                    menu()

# =======================
# MAP SELECTION MENU
# =======================
def map_menu():
    global selected_map, data
    
    while True:
        WIN.fill(COLORS["bg_dark"])
        
        draw_glowing_text("SELECT TRACK", WIDTH//2 - 150, 40, COLORS["text_primary"], COLORS["accent"], TITLE_FONT)
        draw_panel(WIDTH//2 - 100, 90, 200, 40)
        draw_icon_text("💰", f"Coins: {data['coin']}", WIDTH//2 - 90, 100, COLORS["accent_yellow"], BIG_FONT)
        
        maps_data = get_maps()
        map_keys = list(maps_data.keys())
        
        for i, map_key in enumerate(map_keys):
            map_data = maps_data[map_key]
            y_pos = 150 + i * 100
            
            if map_data["unlocked"]:
                color = COLORS["accent"] if map_key == selected_map else COLORS["accent_green"]
            else:
                color = COLORS["locked"]
            
            draw_panel(150, y_pos, 500, 80, 200, color)
            draw_icon_text("", map_data["name"], 170, y_pos + 15, COLORS["text_primary"], FONT)
            draw_icon_text("", map_data["description"], 170, y_pos + 35, COLORS["text_secondary"], FONT)
            draw_icon_text("⚡", f"Difficulty: {map_data['difficulty']}x", 170, y_pos + 55, COLORS["accent_yellow"], FONT)
            
            if map_data["unlocked"]:
                if map_key == selected_map:
                    draw_icon_text("✅", "SELECTED", 450, y_pos + 30, COLORS["accent_green"], FONT)
            else:
                draw_icon_text("🔒", f"UNLOCK: {map_data['price']} coins", 450, y_pos + 30, COLORS["accent_red"], FONT)
        
        back_btn = draw_button(WIDTH//2 - 100, 500, 200, 40, "🔙 BACK TO MENU")
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                for i, map_key in enumerate(map_keys):
                    map_data = maps_data[map_key]
                    y_pos = 150 + i * 100
                    map_rect = pygame.Rect(150, y_pos, 500, 80)
                    
                    if map_rect.collidepoint(mouse_pos):
                        if map_data["unlocked"]:
                            selected_map = map_key
                        else:
                            if data["coin"] >= map_data["price"]:
                                data["coin"] -= map_data["price"]
                                data["unlocked_maps"].append(map_key)
                                save_data(data)
                                maps_data = get_maps()
                
                if back_btn.collidepoint(mouse_pos):
                    menu()

# =======================
# CAR SELECTION MENU
# =======================
def car_menu():
    global data
    
    while True:
        WIN.fill(COLORS["bg_dark"])
        
        draw_glowing_text("GARAGE", WIDTH//2 - 80, 40, COLORS["text_primary"], COLORS["accent"], TITLE_FONT)
        draw_panel(WIDTH//2 - 100, 90, 200, 40)
        draw_icon_text("💰", f"Coins: {data['coin']}", WIDTH//2 - 90, 100, COLORS["accent_yellow"], BIG_FONT)
        
        # Draw car preview
        preview_x, preview_y = WIDTH//2 - 60, 150
        preview_rect = pygame.Rect(preview_x - 10, preview_y - 10, 140, 140)
        pygame.draw.rect(WIN, COLORS["bg_panel"], preview_rect, border_radius=15)
        
        # Create temporary player for preview
        temp_player = Player()
        temp_player.x = preview_x
        temp_player.y = preview_y
        temp_player.draw()
        
        # Car info
        current_car = CARS[data["selected_car"]]
        draw_panel(WIDTH//2 - 150, 320, 300, 150)
        draw_glowing_text(current_car["name"], WIDTH//2 - 140, 335, current_car["color"], COLORS["accent"], BIG_FONT)
        
        draw_stat_bar(WIDTH//2 - 140, 370, 260, 12, current_car["speed"], 10, COLORS["accent_green"], "SPEED")
        draw_stat_bar(WIDTH//2 - 140, 390, 260, 12, current_car["acceleration"], 20, COLORS["accent_orange"], "ACCELERATION")
        draw_stat_bar(WIDTH//2 - 140, 410, 260, 12, current_car["fuel_capacity"], 150, COLORS["accent"], "FUEL CAPACITY")
        
        # Car selection buttons
        draw_panel(50, 150, 80, 300)
        prev_btn = draw_button(60, 200, 60, 40, "◀", data["selected_car"] > 0)
        next_btn = draw_button(60, 260, 60, 40, "▶", data["selected_car"] < len(CARS) - 1)
        
        # Buy/Select button
        car_owned = data["selected_car"] in data["owned"]
        if car_owned:
            action_btn = draw_button(WIDTH//2 - 100, 480, 200, 40, "✅ SELECTED")
        else:
            can_afford = data["coin"] >= CARS[data["selected_car"]]["price"]
            btn_text = f"BUY - {CARS[data['selected_car']]['price']} coins"
            action_btn = draw_button(WIDTH//2 - 100, 480, 200, 40, btn_text, can_afford)
        
        back_btn = draw_button(WIDTH//2 - 100, 530, 200, 40, "🔙 BACK TO MENU")
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                if prev_btn.collidepoint(mouse_pos) and data["selected_car"] > 0:
                    data["selected_car"] -= 1
                if next_btn.collidepoint(mouse_pos) and data["selected_car"] < len(CARS) - 1:
                    data["selected_car"] += 1
                
                if action_btn.collidepoint(mouse_pos):
                    if not car_owned and data["coin"] >= CARS[data["selected_car"]]["price"]:
                        data["coin"] -= CARS[data["selected_car"]]["price"]
                        data["owned"].append(data["selected_car"])
                        save_data(data)
                
                if back_btn.collidepoint(mouse_pos):
                    menu()

# =======================
# MAIN MENU
# =======================
def menu():
    while True:
        WIN.fill(COLORS["bg_dark"])
        
        # Background effect
        for i in range(20):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            size = random.randint(1, 3)
            pygame.draw.circle(WIN, (50, 50, 80), (x, y), size)
        
        # Title
        draw_glowing_text("HD RACING", WIDTH//2 - 180, 80, COLORS["text_primary"], COLORS["accent"], TITLE_FONT)
        draw_glowing_text("ULTIMATE DRIVE", WIDTH//2 - 140, 140, COLORS["accent"], (0, 100, 200), BIG_FONT)
        
        # Stats panel
        draw_panel(WIDTH//2 - 150, 180, 300, 100)
        draw_icon_text("💰", f"Coins: {data['coin']}", WIDTH//2 - 130, 195, COLORS["accent_yellow"], FONT)
        draw_icon_text("🏆", f"High Score: {data['high_score']}", WIDTH//2 - 130, 220, COLORS["accent"], FONT)
        draw_icon_text("🚗", f"Cars Owned: {len(data['owned'])}/{len(CARS)}", WIDTH//2 - 130, 245, COLORS["accent_green"], FONT)
        
        # Menu buttons
        play_btn = draw_button(WIDTH//2 - 100, 300, 200, 50, "🎮 START RACE")
        car_btn = draw_button(WIDTH//2 - 100, 370, 200, 50, "🚗 GARAGE")
        map_btn = draw_button(WIDTH//2 - 100, 440, 200, 50, "🗺️ SELECT TRACK")
        quit_btn = draw_button(WIDTH//2 - 100, 510, 200, 50, "❌ QUIT")
        
        # Footer
        draw_icon_text("", "Use ← → to move, SPACE for nitro", WIDTH//2 - 140, HEIGHT - 30, COLORS["text_secondary"], FONT)
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if play_btn.collidepoint(mouse_pos):
                    game_loop()
                if car_btn.collidepoint(mouse_pos):
                    car_menu()
                if map_btn.collidepoint(mouse_pos):
                    map_menu()
                if quit_btn.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

# =======================
# INITIALIZATION
# =======================
if __name__ == "__main__":
    menu()