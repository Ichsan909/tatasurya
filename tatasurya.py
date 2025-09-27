import pygame
import math
import random
pygame.init()

# Pengaturan layar dan konstanta
LEBAR, TINGGI = 1200, 1000
JENDELA = pygame.display.set_mode((LEBAR, TINGGI))
pygame.display.set_caption("Simulasi Tata Surya - Skala Disesuaikan")

FONT_PLANET = pygame.font.SysFont("arial", 12, bold=True)
FONT_INFO = pygame.font.SysFont("arial", 11)
FONT_TITLE = pygame.font.SysFont("arial", 16, bold=True)

# Warna
LATAR_BELAKANG = (5, 5, 25)
PUTIH = (255, 255, 255)
KUNING_TERANG = (255, 255, 200)
KUNING_MATAHARI = (255, 255, 0)
WARNA_ORBIT = (50, 50, 70)
WARNA_ORBIT_PLUTO = (100, 50, 50)

# Konstanta Fisika
G = 6.67428e-11
AU = 149.6e6 * 1000
TIMESTEP = 3600 * 24 * 3
SKALA_DASAR_VISUAL = 110
PANGKAT_KOMPRESI = 0.4

# Data planet yang disederhanakan
DATA_PLANET = {
    "Merkurius": {"jarak": 0.387, "kecepatan": 47.4, "radius": 5, "warna": (128, 128, 128), "massa": 3.30e23, "tipe": "planet"},
    "Venus": {"jarak": 0.723, "kecepatan": 35.02, "radius": 8, "warna": (255, 165, 0), "massa": 4.87e24, "tipe": "planet"},
    "Bumi": {"jarak": 1.0, "kecepatan": 29.78, "radius": 9, "warna": (100, 149, 237), "massa": 5.97e24, "tipe": "planet"},
    "Mars": {"jarak": 1.524, "kecepatan": 24.08, "radius": 7, "warna": (205, 92, 92), "massa": 6.42e23, "tipe": "planet"},
    "Jupiter": {"jarak": 5.2, "kecepatan": 13.07, "radius": 20, "warna": (255, 140, 0), "massa": 1.90e27, "tipe": "planet"},
    "Saturnus": {"jarak": 9.5, "kecepatan": 9.69, "radius": 18, "warna": (238, 203, 173), "massa": 5.68e26, "tipe": "planet"},
    "Uranus": {"jarak": 19.2, "kecepatan": 6.81, "radius": 15, "warna": (64, 224, 208), "massa": 8.68e25, "tipe": "planet"},
    "Neptunus": {"jarak": 30.1, "kecepatan": 5.43, "radius": 14, "warna": (30, 144, 255), "massa": 1.02e26, "tipe": "planet"},
    "Pluto": {"jarak": 39.5, "kecepatan": 4.7, "radius": 4, "warna": (139, 69, 19), "massa": 1.31e22, "tipe": "planet_kerdil"}
}

class Bintang:
    def __init__(self):
        self.x, self.y = random.randint(0, LEBAR), random.randint(0, TINGGI)
        self.brightness = random.randint(100, 255)
        self.twinkle_speed = random.uniform(0.02, 0.1)
        self.twinkle_offset = random.uniform(0, math.pi * 2)
        self.size = random.randint(1, 2)
    
    def update(self, frame_count):
        twinkle = math.sin(frame_count * self.twinkle_speed + self.twinkle_offset)
        self.current_brightness = int(self.brightness * (0.7 + 0.3 * twinkle))
    
    def gambar(self, win):
        color = (self.current_brightness,) * 3
        pygame.draw.circle(win, color, (self.x, self.y), self.size)

class BendaLangit:
    def __init__(self, x, y, radius, warna, massa, nama, tipe="planet"):
        self.x, self.y, self.radius, self.warna, self.massa, self.nama, self.tipe = x, y, radius, warna, massa, nama, tipe
        self.orbit, self.matahari, self.jarak_ke_matahari = [], False, 0
        self.x_vel, self.y_vel, self.max_orbit_points = 0, 0, 800

    def gambar(self, win):
        if self.matahari:
            x_layar, y_layar = LEBAR // 2, TINGGI // 2
        else:
            jarak_au = math.sqrt(self.x**2 + self.y**2) / AU
            jarak_visual = (jarak_au ** PANGKAT_KOMPRESI) * SKALA_DASAR_VISUAL
            theta = math.atan2(self.y, self.x)
            x_layar = int(LEBAR // 2 + jarak_visual * math.cos(theta))
            y_layar = int(TINGGI // 2 + jarak_visual * math.sin(theta))

        # Gambar orbit
        if len(self.orbit) > 2:
            points = []
            for px, py in self.orbit[-self.max_orbit_points:]:
                jarak_orbit_au = math.sqrt(px**2 + py**2) / AU
                jarak_orbit_visual = (jarak_orbit_au ** PANGKAT_KOMPRESI) * SKALA_DASAR_VISUAL
                theta_orbit = math.atan2(py, px)
                px_layar = int(LEBAR // 2 + jarak_orbit_visual * math.cos(theta_orbit))
                py_layar = int(TINGGI // 2 + jarak_orbit_visual * math.sin(theta_orbit))
                points.append((px_layar, py_layar))
            
            if len(points) > 1:
                orbit_color = WARNA_ORBIT_PLUTO if self.tipe == "planet_kerdil" else WARNA_ORBIT
                pygame.draw.aalines(win, orbit_color, False, points, 1)

        # Efek korona Matahari
        if self.matahari:
            for i in range(8):
                corona_color = (255, 255 - i * 20, 100 - i * 10)
                pygame.draw.circle(win, corona_color, (x_layar, y_layar), self.radius + i * 3, 2)
        
        # Gambar planet
        pygame.draw.circle(win, self.warna, (x_layar, y_layar), self.radius)
        
        # Efek highlight 3D
        if not self.matahari and self.radius > 3:
            highlight = tuple(min(255, c + 50) for c in self.warna)
            pygame.draw.circle(win, highlight, (x_layar - 2, y_layar - 2), max(2, self.radius - 3))

        self.gambar_fitur_khusus(win, x_layar, y_layar)
        self.gambar_nama(win, x_layar, y_layar)

    def gambar_fitur_khusus(self, win, x, y):
        fitur = {
            "Merkurius": lambda: [pygame.draw.circle(win, (100, 100, 100), (int(x - 2), int(y - 1)), 1)],
            "Venus": lambda: [pygame.draw.circle(win, (255, 200, 100), (int(x), int(y)), self.radius + 2 + i, 1) for i in range(3)],
            "Bumi": lambda: [
                pygame.draw.ellipse(win, (34, 139, 34), (int(x - 4), int(y - 2), 6, 4)),
                pygame.draw.ellipse(win, (255, 255, 255), (int(x - 3), int(y - 4), 8, 2)),
                pygame.draw.circle(win, (240, 248, 255), (int(x), int(y - self.radius + 1)), 2)
            ],
            "Mars": lambda: [
                pygame.draw.circle(win, (255, 255, 255), (int(x), int(y - self.radius + 1)), 2),
                pygame.draw.ellipse(win, (150, 60, 60), (int(x - 3), int(y + 1), 6, 2))
            ],
            "Jupiter": lambda: [
                pygame.draw.ellipse(win, (220, 140, 20), (int(x - self.radius + 2), int(y + i * 4 - 8), int(self.radius * 2 - 4), 3)) for i in range(4)
            ] + [pygame.draw.ellipse(win, (180, 50, 50), (int(x + self.radius//3), int(y), 10, 6))],
            "Saturnus": lambda: [pygame.draw.circle(win, (220, 200, 160), (int(x), int(y)), self.radius + 8 + i * 4, 2) for i in range(4)],
            "Uranus": lambda: [pygame.draw.ellipse(win, (120, 200, 180), (int(x - 2), int(y - 8 - i * 2), 4, (8 + i * 2) * 2), 1) for i in range(5)],
            "Neptunus": lambda: [pygame.draw.ellipse(win, (20, 100, 200), (int(x - 5), int(y - 3), 10, 6))],
            "Pluto": lambda: [pygame.draw.circle(win, (160, 90, 40), (int(x - 1), int(y)), 1)]
        }
        if self.nama in fitur:
            try: fitur[self.nama]()
            except: pass

    def gambar_nama(self, win, x, y):
        if not self.matahari:
            text_color = (200, 150, 150) if self.tipe == "planet_kerdil" else PUTIH
            text = FONT_PLANET.render(self.nama, True, text_color)
            text_x, text_y = x + self.radius + 8, y - text.get_height() // 2
            
            bg_rect = pygame.Rect(text_x - 2, text_y - 2, text.get_width() + 4, text.get_height() + 4)
            pygame.draw.rect(win, (0, 0, 0, 150), bg_rect)
            
            if self.tipe == "planet_kerdil":
                label = FONT_INFO.render("(Planet Kerdil)", True, (150, 150, 150))
                win.blit(text, (text_x, text_y - 8))
                win.blit(label, (text_x, text_y + 6))
            else:
                win.blit(text, (text_x, text_y))

    def tarik(self, objek_lain):
        jarak_x, jarak_y = objek_lain.x - self.x, objek_lain.y - self.y
        jarak = math.sqrt(jarak_x**2 + jarak_y**2)
        if objek_lain.matahari: self.jarak_ke_matahari = jarak
        if jarak == 0: return 0, 0
        gaya = G * self.massa * objek_lain.massa / jarak**2
        theta = math.atan2(jarak_y, jarak_x)
        return math.cos(theta) * gaya, math.sin(theta) * gaya

    def update_posisi(self, benda_langit_list):
        if self.matahari: return
        total_gaya_x = total_gaya_y = 0
        for benda in benda_langit_list:
            if self == benda: continue
            fx, fy = self.tarik(benda)
            total_gaya_x += fx
            total_gaya_y += fy
        
        self.x_vel += (total_gaya_x / self.massa) * TIMESTEP
        self.y_vel += (total_gaya_y / self.massa) * TIMESTEP
        self.x += self.x_vel * TIMESTEP
        self.y += self.y_vel * TIMESTEP
        
        self.orbit.append((self.x, self.y))
        if len(self.orbit) > self.max_orbit_points: self.orbit.pop(0)

def buat_benda_langit(nama, posisi_negatif=False):
    data = DATA_PLANET[nama]
    jarak = data["jarak"] * AU * (-1 if posisi_negatif else 1)
    benda = BendaLangit(jarak, 0, data["radius"], data["warna"], data["massa"], nama, data["tipe"])
    benda.y_vel = data["kecepatan"] * 1000 * (1 if posisi_negatif else -1)
    return benda

def tampilkan_info(win):
    panel_rect = pygame.Rect(10, 10, 300, 80)
    s = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
    s.fill((0, 0, 0, 180))
    win.blit(s, (panel_rect.x, panel_rect.y))
    pygame.draw.rect(win, PUTIH, panel_rect, 1)
    
    title = FONT_TITLE.render("SIMULASI TATA SURYA", True, KUNING_TERANG)
    win.blit(title, (20, 20))
    
    info = FONT_INFO.render("Simulasi realistis dengan gravitasi dan orbit", True, PUTIH)
    win.blit(info, (20, 45))
    
    control_text = FONT_INFO.render("SPACE = Pause | ESC = Keluar", True, KUNING_TERANG)
    win.blit(control_text, (LEBAR - control_text.get_width() - 10, TINGGI - 25))

def main():
    run, paused, frame_count = True, False, 0
    clock = pygame.time.Clock()
    bintang_list = [Bintang() for _ in range(200)]
    
    matahari = BendaLangit(0, 0, 25, KUNING_MATAHARI, 1.989e30, "Matahari")
    matahari.matahari = True
    benda_langit_list = [matahari] + [buat_benda_langit(nama, i % 2 != 0) for i, nama in enumerate(DATA_PLANET.keys())]

    while run:
        frame_count += 1
        clock.tick(60)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: run = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE: paused = not paused
                elif event.key == pygame.K_ESCAPE: run = False

        JENDELA.fill(LATAR_BELAKANG)
        
        for bintang in bintang_list:
            bintang.update(frame_count)
            bintang.gambar(JENDELA)

        if not paused:
            for benda in benda_langit_list:
                benda.update_posisi(benda_langit_list)

        for benda in benda_langit_list:
            benda.gambar(JENDELA)
        
        tampilkan_info(JENDELA)
        
        if paused:
            pause_text = FONT_TITLE.render("PAUSED", True, (255, 100, 100))
            pause_rect = pause_text.get_rect(center=(LEBAR//2, 50))
            bg_rect = pygame.Rect(pause_rect.x - 5, pause_rect.y - 3, pause_rect.width + 10, pause_rect.height + 6)
            pygame.draw.rect(JENDELA, (0, 0, 0, 200), bg_rect)
            JENDELA.blit(pause_text, pause_rect)
        
        pygame.display.update()
    pygame.quit()

if __name__ == "__main__":
    main()
