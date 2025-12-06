import pygame
import math
import random
from settings import *

class BattleSystem:
    def __init__(self, game):
        self.game = game
        self.rect = pygame.Rect(UI_PANEL_X + 20, 250, UI_PANEL_WIDTH - 40, 500)
        self.active = False
        
        self.max_health = 100.0 
        self.health = 100.0
        
        # Fizik Değişkenleri
        self.ball_pos = [self.rect.centerx, self.rect.centery]
        self.ball_vel = [0, 0]
        self.ball_radius = 8
        self.gravity = 0.45 
        self.base_bounce_force = -12.5 # Normal zıplama gücü
        self.current_bounce_force = self.base_bounce_force
        
        # [YENİ] Slam / Zıplama Mekaniği
        self.slam_combo = 0 # Kaç kere üst üste güçlü zıpladı?
        self.is_slamming = False
        
        # LEVEL 1: YOYO
        self.yoyo_pos = [self.rect.centerx, 0]
        self.yoyo_hits = 0
        self.MAX_HITS = 2
        self.yoyo_width = 60
        self.yoyo_height = 60
        self.yoyo_angle = 0
        self.yoyo_timer = 0
        
        # LEVEL 2: KUANTUM KUTULARI
        self.box_size = 50
        self.boxes = [] 
        self.box_timer = 0
        self.box_swap_time = 2000 
        self.trigger_hits = 0 

    def start_battle(self):
        self.active = True
        self.health = self.max_health
        self.slam_combo = 0 # Komboyu sıfırla
        self.ball_pos = [self.rect.centerx, self.rect.bottom - 50]
        self.ball_vel = [0, -10]
        
        if self.game.current_level == 1:
            self.yoyo_hits = 0
            self.yoyo_pos = [self.rect.centerx, self.rect.top + 100]
            
        elif self.game.current_level == 2:
            self.trigger_hits = 0
            self.setup_quantum_boxes()

    def setup_quantum_boxes(self):
        self.boxes = []
        # Kutuları daha yükseğe koyalım ki zıplama mekaniği işe yarasın
        x1 = self.rect.left + 50
        x2 = self.rect.right - 50 - self.box_size
        y = self.rect.top + 60 # Biraz daha yukarı aldım
        
        is_first_real = random.choice([True, False])
        
        self.boxes.append({'rect': pygame.Rect(x1, y, self.box_size, self.box_size), 'is_real': is_first_real})
        self.boxes.append({'rect': pygame.Rect(x2, y, self.box_size, self.box_size), 'is_real': not is_first_real})

    def stop_battle(self): self.active = False

    def drain_will(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.stop_battle()
            self.game.trigger_cutscene()

    def update(self):
        if not self.active: return

        # --- FİZİK KONTROLLERİ ---
        keys = pygame.key.get_pressed()
        
        # Yerçekimi
        self.ball_vel[1] += self.gravity
        
        # [YENİ] AŞAĞI TUŞU (SLAM MEKANİĞİ)
        if keys[pygame.K_DOWN]:
            # Aşağı basılıyorsa yerçekimini artır (Hızlı düşüş)
            self.ball_vel[1] += 0.8 
            self.is_slamming = True
        else:
            self.is_slamming = False

        # Sağ - Sol Kontrol
        if keys[pygame.K_LEFT]: self.ball_vel[0] -= 0.3
        elif keys[pygame.K_RIGHT]: self.ball_vel[0] += 0.3
        self.ball_vel[0] *= 0.96 # Sürtünme
        
        # Hareketi Uygula
        self.ball_pos[0] += self.ball_vel[0]
        self.ball_pos[1] += self.ball_vel[1]

        # --- DUVAR ÇARPIŞMALARI ---
        # Sol Duvar
        if self.ball_pos[0] < self.rect.left + self.ball_radius:
            self.ball_pos[0] = self.rect.left + self.ball_radius
            self.ball_vel[0] *= -0.8
        # Sağ Duvar
        if self.ball_pos[0] > self.rect.right - self.ball_radius:
            self.ball_pos[0] = self.rect.right - self.ball_radius
            self.ball_vel[0] *= -0.8
            
        # [YENİ] TAVAN ÇARPIŞMASI
        if self.ball_pos[1] < self.rect.top + self.ball_radius:
            self.ball_pos[1] = self.rect.top + self.ball_radius
            # Tavana çarpınca hızı biraz artırarak geri sektir (x1.2)
            self.ball_vel[1] = abs(self.ball_vel[1]) * 1.2
            self.game.trigger_shake(2, 50)

        # --- ZEMİN (ZIPLAMA MEKANİĞİ) ---
        if self.ball_pos[1] > self.rect.bottom - self.ball_radius:
            self.ball_pos[1] = self.rect.bottom - self.ball_radius
            
            # Eğer yere çarparken AŞAĞI basıyorsan -> KOMBO YAP
            if self.is_slamming:
                self.slam_combo += 1
                multiplier = 1.0 + (self.slam_combo * 0.5) # 1.5x, 2.0x, 2.5x...
                force = self.base_bounce_force * multiplier
                # Maksimum zıplama limiti (çok uçmasın)
                if force < -28: force = -28 
                
                self.ball_vel[1] = force
                self.game.trigger_shake(5 + self.slam_combo, 100) # Her vuruşta daha çok sarsılsın
                print(f"SLAM! Güç: {multiplier}x")
            else:
                # Normal zıplama (Tuşa basmıyorsan kombo sıfırlanır)
                self.slam_combo = 0
                self.ball_vel[1] = self.base_bounce_force
            
            self.drain_will(5) # Her yer teması can götürür

        # --- SEVİYE MANTIĞI ---
        if self.game.current_level == 1:
            self.update_level_1()
        elif self.game.current_level == 2:
            self.update_level_2()

    def update_level_1(self):
        # Yoyo Hareketi
        self.yoyo_timer += 0.04
        self.yoyo_angle += 8 
        base_y = self.rect.top + 150 
        offset_x = math.sin(self.yoyo_timer) * 120 
        offset_y = math.cos(self.yoyo_timer * 0.7) * 180 
        self.yoyo_pos[0] = self.rect.centerx + offset_x
        self.yoyo_pos[1] = max(self.rect.top + 50, min(base_y + offset_y, self.rect.bottom - 40))

        # Yoyo Çarpışma
        hitbox_radius = (self.yoyo_height / 2) + 5 
        dist_x = self.ball_pos[0] - self.yoyo_pos[0]
        dist_y = self.ball_pos[1] - self.yoyo_pos[1]
        distance = math.sqrt(dist_x**2 + dist_y**2)
        
        if distance < (hitbox_radius + self.ball_radius):
            self.yoyo_hits += 1
            self.game.trigger_shake(15, 300)
            if self.yoyo_hits >= self.MAX_HITS:
                self.game.game_over_reset()
                return
            
            direction = [dist_x / distance, dist_y / distance]
            self.ball_vel[0] = direction[0] * 15
            self.ball_vel[1] = direction[1] * 15

    def update_level_2(self):
        current_time = pygame.time.get_ticks()
        
        if current_time - self.box_timer > self.box_swap_time:
            self.setup_quantum_boxes()
            self.box_timer = current_time
            
        ball_rect = pygame.Rect(self.ball_pos[0]-8, self.ball_pos[1]-8, 16, 16)
        
        for box in self.boxes:
            if ball_rect.colliderect(box['rect']):
                self.ball_vel[1] *= -1 
                self.ball_vel[0] += random.uniform(-5, 5)
                
                if box['is_real']:
                    self.trigger_hits += 1
                    self.game.trigger_shake(5, 100)
                    self.setup_quantum_boxes() 
                    
                    if self.trigger_hits >= 3:
                        self.stop_battle()
                        self.game.trigger_cutscene()
                else:
                    self.drain_will(20)
                    self.game.trigger_shake(20, 300)
                    self.setup_quantum_boxes()

    def draw(self, surface):
        pygame.draw.rect(surface, PANEL_BG, self.rect)
        pygame.draw.rect(surface, BORDER_COLOR, self.rect, 2)
        
        if not self.active: return

        if self.game.current_level == 1:
            pygame.draw.line(surface, (200, 200, 200), (self.rect.centerx, self.rect.top), self.yoyo_pos, 1)
            yoyo_rect = pygame.Rect(0, 0, self.yoyo_width, self.yoyo_height)
            yoyo_rect.center = (self.yoyo_pos[0], self.yoyo_pos[1])
            pygame.draw.ellipse(surface, WHITE, yoyo_rect, 3)
            shape_surf = pygame.Surface((self.yoyo_width, self.yoyo_height), pygame.SRCALPHA)
            fill_color = (255, 215, 0, 100)
            if self.yoyo_hits == 1: fill_color = (255, 50, 50, 150)
            pygame.draw.ellipse(shape_surf, fill_color, (0, 0, self.yoyo_width, self.yoyo_height))
            surface.blit(shape_surf, yoyo_rect.topleft)
            inner_rect = yoyo_rect.inflate(-15, -15)
            pygame.draw.ellipse(surface, ACCENT_YELLOW, inner_rect, 2)
            
        elif self.game.current_level == 2:
            for box in self.boxes:
                if box['is_real']:
                    pygame.draw.rect(surface, (0, 255, 150), box['rect'])
                    pygame.draw.rect(surface, WHITE, box['rect'], 2)
                else:
                    s = pygame.Surface((self.box_size, self.box_size), pygame.SRCALPHA)
                    s.fill((255, 255, 255, 30))
                    surface.blit(s, box['rect'].topleft)
                    pygame.draw.rect(surface, (100, 100, 100), box['rect'], 1)

        pygame.draw.circle(surface, WHITE, (int(self.ball_pos[0]), int(self.ball_pos[1])), self.ball_radius)